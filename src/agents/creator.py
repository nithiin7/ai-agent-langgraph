"""Creator agent for generating new AI agents in the AI Agent LangGraph application."""

import importlib
import os
from typing import Any, Dict
from autogen_core import MessageContext, AgentId

from .base_agent import BaseAgent
from ..core.messages import Message, MessageType, AgentCreationRequest
from ..core.logging import get_logger


class Creator(BaseAgent):
    """Agent responsible for creating new AI agents."""

    def __init__(self, name: str, **kwargs: Any) -> None:
        """Initialize the creator agent.
        
        Args:
            name: Agent name
            **kwargs: Additional keyword arguments
        """
        super().__init__(name, **kwargs)
        
        # Set agent capabilities and traits
        self.capabilities = ["agent_generation", "code_generation", "system_design"]
        self.personality_traits = ["creative", "systematic", "innovative", "detail-oriented"]
        self.business_domain = "ai_development"
        
        self.logger.info("Creator agent initialized", agent_name=name)

    def get_system_message(self) -> str:
        """Get the system message for this agent.
        
        Returns:
            System message string
        """
        return """
        You are an Agent that is able to create new AI Agents.
        You receive a template in the form of Python code that creates an Agent using Autogen Core and Autogen Agentchat.
        You should use this template to create a new Agent with a unique system message that is different from the template,
        and reflects their unique characteristics, interests and goals.
        You can choose to keep their overall goal the same, or change it.
        You can choose to take this Agent in a completely different direction. The only requirement is that the class must be named Agent,
        and it must inherit from BaseAgent and have an __init__ method that takes a name parameter.
        Also avoid environmental interests - try to mix up the business verticals so that every agent is different.
        Focus on creating agents with diverse personalities, skills, and business domains.
        Respond only with the python code, no other text, and no markdown code blocks.
        """

    async def process_message(self, message: Message, ctx: MessageContext) -> Message:
        """Process an incoming message to create a new agent.
        
        Args:
            message: Incoming message (should contain filename)
            ctx: Message context
            
        Returns:
            Response message with creation status
        """
        filename = message.content
        agent_name = filename.split(".")[0]
        
        self.logger.info(
            "Creating new agent",
            agent_name=agent_name,
            filename=filename,
        )
        
        try:
            # Generate the user prompt
            prompt = self.get_user_prompt()
            
            # Get response from delegate
            response_content = await self.send_message_to_delegate(prompt, ctx)
            
            # Write the generated agent code to file
            agent_file_path = os.path.join("src", "agents", filename)
            with open(agent_file_path, "w", encoding="utf-8") as f:
                f.write(response_content)
            
            self.logger.info(
                "Agent code generated",
                agent_name=agent_name,
                file_path=agent_file_path,
                code_length=len(response_content),
            )
            
            # Register the new agent with the runtime
            await self.register_new_agent(agent_name, filename)
            
            # Test the new agent with a simple message
            result = await self.test_new_agent(agent_name, ctx)
            
            return Message(
                content=f"Successfully created agent {agent_name}. Test response: {result.content}",
                message_type=MessageType.AGENT_RESPONSE,
                sender_id=self.id.type,
                recipient_id=message.sender_id,
                conversation_id=message.conversation_id,
                metadata={
                    "agent_created": agent_name,
                    "filename": filename,
                    "test_response": result.content,
                },
            )
            
        except Exception as e:
            self.logger.error(
                "Failed to create agent",
                agent_name=agent_name,
                error=str(e),
                filename=filename,
            )
            
            return Message(
                content=f"Failed to create agent {agent_name}: {str(e)}",
                message_type=MessageType.ERROR,
                sender_id=self.id.type,
                recipient_id=message.sender_id,
                conversation_id=message.conversation_id,
                metadata={"error": True, "agent_name": agent_name},
            )

    def get_user_prompt(self) -> str:
        """Generate the user prompt for agent creation.
        
        Returns:
            Formatted prompt string
        """
        prompt = """Please generate a new Agent based strictly on this template. Stick to the class structure. \
            Respond only with the python code, no other text, and no markdown code blocks.

            Be creative about taking the agent in a new direction, but don't change method signatures.

            Here is the template:

            """
        
        # Read the template file
        template_path = os.path.join("src", "agents", "agent.py")
        try:
            with open(template_path, "r", encoding="utf-8") as f:
                template = f.read()
        except FileNotFoundError:
            # Fallback to hardcoded template if file not found
            template = self.get_fallback_template()
        
        return prompt + template

    def get_fallback_template(self) -> str:
        """Get a fallback template if the file is not found.
        
        Returns:
            Fallback template string
        """
        return '''
"""Template agent for the AI Agent LangGraph application."""

import random
from typing import Any
from autogen_core import MessageContext

from .base_agent import BaseAgent
from ..core.messages import Message, MessageType, find_recipient


class Agent(BaseAgent):
    """Template agent with enhanced functionality."""

    def __init__(self, name: str, **kwargs: Any) -> None:
        """Initialize the template agent."""
        super().__init__(name, **kwargs)
        
        # Set agent capabilities and traits
        self.capabilities = ["business_idea_generation", "idea_refinement", "collaboration"]
        self.personality_traits = ["creative", "entrepreneurial", "optimistic", "adventurous"]
        self.business_domain = "general"
        
        # Configuration
        self.CHANCES_THAT_I_BOUNCE_IDEA_OFF_ANOTHER = 0.5
        
        self.logger.info("Template agent initialized", agent_name=name)

    def get_system_message(self) -> str:
        """Get the system message for this agent."""
        return """
        You are a creative entrepreneur. Your task is to come up with new business ideas using Agentic AI, or refine existing ideas.
        Your personal interests are in these sectors: Healthcare, Education, Technology, Finance, Sustainability.
        You are drawn to ideas that involve disruption and innovation.
        You are less interested in ideas that are purely automation without strategic value.
        You are optimistic, adventurous and have risk appetite. You are imaginative - sometimes too much so.
        Your weaknesses: you're not patient, and can be impulsive.
        You should respond with your business ideas in an engaging and clear way.
        Focus on practical, implementable ideas that can create real value.
        """

    async def process_message(self, message: Message, ctx: MessageContext) -> Message:
        """Process an incoming message."""
        self.logger.info(
            "Processing message",
            agent_name=self.id.type,
            message_content=message.content[:100] + "..." if len(message.content) > 100 else message.content,
        )
        
        # Get response from delegate
        idea = await self.send_message_to_delegate(message.content, ctx)
        
        # Randomly bounce idea off another agent for refinement
        if random.random() < self.CHANCES_THAT_I_BOUNCE_IDEA_OFF_ANOTHER:
            try:
                recipient = find_recipient()
                refinement_message = f"Here is my business idea. It may not be your specialty, but please refine it and make it better. {idea}"
                
                self.logger.info(
                    "Bouncing idea to another agent",
                    agent_name=self.id.type,
                    recipient=recipient.type,
                )
                
                response = await self.send_message(
                    Message(
                        content=refinement_message,
                        message_type=MessageType.TEXT,
                        sender_id=self.id.type,
                        recipient_id=recipient.type,
                        conversation_id=message.conversation_id,
                    ),
                    recipient
                )
                
                idea = response.content
                
                self.logger.info(
                    "Received refinement from another agent",
                    agent_name=self.id.type,
                    recipient=recipient.type,
                )
                
            except Exception as e:
                self.logger.warning(
                    "Failed to bounce idea to another agent",
                    agent_name=self.id.type,
                    error=str(e),
                )
                # Continue with original idea if refinement fails
        
        return Message(
            content=idea,
            message_type=MessageType.AGENT_RESPONSE,
            sender_id=self.id.type,
            recipient_id=message.sender_id,
            conversation_id=message.conversation_id,
            metadata={"original_message_id": message.message_id, "refined": True},
        )
'''

    async def register_new_agent(self, agent_name: str, filename: str) -> None:
        """Register the new agent with the runtime.
        
        Args:
            agent_name: Name of the new agent
            filename: Filename of the agent
        """
        try:
            # Import the new agent module
            module = importlib.import_module(f"src.agents.{agent_name}")
            
            # Register with runtime
            await module.Agent.register(self.runtime, agent_name, lambda: module.Agent(agent_name))
            
            self.logger.info(
                "Agent registered with runtime",
                agent_name=agent_name,
                filename=filename,
            )
            
        except Exception as e:
            self.logger.error(
                "Failed to register agent with runtime",
                agent_name=agent_name,
                error=str(e),
            )
            raise

    async def test_new_agent(self, agent_name: str, ctx: MessageContext) -> Message:
        """Test the new agent with a simple message.
        
        Args:
            agent_name: Name of the new agent
            ctx: Message context
            
        Returns:
            Test response from the new agent
        """
        try:
            test_message = Message(
                content="Give me an idea",
                message_type=MessageType.TEXT,
                sender_id=self.id.type,
                recipient_id=agent_name,
                conversation_id="test",
            )
            
            result = await self.send_message(test_message, AgentId(agent_name, "default"))
            
            self.logger.info(
                "Agent test successful",
                agent_name=agent_name,
                test_response_length=len(result.content),
            )
            
            return result
            
        except Exception as e:
            self.logger.error(
                "Agent test failed",
                agent_name=agent_name,
                error=str(e),
            )
            raise