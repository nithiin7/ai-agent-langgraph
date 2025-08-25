.PHONY: help install install-dev test lint format clean run run-api run-langgraph docker-build docker-run docker-stop logs

# Default target
help:
	@echo "AI Agent LangGraph - Available commands:"
	@echo ""
	@echo "Development:"
	@echo "  install       - Install production dependencies"
	@echo "  install-dev   - Install development dependencies"
	@echo "  test          - Run tests with coverage"
	@echo "  lint          - Run linting checks"
	@echo "  format        - Format code with black and isort"
	@echo "  clean         - Clean up generated files"
	@echo ""
	@echo "Running:"
	@echo "  run           - Run the application (LangGraph mode)"
	@echo "  run-api       - Run the FastAPI server"
	@echo "  run-langgraph - Run the LangGraph runtime"
	@echo ""
	@echo "Docker:"
	@echo "  docker-build  - Build Docker image"
	@echo "  docker-run    - Run with Docker Compose"
	@echo "  docker-stop   - Stop Docker Compose services"
	@echo ""
	@echo "Utilities:"
	@echo "  logs          - View application logs"
	@echo "  health        - Check application health"

# Installation
install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -e ".[dev]"

# Testing and quality
test:
	pytest tests/ -v --cov=src --cov-report=html --cov-report=term-missing

lint:
	flake8 src/ tests/
	mypy src/

format:
	black src/ tests/
	isort src/ tests/

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/ .coverage htmlcov/ .pytest_cache/
	rm -f idea*.md agent*.py

# Running the application
run:
	RUN_MODE=langgraph python -m src.main

run-api:
	RUN_MODE=api python -m src.main

run-langgraph:
	RUN_MODE=langgraph python -m src.main

# Docker commands
docker-build:
	docker build -t ai-agent-langgraph .

docker-run:
	docker-compose up -d

docker-stop:
	docker-compose down

docker-logs:
	docker-compose logs -f

# Utilities
logs:
	tail -f logs/app.log

health:
	curl -f http://localhost:8000/health || echo "Health check failed"

# Development setup
setup-dev:
	@echo "Setting up development environment..."
	python -m venv venv
	@echo "Virtual environment created. Activate it with:"
	@echo "source venv/bin/activate  # On Unix/macOS"
	@echo "venv\\Scripts\\activate     # On Windows"
	@echo ""
	@echo "Then run: make install-dev"

# Production setup
setup-prod:
	@echo "Setting up production environment..."
	@echo "1. Copy env.example to .env and configure"
	@echo "2. Set OPENAI_API_KEY environment variable"
	@echo "3. Run: make install"
	@echo "4. Run: make run-api"

# Quick start
quickstart:
	@echo "Quick start guide:"
	@echo "1. make setup-dev"
	@echo "2. source venv/bin/activate  # or activate on Windows"
	@echo "3. make install-dev"
	@echo "4. Copy env.example to .env and set OPENAI_API_KEY"
	@echo "5. make run-api"
	@echo "6. Open http://localhost:8000/docs in your browser"
