"""Enhanced message system for the AI Agent LangGraph application."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Optional, List
from enum import Enum
import uuid
import glob
import os
import random
from autogen_core import AgentId


class MessageType(str, Enum):
    """Message types for the application."""
    TEXT = "text"
    AGENT_CREATION = "agent_creation"
    AGENT_RESPONSE = "agent_response"
    SYSTEM = "system"
    ERROR = "error"


class MessagePriority(str, Enum):
    """Message priority levels."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


@dataclass
class Message:
    """Enhanced message structure for agent communication."""
    
    content: str
    message_type: MessageType = MessageType.TEXT
    priority: MessagePriority = MessagePriority.NORMAL
    sender_id: Optional[str] = None
    recipient_id: Optional[str] = None
    conversation_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary."""
        return {
            "message_id": self.message_id,
            "content": self.content,
            "message_type": self.message_type.value,
            "priority": self.priority.value,
            "sender_id": self.sender_id,
            "recipient_id": self.recipient_id,
            "conversation_id": self.conversation_id,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass
class AgentCreationRequest:
    """Request for creating a new agent."""
    
    name: str
    description: str
    agent_type: str = "general"
    capabilities: List[str] = field(default_factory=list)
    personality_traits: List[str] = field(default_factory=list)
    business_domain: Optional[str] = None
    custom_prompt: Optional[str] = None


@dataclass
class AgentResponse:
    """Response from an agent."""
    
    agent_id: str
    content: str
    confidence: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)


def find_recipient() -> AgentId:
    """Find a random recipient agent for message routing.
    
    Returns:
        AgentId of a randomly selected agent
        
    Raises:
        RuntimeError: If no agents are available
    """
    try:
        agent_files = glob.glob("src/agents/agent*.py")
        agent_names = [os.path.splitext(os.path.basename(file))[0] for file in agent_files]
        
        # Remove the base agent template
        if "agent" in agent_names:
            agent_names.remove("agent")
        
        if not agent_names:
            raise RuntimeError("No dynamic agents found")
        
        agent_name = random.choice(agent_names)
        return AgentId(agent_name, "default")
        
    except Exception as e:
        raise RuntimeError(f"Failed to find recipient agent: {e}")


def get_available_agents() -> List[str]:
    """Get list of available agent names.
    
    Returns:
        List of agent names
    """
    try:
        agent_files = glob.glob("src/agents/agent*.py")
        agent_names = [os.path.splitext(os.path.basename(file))[0] for file in agent_files]
        
        # Remove the base agent template
        if "agent" in agent_names:
            agent_names.remove("agent")
        
        return agent_names
        
    except Exception:
        return []


def validate_message(message: Message) -> bool:
    """Validate a message structure.
    
    Args:
        message: Message to validate
        
    Returns:
        True if message is valid
    """
    if not message.content or not message.content.strip():
        return False
    
    if message.message_type not in MessageType:
        return False
    
    if message.priority not in MessagePriority:
        return False
    
    return True
