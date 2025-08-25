# API Documentation

## Overview

The AI Agent LangGraph application provides a REST API for creating, managing, and interacting with AI agents. The API is built with FastAPI and provides comprehensive endpoints for all agent operations.

## Base URL

- **Development**: `http://localhost:8000`
- **Production**: Configure via environment variables

## Authentication

Currently, the API uses basic authentication. Set the `X-API-Key` header with your API key.

## Endpoints

### Health Checks

#### GET /health
Basic health check endpoint.

**Response:**
```json
{
  "status": "healthy"
}
```

#### GET /health/detailed
Detailed health check with environment information.

**Response:**
```json
{
  "health": {
    "status": "healthy"
  },
  "environment": {
    "application": {
      "app_name": "AI Agent LangGraph",
      "app_version": "1.0.0",
      "app_env": "development",
      "debug": false
    },
    "openai": {
      "model": "gpt-4o-mini",
      "temperature": 0.7,
      "max_tokens": 4000
    }
  },
  "timestamp": 1704067200.0
}
```

### Metrics

#### GET /metrics
Prometheus metrics endpoint.

**Response:** Prometheus-formatted metrics

### Root

#### GET /
Application information and available endpoints.

**Response:**
```json
{
  "app_name": "AI Agent LangGraph",
  "version": "1.0.0",
  "description": "AI Agent LangGraph - Create and manage AI agents",
  "docs": "/docs",
  "health": "/health",
  "metrics": "/metrics"
}
```

### Agents

#### GET /api/v1/agents
List all available agents.

**Response:**
```json
{
  "agents": ["agent1", "agent2", "business_advisor"],
  "count": 3,
  "max_agents": 20
}
```

#### POST /api/v1/agents
Create a new agent.

**Request Body:**
```json
{
  "name": "business_advisor",
  "description": "A business strategy expert",
  "agent_type": "business",
  "capabilities": ["strategy", "analysis", "planning"],
  "personality_traits": ["analytical", "strategic", "detail-oriented"],
  "business_domain": "business_strategy"
}
```

**Response:**
```json
{
  "status": "success",
  "agent_name": "business_advisor",
  "message": "Successfully created agent business_advisor. Test response: Here's a business idea...",
  "metadata": {
    "agent_created": "business_advisor",
    "filename": "business_advisor.py",
    "test_response": "Here's a business idea..."
  }
}
```

#### GET /api/v1/agents/{agent_name}
Get information about a specific agent.

**Response:**
```json
{
  "agent_id": "business_advisor",
  "name": "business_advisor",
  "capabilities": ["strategy", "analysis", "planning"],
  "personality_traits": ["analytical", "strategic", "detail-oriented"],
  "business_domain": "business_strategy",
  "metadata": {},
  "file_path": "src/agents/business_advisor.py",
  "file_size": 2048,
  "file_modified": 1704067200.0
}
```

#### POST /api/v1/agents/{agent_name}/message
Send a message to a specific agent.

**Request Body:**
```json
{
  "content": "Give me a business idea for a tech startup",
  "message_type": "text",
  "priority": "normal",
  "sender_id": "user123",
  "conversation_id": "conv456"
}
```

**Response:**
```json
{
  "status": "success",
  "agent_name": "business_advisor",
  "response": "Here's a great business idea for a tech startup...",
  "metadata": {
    "original_message_id": "msg789",
    "refined": true
  }
}
```

#### GET /api/v1/agents/{agent_name}/health
Check the health of a specific agent.

**Response:**
```json
{
  "status": "healthy",
  "agent_id": "business_advisor",
  "timestamp": 1704067200.0,
  "capabilities": ["strategy", "analysis", "planning"]
}
```

#### DELETE /api/v1/agents/{agent_name}
Delete a specific agent.

**Response:**
```json
{
  "status": "success",
  "message": "Agent business_advisor deleted successfully"
}
```

## Error Handling

All endpoints return appropriate HTTP status codes and error messages:

- **200**: Success
- **400**: Bad Request
- **404**: Not Found
- **500**: Internal Server Error

**Error Response Format:**
```json
{
  "error": "Error description",
  "detail": "Detailed error information"
}
```

## Rate Limiting

API endpoints are rate-limited:
- General endpoints: 10 requests per second
- Agent creation: 5 requests per minute

## Monitoring

The API provides comprehensive monitoring:
- Health check endpoints
- Prometheus metrics
- Request/response logging
- Performance metrics

## Examples

### Creating an Agent

```bash
curl -X POST "http://localhost:8000/api/v1/agents" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "marketing_expert",
    "description": "A marketing strategy specialist",
    "agent_type": "marketing",
    "capabilities": ["strategy", "campaigns", "analytics"],
    "personality_traits": ["creative", "data-driven", "results-oriented"],
    "business_domain": "marketing"
  }'
```

### Sending a Message

```bash
curl -X POST "http://localhost:8000/api/v1/agents/marketing_expert/message" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Help me create a marketing campaign for a new product",
    "message_type": "text",
    "priority": "high",
    "sender_id": "user123",
    "conversation_id": "conv789"
  }'
```

### Checking Agent Health

```bash
curl "http://localhost:8000/api/v1/agents/marketing_expert/health"
```

## SDK and Client Libraries

The API is designed to be easily consumed by various client libraries. The OpenAPI specification is available at `/docs` when the application is running.
