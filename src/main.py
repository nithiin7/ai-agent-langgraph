"""Main application entry point for the AI Agent LangGraph application."""

import asyncio
import os
import sys
from pathlib import Path

# Add src to Python path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from core.config import settings
from core.logging import get_logger, setup_logging
from agents.creator import Creator
from agents.agent import Agent
from core.messages import Message, MessageType
from autogen_ext.runtimes.grpc import GrpcWorkerAgentRuntimeHost, GrpcWorkerAgentRuntime
from autogen_core import AgentId


async def run_langgraph_runtime():
    """Run the LangGraph runtime with agent creation."""
    logger = get_logger("main.langgraph")
    
    try:
        # Start the gRPC host
        host = GrpcWorkerAgentRuntimeHost(
            address=f"{settings.langgraph_host}:{settings.langgraph_port}"
        )
        host.start()
        logger.info("LangGraph gRPC host started", address=f"{settings.langgraph_host}:{settings.langgraph_port}")
        
        # Create worker runtime
        worker = GrpcWorkerAgentRuntime(
            host_address=f"{settings.langgraph_host}:{settings.langgraph_port}"
        )
        await worker.start()
        logger.info("LangGraph worker runtime started")
        
        # Register the Creator agent
        await Creator.register(worker, "Creator", lambda: Creator("Creator"))
        logger.info("Creator agent registered")
        
        # Register the base Agent
        await Agent.register(worker, "Agent", lambda: Agent("Agent"))
        logger.info("Base Agent registered")
        
        # Create multiple agents using the Creator
        creator_id = AgentId("Creator", "default")
        coroutines = []
        
        for i in range(1, settings.max_agents + 1):
            coroutine = create_and_message(worker, creator_id, i)
            coroutines.append(coroutine)
        
        # Run all agent creation tasks
        logger.info(f"Starting creation of {len(coroutines)} agents")
        await asyncio.gather(*coroutines, return_exceptions=True)
        
        logger.info("All agents created successfully")
        
        # Keep the runtime running for a while to allow interaction
        logger.info("Runtime is running. Press Ctrl+C to stop.")
        await asyncio.sleep(60)  # Run for 1 minute
        
    except Exception as e:
        logger.error("Error in LangGraph runtime", error=str(e))
        raise
    
    finally:
        # Cleanup
        try:
            await worker.stop()
            await host.stop()
            logger.info("LangGraph runtime stopped")
        except Exception as e:
            logger.error("Error stopping LangGraph runtime", error=str(e))


async def create_and_message(worker, creator_id: AgentId, i: int):
    """Create an agent and send a test message."""
    logger = get_logger(f"main.agent_creation.{i}")
    
    try:
        logger.info(f"Creating agent {i}")
        
        # Send creation request to Creator
        result = await worker.send_message(
            Message(
                content=f"agent{i}.py",
                message_type=MessageType.AGENT_CREATION,
                sender_id="system",
                recipient_id="Creator",
                conversation_id=f"creation_{i}",
            ),
            creator_id
        )
        
        logger.info(f"Agent {i} created successfully", response_length=len(result.content))
        
        # Save the idea to a file
        idea_file = f"idea{i}.md"
        with open(idea_file, "w", encoding="utf-8") as f:
            f.write(result.content)
        
        logger.info(f"Idea saved to {idea_file}")
        
    except Exception as e:
        logger.error(f"Failed to create agent {i}", error=str(e))


async def run_fastapi_server():
    """Run the FastAPI server."""
    import uvicorn
    
    logger = get_logger("main.fastapi")
    logger.info("Starting FastAPI server")
    
    config = uvicorn.Config(
        "src.api.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        workers=settings.workers,
        log_level=settings.log_level.lower(),
    )
    
    server = uvicorn.Server(config)
    await server.serve()


async def main():
    """Main application entry point."""
    # Setup logging
    setup_logging()
    logger = get_logger("main")
    
    logger.info(
        "Starting AI Agent LangGraph application",
        version=settings.app_version,
        environment=settings.app_env,
        debug=settings.debug,
    )
    
    # Check required environment variables
    if not settings.openai_api_key:
        logger.error("OPENAI_API_KEY environment variable is required")
        sys.exit(1)
    
    # Determine run mode
    run_mode = os.getenv("RUN_MODE", "langgraph").lower()
    
    try:
        if run_mode == "api":
            # Run only the FastAPI server
            logger.info("Running in API mode")
            await run_fastapi_server()
        elif run_mode == "langgraph":
            # Run only the LangGraph runtime
            logger.info("Running in LangGraph mode")
            await run_langgraph_runtime()
        elif run_mode == "both":
            # Run both (not recommended for production)
            logger.info("Running in both modes (not recommended for production)")
            await asyncio.gather(
                run_langgraph_runtime(),
                run_fastapi_server(),
                return_exceptions=True
            )
        else:
            logger.error(f"Invalid run mode: {run_mode}. Use 'api', 'langgraph', or 'both'")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
    except Exception as e:
        logger.error("Application error", error=str(e))
        sys.exit(1)
    finally:
        logger.info("Application shutdown complete")


if __name__ == "__main__":
    # Run the main application
    asyncio.run(main())
