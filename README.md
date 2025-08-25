# AI Agent LangGraph

A production-ready LangGraph application for creating and managing AI agents using AutoGen Core and AutoGen AgentChat.

## Features

- **Dynamic Agent Creation**: Automatically generate new AI agents with unique personalities and capabilities
- **Multi-Agent Communication**: Agents can collaborate and refine ideas together
- **Production-Ready**: Includes monitoring, logging, error handling, and health checks
- **REST API**: FastAPI-based API for external integrations
- **Scalable Architecture**: Built with async/await patterns and proper separation of concerns
- **Configuration Management**: Environment-based configuration with validation
- **Monitoring & Metrics**: Prometheus metrics and health check endpoints

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   FastAPI App  │    │   Creator Agent │    │  Dynamic Agents │
│   (REST API)   │◄──►│   (Generator)   │◄──►│   (Generated)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Monitoring   │    │   Message Bus   │    │   Agent Store   │
│   & Metrics    │    │   (LangGraph)   │    │   (File-based)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.9+
- OpenAI API key
- Redis (optional, for production)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ai-agent-langgraph
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your OpenAI API key and other settings
```

### Running the Application

#### Development Mode
```bash
python -m src.main
```

#### Production Mode
```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

#### Using the REST API
```bash
# Create a new agent
curl -X POST "http://localhost:8000/api/v1/agents" \
  -H "Content-Type: application/json" \
  -d '{"name": "business_advisor", "description": "A business strategy expert"}'

# List all agents
curl "http://localhost:8000/api/v1/agents"

# Get agent details
curl "http://localhost:8000/api/v1/agents/business_advisor"
```

## Configuration

The application uses environment variables for configuration. See `.env.example` for all available options:

```bash
# OpenAI Configuration
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
OPENAI_TEMPERATURE=0.7

# Application Configuration
APP_ENV=development
LOG_LEVEL=INFO
MAX_AGENTS=20

# Redis Configuration (optional)
REDIS_URL=redis://localhost:6379
```

## Development

### Project Structure
```
ai-agent-langgraph/
├── src/
│   ├── __init__.py
│   ├── main.py                 # Main application entry point
│   ├── api/                    # FastAPI application
│   ├── agents/                 # Agent implementations
│   ├── core/                   # Core functionality
│   ├── services/               # Business logic services
│   └── utils/                  # Utility functions
├── tests/                      # Test suite
├── docs/                       # Documentation
├── scripts/                    # Utility scripts
├── .env.example               # Environment template
├── requirements.txt            # Dependencies
├── pyproject.toml             # Project configuration
└── README.md                  # This file
```

### Running Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test file
pytest tests/test_agents.py
```

### Code Quality
```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Lint code
flake8 src/ tests/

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

## API Documentation

Once the application is running, you can access:

- **Interactive API docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health check**: http://localhost:8000/health
- **Metrics**: http://localhost:8000/metrics

## Monitoring & Observability

### Health Checks
- `/health` - Basic health status
- `/health/detailed` - Detailed health information

### Metrics
- Prometheus metrics at `/metrics`
- Custom metrics for agent creation, message processing, etc.

### Logging
- Structured logging with structlog
- Configurable log levels
- JSON format for production

## Deployment

### Docker
```bash
# Build image
docker build -t ai-agent-langgraph .

# Run container
docker run -p 8000:8000 ai-agent-langgraph
```

### Kubernetes
See `k8s/` directory for Kubernetes manifests.

### Environment Variables
Set appropriate environment variables for your deployment environment:
- `APP_ENV=production`
- `LOG_LEVEL=WARNING`
- `OPENAI_API_KEY`
- `REDIS_URL` (if using Redis)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For support and questions:
- Create an issue on GitHub
- Check the documentation in the `docs/` directory
- Review the API documentation at `/docs` when running the application

## Roadmap

- [ ] WebSocket support for real-time agent communication
- [ ] Agent persistence and state management
- [ ] Advanced agent templates and customization
- [ ] Integration with external AI services
- [ ] Agent performance analytics
- [ ] Multi-tenant support
- [ ] Advanced security features
