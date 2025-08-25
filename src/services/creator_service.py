"""Creator service for managing agent creation operations in the AI Agent LangGraph application."""

import os
import importlib
import tempfile
from typing import Dict, Any, Optional
from autogen_core import AgentId

from ..core.logging import get_logger
from ..core.messages import Message, MessageType, AgentCreationRequest
from ..core.config import settings


class CreatorService:
    """Service for managing agent creation operations."""
    
    def __init__(self):
        """Initialize the creator service."""
        self.logger = get_logger("service.creator")
        self.temp_files: list[str] = []
        
    async def create_agent(self, request: AgentCreationRequest) -> Message:
        """Create a new agent based on the request.
        
        Args:
            request: Agent creation request
            
        Returns:
            Response message with creation status
        """
        try:
            self.logger.info(
                "Creating new agent",
                agent_name=request.name,
                description=request.description,
                agent_type=request.agent_type,
            )
            
            # Validate request
            if not request.name or not request.name.strip():
                raise ValueError("Agent name is required")
            
            if not request.description or not request.description.strip():
                raise ValueError("Agent description is required")
            
            # Check if agent already exists
            agent_file_path = os.path.join("src", "agents", f"{request.name}.py")
            if os.path.exists(agent_file_path):
                raise FileExistsError(f"Agent {request.name} already exists")
            
            # Create agent using the creator agent
            from ..agents.creator import Creator
            from autogen_core import MessageContext
            
            # Create creator instance
            creator = Creator("Creator")
            
            # Create message for agent creation
            message = Message(
                content=f"{request.name}.py",
                message_type=MessageType.AGENT_CREATION,
                sender_id="api",
                recipient_id="Creator",
                conversation_id=f"creation_{request.name}",
                metadata={
                    "request": request.__dict__,
                    "description": request.description,
                    "agent_type": request.agent_type,
                    "capabilities": request.capabilities,
                    "personality_traits": request.personality_traits,
                    "business_domain": request.business_domain,
                },
            )
            
            # Create context
            ctx = MessageContext()
            
            # Process the creation request
            response = await creator.process_message(message, ctx)
            
            self.logger.info(
                "Agent created successfully",
                agent_name=request.name,
                response_length=len(response.content),
            )
            
            return response
            
        except Exception as e:
            self.logger.error(
                "Failed to create agent",
                agent_name=request.name,
                error=str(e),
            )
            
            return Message(
                content=f"Failed to create agent {request.name}: {str(e)}",
                message_type=MessageType.ERROR,
                sender_id="system",
                recipient_id="api",
                conversation_id=f"creation_{request.name}",
                metadata={"error": True, "agent_name": request.name},
            )
    
    async def create_agent_from_template(
        self,
        agent_name: str,
        template_name: str = "agent",
        customizations: Optional[Dict[str, Any]] = None,
    ) -> Message:
        """Create a new agent from an existing template.
        
        Args:
            agent_name: Name for the new agent
            template_name: Name of the template to use
            customizations: Customizations to apply to the template
            
        Returns:
            Response message with creation status
        """
        try:
            self.logger.info(
                "Creating agent from template",
                agent_name=agent_name,
                template_name=template_name,
            )
            
            # Read template file
            template_path = os.path.join("src", "agents", f"{template_name}.py")
            if not os.path.exists(template_path):
                raise FileNotFoundError(f"Template {template_name} not found")
            
            with open(template_path, "r", encoding="utf-8") as f:
                template_content = f.read()
            
            # Apply customizations
            if customizations:
                template_content = self._apply_customizations(template_content, customizations)
            
            # Write new agent file
            agent_file_path = os.path.join("src", "agents", f"{agent_name}.py")
            with open(agent_file_path, "w", encoding="utf-8") as f:
                f.write(template_content)
            
            self.logger.info(
                "Agent created from template",
                agent_name=agent_name,
                template_name=template_name,
                file_path=agent_file_path,
            )
            
            return Message(
                content=f"Successfully created agent {agent_name} from template {template_name}",
                message_type=MessageType.AGENT_RESPONSE,
                sender_id="system",
                recipient_id="api",
                conversation_id=f"template_creation_{agent_name}",
                metadata={
                    "agent_created": agent_name,
                    "template_used": template_name,
                    "file_path": agent_file_path,
                },
            )
            
        except Exception as e:
            self.logger.error(
                "Failed to create agent from template",
                agent_name=agent_name,
                template_name=template_name,
                error=str(e),
            )
            
            return Message(
                content=f"Failed to create agent {agent_name} from template: {str(e)}",
                message_type=MessageType.ERROR,
                sender_id="system",
                recipient_id="api",
                conversation_id=f"template_creation_{agent_name}",
                metadata={"error": True, "agent_name": agent_name},
            )
    
    def _apply_customizations(self, template_content: str, customizations: Dict[str, Any]) -> str:
        """Apply customizations to template content.
        
        Args:
            template_content: Original template content
            customizations: Customizations to apply
            
        Returns:
            Modified template content
        """
        # Simple string replacement for now
        # In a production system, you might want to use AST manipulation
        modified_content = template_content
        
        for key, value in customizations.items():
            if isinstance(value, str):
                # Replace class name
                if key == "class_name":
                    modified_content = modified_content.replace("class Agent(", f"class {value}(")
                    modified_content = modified_content.replace("class Agent:", f"class {value}:")
                
                # Replace system message
                elif key == "system_message":
                    # Find and replace the system message
                    start_marker = '"""'
                    end_marker = '"""'
                    start_idx = modified_content.find(start_marker)
                    if start_idx != -1:
                        end_idx = modified_content.find(end_marker, start_idx + 3)
                        if end_idx != -1:
                            old_message = modified_content[start_idx:end_idx + 3]
                            new_message = f'"""{value}"""'
                            modified_content = modified_content.replace(old_message, new_message)
        
        return modified_content
    
    async def validate_agent_code(self, agent_name: str) -> Dict[str, Any]:
        """Validate the generated agent code.
        
        Args:
            agent_name: Name of the agent to validate
            
        Returns:
            Validation result dictionary
        """
        try:
            agent_file_path = os.path.join("src", "agents", f"{agent_name}.py")
            
            if not os.path.exists(agent_file_path):
                return {
                    "valid": False,
                    "error": "Agent file not found",
                }
            
            # Try to import the agent
            try:
                module = importlib.import_module(f"src.agents.{agent_name}")
                agent_class = getattr(module, "Agent", None)
                
                if not agent_class:
                    return {
                        "valid": False,
                        "error": "Agent class not found",
                    }
                
                # Try to create an instance
                agent = agent_class(agent_name)
                
                # Check if required methods exist
                required_methods = ["get_system_message", "process_message"]
                missing_methods = []
                
                for method_name in required_methods:
                    if not hasattr(agent, method_name):
                        missing_methods.append(method_name)
                
                if missing_methods:
                    return {
                        "valid": False,
                        "error": f"Missing required methods: {', '.join(missing_methods)}",
                    }
                
                return {
                    "valid": True,
                    "agent_name": agent_name,
                    "file_path": agent_file_path,
                    "file_size": os.path.getsize(agent_file_path),
                }
                
            except Exception as e:
                return {
                    "valid": False,
                    "error": f"Failed to import agent: {str(e)}",
                }
                
        except Exception as e:
            self.logger.error("Failed to validate agent code", agent_name=agent_name, error=str(e))
            return {
                "valid": False,
                "error": str(e),
            }
    
    async def cleanup_temp_files(self):
        """Clean up temporary files created during agent creation."""
        try:
            for temp_file in self.temp_files:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
                    self.logger.info("Cleaned up temp file", file_path=temp_file)
            
            self.temp_files.clear()
            
        except Exception as e:
            self.logger.error("Failed to cleanup temp files", error=str(e))
    
    async def cleanup(self):
        """Cleanup resources used by the service."""
        self.logger.info("Cleaning up creator service")
        await self.cleanup_temp_files()
