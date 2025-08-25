"""Template agent for the AI Agent LangGraph application."""

import random
from typing import Any
from autogen_core import MessageContext

from .base_agent import BaseAgent
from ..core.messages import Message, MessageType, find_recipient


class Agent(BaseAgent):
    """Template agent with enhanced functionality."""

    def __init__(self, name: str, **kwargs: Any) -> None:
        """Initialize the template agent.
        
        Args:
            name: Agent name
            **kwargs: Additional keyword arguments
        """
        super().__init__(name, **kwargs)
        
        # Set agent capabilities and traits
        self.capabilities = ["business_idea_generation", "idea_refinement", "collaboration"]
        self.personality_traits = ["creative", "entrepreneurial", "optimistic", "adventurous"]
        self.business_domain = "general"
        
        # Configuration
        self.CHANCES_THAT_I_BOUNCE_IDEA_OFF_ANOTHER = 0.5
        
        self.logger.info("Template agent initialized", agent_name=name)

    def get_system_message(self) -> str:
        """Get the system message for this agent.
        
        Returns:
            System message string
        """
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
        """Process an incoming message.
        
        Args:
            message: Incoming message
            ctx: Message context
            
        Returns:
            Response message
        """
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