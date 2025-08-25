"""FastAPI application for the AI Agent LangGraph application."""

import asyncio
import time
from contextlib import asynccontextmanager
from typing import Dict, Any, List

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from healthcheck import HealthCheck, EnvironmentDump
import structlog

from ..core.config import settings
from ..core.logging import get_logger
from ..core.messages import Message, AgentCreationRequest, get_available_agents
from ..services.agent_service import AgentService
from ..services.creator_service import CreatorService


# Metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_LATENCY = Histogram('http_request_duration_seconds', 'HTTP request latency')
AGENT_CREATION_COUNT = Counter('agent_creation_total', 'Total agents created')
MESSAGE_PROCESSING_COUNT = Counter('message_processing_total', 'Total messages processed')


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    logger = get_logger("api.lifespan")
    
    # Startup
    logger.info("Starting AI Agent LangGraph application")
    
    # Initialize services
    app.state.agent_service = AgentService()
    app.state.creator_service = CreatorService()
    
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI Agent LangGraph application")
    
    # Cleanup services
    if hasattr(app.state, 'agent_service'):
        await app.state.agent_service.cleanup()
    if hasattr(app.state, 'creator_service'):
        await app.state.creator_service.cleanup()
    
    logger.info("Application shutdown complete")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A production-ready LangGraph application for creating and managing AI agents",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check
health = HealthCheck()
envdump = EnvironmentDump()

# Add health checks
health.add_check(lambda: True, "basic")
health.add_check(lambda: settings.openai_api_key is not None, "openai_api_key")

# Add environment info
envdump.add_section("application", lambda: {
    "app_name": settings.app_name,
    "app_version": settings.app_version,
    "app_env": settings.app_env,
    "debug": settings.debug,
})

envdump.add_section("openai", lambda: {
    "model": settings.openai_model,
    "temperature": settings.openai_temperature,
    "max_tokens": settings.openai_max_tokens,
})

envdump.add_section("agents", lambda: {
    "max_agents": settings.max_agents,
    "agent_timeout": settings.agent_timeout,
})


@app.get("/health")
async def health_check():
    """Basic health check endpoint."""
    return health.run()


@app.get("/health/detailed")
async def detailed_health_check():
    """Detailed health check with environment information."""
    return {
        "health": health.run(),
        "environment": envdump.run(),
        "timestamp": time.time(),
    }


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    return JSONResponse(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )


@app.get("/")
async def root():
    """Root endpoint with application information."""
    return {
        "app_name": settings.app_name,
        "version": settings.app_version,
        "description": "AI Agent LangGraph - Create and manage AI agents",
        "docs": "/docs",
        "health": "/health",
        "metrics": "/metrics",
    }


@app.get("/api/v1/agents")
async def list_agents():
    """List all available agents."""
    try:
        agents = get_available_agents()
        REQUEST_COUNT.labels(method="GET", endpoint="/api/v1/agents", status="200").inc()
        
        return {
            "agents": agents,
            "count": len(agents),
            "max_agents": settings.max_agents,
        }
        
    except Exception as e:
        REQUEST_COUNT.labels(method="GET", endpoint="/api/v1/agents", status="500").inc()
        logger = get_logger("api.agents")
        logger.error("Failed to list agents", error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to list agents: {str(e)}")


@app.post("/api/v1/agents")
async def create_agent(
    request: AgentCreationRequest,
    background_tasks: BackgroundTasks,
):
    """Create a new agent."""
    start_time = time.time()
    
    try:
        logger = get_logger("api.agents")
        logger.info(
            "Creating new agent",
            agent_name=request.name,
            description=request.description,
            agent_type=request.agent_type,
        )
        
        # Create agent using creator service
        result = await app.state.creator_service.create_agent(request)
        
        # Update metrics
        AGENT_CREATION_COUNT.inc()
        REQUEST_COUNT.labels(method="POST", endpoint="/api/v1/agents", status="200").inc()
        
        # Add background task for cleanup if needed
        background_tasks.add_task(app.state.creator_service.cleanup_temp_files)
        
        return {
            "status": "success",
            "agent_name": request.name,
            "message": result.content,
            "metadata": result.metadata,
        }
        
    except Exception as e:
        REQUEST_COUNT.labels(method="POST", endpoint="/api/v1/agents", status="500").inc()
        logger.error("Failed to create agent", error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to create agent: {str(e)}")
        
    finally:
        # Record latency
        REQUEST_LATENCY.observe(time.time() - start_time)


@app.get("/api/v1/agents/{agent_name}")
async def get_agent_info(agent_name: str):
    """Get information about a specific agent."""
    try:
        agent_info = await app.state.agent_service.get_agent_info(agent_name)
        REQUEST_COUNT.labels(method="GET", endpoint=f"/api/v1/agents/{agent_name}", status="200").inc()
        
        return agent_info
        
    except Exception as e:
        REQUEST_COUNT.labels(method="GET", endpoint=f"/api/v1/agents/{agent_name}", status="500").inc()
        logger = get_logger("api.agents")
        logger.error("Failed to get agent info", agent_name=agent_name, error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to get agent info: {str(e)}")


@app.post("/api/v1/agents/{agent_name}/message")
async def send_message_to_agent(
    agent_name: str,
    message: Message,
):
    """Send a message to a specific agent."""
    start_time = time.time()
    
    try:
        logger = get_logger("api.agents")
        logger.info(
            "Sending message to agent",
            agent_name=agent_name,
            message_id=message.message_id,
        )
        
        # Process message using agent service
        response = await app.state.agent_service.process_message(agent_name, message)
        
        # Update metrics
        MESSAGE_PROCESSING_COUNT.inc()
        REQUEST_COUNT.labels(method="POST", endpoint=f"/api/v1/agents/{agent_name}/message", status="200").inc()
        
        return {
            "status": "success",
            "agent_name": agent_name,
            "response": response.content,
            "metadata": response.metadata,
        }
        
    except Exception as e:
        REQUEST_COUNT.labels(method="POST", endpoint=f"/api/v1/agents/{agent_name}/message", status="500").inc()
        logger.error("Failed to send message to agent", agent_name=agent_name, error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to send message: {str(e)}")
        
    finally:
        # Record latency
        REQUEST_LATENCY.observe(time.time() - start_time)


@app.get("/api/v1/agents/{agent_name}/health")
async def agent_health_check(agent_name: str):
    """Check health of a specific agent."""
    try:
        health_status = await app.state.agent_service.check_agent_health(agent_name)
        REQUEST_COUNT.labels(method="GET", endpoint=f"/api/v1/agents/{agent_name}/health", status="200").inc()
        
        return health_status
        
    except Exception as e:
        REQUEST_COUNT.labels(method="GET", endpoint=f"/api/v1/agents/{agent_name}/health", status="500").inc()
        logger = get_logger("api.agents")
        logger.error("Failed to check agent health", agent_name=agent_name, error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to check agent health: {str(e)}")


@app.delete("/api/v1/agents/{agent_name}")
async def delete_agent(agent_name: str):
    """Delete a specific agent."""
    try:
        result = await app.state.agent_service.delete_agent(agent_name)
        REQUEST_COUNT.labels(method="DELETE", endpoint=f"/api/v1/agents/{agent_name}", status="200").inc()
        
        return {
            "status": "success",
            "message": f"Agent {agent_name} deleted successfully",
        }
        
    except Exception as e:
        REQUEST_COUNT.labels(method="DELETE", endpoint=f"/api/v1/agents/{agent_name}", status="500").inc()
        logger = get_logger("api.agents")
        logger.error("Failed to delete agent", agent_name=agent_name, error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to delete agent: {str(e)}")


# Error handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger = get_logger("api.errors")
    logger.error(
        "Unhandled exception",
        error=str(exc),
        request_path=request.url.path,
        request_method=request.method,
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc) if settings.debug else "An unexpected error occurred",
        },
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "src.api.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        workers=settings.workers,
    )
