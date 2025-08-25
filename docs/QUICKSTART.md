# Quick Start Guide

## Prerequisites

- Python 3.9+
- OpenAI API key
- Git

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd ai-agent-langgraph
```

### 2. Set Up Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
# Install production dependencies
pip install -r requirements.txt

# Or install development dependencies
pip install -e ".[dev]"
```

### 4. Configure Environment

```bash
# Copy environment template
cp env.example .env

# Edit .env file and set your OpenAI API key
# OPENAI_API_KEY=your_actual_api_key_here
```

## Running the Application

### Option 1: Using the Makefile (Recommended)

```bash
# Run in LangGraph mode (default)
make run

# Run FastAPI server
make run-api

# Run both (not recommended for production)
make run-both
```

### Option 2: Using Python Directly

```bash
# Run in LangGraph mode
RUN_MODE=langgraph python -m src.main

# Run FastAPI server
RUN_MODE=api python -m src.main
```

### Option 3: Using the Startup Script

```bash
# Make executable and run
chmod +x start.sh
./start.sh
```

## Using the API

### 1. Start the API Server

```bash
make run-api
```

### 2. Access the API

- **Interactive API docs**: http://localhost:8000/docs
- **Health check**: http://localhost:8000/health
- **Metrics**: http://localhost:8000/metrics

### 3. Create Your First Agent

```bash
curl -X POST "http://localhost:8000/api/v1/agents" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my_first_agent",
    "description": "A helpful AI assistant",
    "agent_type": "general",
    "capabilities": ["conversation", "help"],
    "personality_traits": ["friendly", "helpful"]
  }'
```

### 4. Send a Message to Your Agent

```bash
curl -X POST "http://localhost:8000/api/v1/agents/my_first_agent/message" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Hello! Can you help me with a business idea?",
    "message_type": "text",
    "priority": "normal"
  }'
```

## Development

### Running Tests

```bash
# Run all tests
make test

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

### Code Quality

```bash
# Format code
make format

# Lint code
make lint

# Type checking
mypy src/
```

### Pre-commit Hooks

```bash
# Install pre-commit hooks
pre-commit install

# Run on all files
pre-commit run --all-files
```

## Docker

### Development

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Production

```bash
# Build and deploy
./scripts/deploy.sh

# Or manually
docker-compose -f docker-compose.prod.yml up -d
```

## Monitoring

### Prometheus

- **URL**: http://localhost:9090
- **Targets**: The application automatically exposes metrics at `/metrics`

### Grafana

- **URL**: http://localhost:3000
- **Username**: admin
- **Password**: admin
- **Dashboard**: AI Agent LangGraph Dashboard

## Troubleshooting

### Common Issues

1. **OpenAI API Key Error**
   - Ensure your `.env` file has the correct API key
   - Check that the key is valid and has sufficient credits

2. **Port Already in Use**
   - Change the port in `.env` file
   - Or kill the process using the port

3. **Import Errors**
   - Ensure you're in the virtual environment
   - Check that all dependencies are installed
   - Verify Python path includes `src/`

4. **Agent Creation Fails**
   - Check OpenAI API key and credits
   - Verify the template agent file exists
   - Check file permissions

### Getting Help

- Check the logs in the `logs/` directory
- Review the API documentation at `/docs`
- Check the health endpoint at `/health`
- Review the metrics at `/metrics`

## Next Steps

1. **Customize Agents**: Modify the base agent template in `src/agents/agent.py`
2. **Add New Capabilities**: Extend the base agent class with new methods
3. **Integrate External Services**: Add new API endpoints for external integrations
4. **Scale Up**: Use Docker Compose or Kubernetes for production deployment
5. **Monitor**: Set up alerting and advanced monitoring with Grafana

## Examples

### Custom Agent Template

```python
from .base_agent import BaseAgent

class CustomAgent(BaseAgent):
    def get_system_message(self) -> str:
        return "You are a specialized agent for..."
    
    async def process_message(self, message, ctx):
        # Custom processing logic
        return response
```

### API Integration

```python
import requests

# Create agent via API
response = requests.post(
    "http://localhost:8000/api/v1/agents",
    json={
        "name": "api_agent",
        "description": "Created via API"
    }
)

# Send message
response = requests.post(
    "http://localhost:8000/api/v1/agents/api_agent/message",
    json={"content": "Hello from API!"}
)
```

This quick start guide should get you up and running with the AI Agent LangGraph application in no time!
