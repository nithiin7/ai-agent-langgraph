"""Structured logging configuration for the AI Agent LangGraph application."""

import sys
import logging
from typing import Any, Dict
from structlog import configure, get_logger
from structlog.stdlib import LoggerFactory
from structlog.processors import (
    TimeStamper,
    JSONRenderer,
    format_exc_info,
    add_log_level,
    add_logger_name,
)
from structlog.typing import FilteringBoundLogger

from .config import settings


def setup_logging() -> None:
    """Configure structured logging for the application."""
    
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.log_level.upper()),
    )
    
    # Configure structlog
    processors = [
        add_log_level,
        add_logger_name,
        TimeStamper(fmt="iso"),
        format_exc_info,
    ]
    
    if settings.log_format.lower() == "json":
        processors.append(JSONRenderer())
    
    configure(
        processors=processors,
        context_class=dict,
        logger_factory=LoggerFactory(),
        wrapper_class=logging.BoundLogger,
        cache_logger_on_first_use=True,
    )


def get_logger(name: str) -> FilteringBoundLogger:
    """Get a structured logger instance.
    
    Args:
        name: Logger name
        
    Returns:
        Configured structured logger
    """
    return get_logger(name)


def log_context(**kwargs: Any) -> Dict[str, Any]:
    """Create a log context dictionary.
    
    Args:
        **kwargs: Context key-value pairs
        
    Returns:
        Context dictionary for logging
    """
    return kwargs


# Initialize logging
setup_logging()
