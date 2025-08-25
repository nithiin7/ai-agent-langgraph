"""Base agent class with enhanced functionality for the AI Agent LangGraph application."""

import asyncio
import traceback
from typing import Any, Dict, Optional, List
from abc import ABC, abstractmethod
from autogen_core import MessageContext, RoutedAgent, message_handler
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import TextMessage
from autogen_ext.models.openai import OpenAIChatCompletionClient

from ..core.config import settings
from ..core.logging import get_logger
from ..core.messages import Message, MessageType, MessagePriority, AgentResponse


class BaseAgent(RoutedAgent, ABC):
    """Base agent class with enhanced functionality."""
    
    def __init__(self, name: str, **kwargs: Any) -> None:
        """Initialize the base agent.
        
        Args:
            name: Agent name
            **kwargs: Additional keyword arguments
        """
        super().__init__(name)
        self.logger = get_logger(f"agent.{name}")
        self.metadata: Dict[str, Any] = {}
        self.capabilities: List[str] = []
        self.personality_traits: List[str] = []
        self.business_domain: Optional[str] = None
        
        # Initialize OpenAI client
        self.model_client = OpenAIChatCompletionClient(
            model=settings.openai_model,
            temperature=settings.openai_temperature,
            max_tokens=settings.openai_max_tokens,
        )
        
        # Initialize delegate agent
        self._delegate = AssistantAgent(
            name=name,
            model_client=self.model_client,
            system_message=self.get_system_message(),
        )
        
        self.logger.info("Agent initialized", agent_name=name, **log_context(**kwargs))
    
    @abstractmethod
    def get_system_message(self) -> str:
        """Get the system message for this agent.
        
        Returns:
            System message string
        """
        pass
    
    @abstractmethod
    async def process_message(self, message: Message, ctx: MessageContext) -> Message:
        """Process an incoming message.
        
        Args:
            message: Incoming message
            ctx: Message context
            
        Returns:
            Response message
        """
        pass
    
    @message_handler
    async def handle_message(self, message: Message, ctx: MessageContext) -> Message:
        """Handle incoming messages with error handling and logging.
        
        Args:
            message: Incoming message
            ctx: Message context
            
        Returns:
            Response message
        """
        start_time = asyncio.get_event_loop().time()
        
        try:
            self.logger.info(
                "Processing message",
                agent_name=self.id.type,
                message_id=message.message_id,
                message_type=message.message_type.value,
                content_length=len(message.content),
            )
            
            # Process the message
            response = await self.process_message(message, ctx)
            
            # Log successful processing
            processing_time = asyncio.get_event_loop().time() - start_time
            self.logger.info(
                "Message processed successfully",
                agent_name=self.id.type,
                message_id=message.message_id,
                processing_time=processing_time,
                response_length=len(response.content),
            )
            
            return response
            
        except Exception as e:
            # Log error
            processing_time = asyncio.get_event_loop().time() - start_time
            self.logger.error(
                "Error processing message",
                agent_name=self.id.type,
                message_id=message.message_id,
                error=str(e),
                traceback=traceback.format_exc(),
                processing_time=processing_time,
            )
            
            # Return error message
            error_response = Message(
                content=f"Error processing message: {str(e)}",
                message_type=MessageType.ERROR,
                priority=MessagePriority.HIGH,
                sender_id=self.id.type,
                recipient_id=message.sender_id,
                conversation_id=message.conversation_id,
                metadata={"error": True, "original_message_id": message.message_id},
            )
            
            return error_response
    
    async def send_message_to_delegate(self, content: str, ctx: MessageContext) -> str:
        """Send a message to the delegate agent and get response.
        
        Args:
            content: Message content
            ctx: Message context
            
        Returns:
            Response content from delegate
        """
        try:
            text_message = TextMessage(content=content, source="user")
            response = await self._delegate.on_messages([text_message], ctx.cancellation_token)
            return response.chat_message.content
            
        except Exception as e:
            self.logger.error(
                "Error communicating with delegate",
                agent_name=self.id.type,
                error=str(e),
            )
            raise
    
    def get_agent_info(self) -> Dict[str, Any]:
        """Get information about this agent.
        
        Returns:
            Agent information dictionary
        """
        return {
            "agent_id": self.id.type,
            "name": self.id.type,
            "capabilities": self.capabilities,
            "personality_traits": self.personality_traits,
            "business_domain": self.business_domain,
            "metadata": self.metadata,
        }
    
    def update_metadata(self, **kwargs: Any) -> None:
        """Update agent metadata.
        
        Args:
            **kwargs: Metadata key-value pairs to update
        """
        self.metadata.update(kwargs)
        self.logger.info(
            "Metadata updated",
            agent_name=self.id.type,
            updates=kwargs,
        )
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform a health check on this agent.
        
        Returns:
            Health status dictionary
        """
        try:
            # Test delegate communication
            test_message = TextMessage(content="health check", source="system")
            await self._delegate.on_messages([test_message], None)
            
            return {
                "status": "healthy",
                "agent_id": self.id.type,
                "timestamp": asyncio.get_event_loop().time(),
                "capabilities": self.capabilities,
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "agent_id": self.id.type,
                "error": str(e),
                "timestamp": asyncio.get_event_loop().time(),
            }


def log_context(**kwargs: Any) -> Dict[str, Any]:
    """Create a log context dictionary.
    
    Args:
        **kwargs: Context key-value pairs
        
    Returns:
        Context dictionary for logging
    """
    return kwargs
