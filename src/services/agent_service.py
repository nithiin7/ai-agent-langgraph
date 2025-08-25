"""Agent service for managing agent operations in the AI Agent LangGraph application."""

import os
import importlib
from typing import Dict, Any, Optional
from autogen_core import AgentId

from ..core.logging import get_logger
from ..core.messages import Message, MessageType, MessagePriority
from ..core.config import settings


class AgentService:
    """Service for managing agent operations."""
    
    def __init__(self):
        """Initialize the agent service."""
        self.logger = get_logger("service.agent")
        self.agents: Dict[str, Any] = {}
        
    async def get_agent_info(self, agent_name: str) -> Dict[str, Any]:
        """Get information about a specific agent.
        
        Args:
            agent_name: Name of the agent
            
        Returns:
            Agent information dictionary
        """
        try:
            # Check if agent file exists
            agent_file_path = os.path.join("src", "agents", f"{agent_name}.py")
            if not os.path.exists(agent_file_path):
                raise FileNotFoundError(f"Agent {agent_name} not found")
            
            # Try to import the agent module
            try:
                module = importlib.import_module(f"src.agents.{agent_name}")
                agent_class = getattr(module, "Agent", None)
                
                if agent_class:
                    # Create a temporary instance to get info
                    temp_agent = agent_class(agent_name)
                    agent_info = temp_agent.get_agent_info()
                    
                    # Add file information
                    agent_info.update({
                        "file_path": agent_file_path,
                        "file_size": os.path.getsize(agent_file_path),
                        "file_modified": os.path.getmtime(agent_file_path),
                    })
                    
                    return agent_info
                else:
                    return {
                        "agent_name": agent_name,
                        "status": "error",
                        "error": "Agent class not found in module",
                    }
                    
            except Exception as e:
                return {
                    "agent_name": agent_name,
                    "status": "error",
                    "error": f"Failed to import agent: {str(e)}",
                }
                
        except Exception as e:
            self.logger.error("Failed to get agent info", agent_name=agent_name, error=str(e))
            raise
    
    async def process_message(self, agent_name: str, message: Message) -> Message:
        """Process a message using a specific agent.
        
        Args:
            agent_name: Name of the agent to use
            message: Message to process
            
        Returns:
            Response message from the agent
        """
        try:
            # Import the agent module
            module = importlib.import_module(f"src.agents.{agent_name}")
            agent_class = getattr(module, "Agent", None)
            
            if not agent_class:
                raise ValueError(f"Agent class not found in {agent_name}")
            
            # Create agent instance
            agent = agent_class(agent_name)
            
            # Process the message
            from autogen_core import MessageContext
            ctx = MessageContext()  # Simplified context for API usage
            
            response = await agent.process_message(message, ctx)
            
            self.logger.info(
                "Message processed by agent",
                agent_name=agent_name,
                message_id=message.message_id,
                response_length=len(response.content),
            )
            
            return response
            
        except Exception as e:
            self.logger.error("Failed to process message", agent_name=agent_name, error=str(e))
            
            # Return error message
            return Message(
                content=f"Error processing message: {str(e)}",
                message_type=MessageType.ERROR,
                priority=MessagePriority.HIGH,
                sender_id="system",
                recipient_id=message.sender_id,
                conversation_id=message.conversation_id,
                metadata={"error": True, "agent_name": agent_name},
            )
    
    async def check_agent_health(self, agent_name: str) -> Dict[str, Any]:
        """Check the health of a specific agent.
        
        Args:
            agent_name: Name of the agent
            
        Returns:
            Health status dictionary
        """
        try:
            # Import the agent module
            module = importlib.import_module(f"src.agents.{agent_name}")
            agent_class = getattr(module, "Agent", None)
            
            if not agent_class:
                return {
                    "agent_name": agent_name,
                    "status": "unhealthy",
                    "error": "Agent class not found",
                }
            
            # Create agent instance and check health
            agent = agent_class(agent_name)
            health_status = await agent.health_check()
            
            self.logger.info(
                "Agent health check completed",
                agent_name=agent_name,
                status=health_status.get("status"),
            )
            
            return health_status
            
        except Exception as e:
            self.logger.error("Failed to check agent health", agent_name=agent_name, error=str(e))
            
            return {
                "agent_name": agent_name,
                "status": "unhealthy",
                "error": str(e),
            }
    
    async def delete_agent(self, agent_name: str) -> Dict[str, Any]:
        """Delete a specific agent.
        
        Args:
            agent_name: Name of the agent to delete
            
        Returns:
            Deletion result dictionary
        """
        try:
            # Check if agent file exists
            agent_file_path = os.path.join("src", "agents", f"{agent_name}.py")
            if not os.path.exists(agent_file_path):
                raise FileNotFoundError(f"Agent {agent_name} not found")
            
            # Remove the agent file
            os.remove(agent_file_path)
            
            self.logger.info("Agent deleted", agent_name=agent_name, file_path=agent_file_path)
            
            return {
                "status": "success",
                "message": f"Agent {agent_name} deleted successfully",
                "deleted_file": agent_file_path,
            }
            
        except Exception as e:
            self.logger.error("Failed to delete agent", agent_name=agent_name, error=str(e))
            raise
    
    async def cleanup(self):
        """Cleanup resources used by the service."""
        self.logger.info("Cleaning up agent service")
        self.agents.clear()
