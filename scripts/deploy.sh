#!/bin/bash

# AI Agent LangGraph Deployment Script
# This script deploys the application to production

set -e

# Configuration
APP_NAME="ai-agent-langgraph"
DOCKER_IMAGE="ai-agent-langgraph:latest"
DOCKER_COMPOSE_FILE="docker-compose.prod.yml"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if required tools are available
check_requirements() {
    log_info "Checking requirements..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose is not installed"
        exit 1
    fi
    
    log_info "Requirements check passed"
}

# Build Docker image
build_image() {
    log_info "Building Docker image..."
    docker build -t $DOCKER_IMAGE .
    log_info "Docker image built successfully"
}

# Deploy application
deploy() {
    log_info "Deploying application..."
    
    # Stop existing services
    if docker-compose -f $DOCKER_COMPOSE_FILE ps | grep -q "Up"; then
        log_info "Stopping existing services..."
        docker-compose -f $DOCKER_COMPOSE_FILE down
    fi
    
    # Start services
    log_info "Starting services..."
    docker-compose -f $DOCKER_COMPOSE_FILE up -d
    
    # Wait for services to be ready
    log_info "Waiting for services to be ready..."
    sleep 30
    
    # Check health
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        log_info "Application is healthy"
    else
        log_error "Application health check failed"
        exit 1
    fi
    
    log_info "Deployment completed successfully"
}

# Rollback deployment
rollback() {
    log_warn "Rolling back deployment..."
    
    # Stop current services
    docker-compose -f $DOCKED_COMPOSE_FILE down
    
    # Start previous version (if available)
    if [ -f "docker-compose.backup.yml" ]; then
        log_info "Starting previous version..."
        docker-compose -f docker-compose.backup.yml up -d
    fi
    
    log_info "Rollback completed"
}

# Main deployment logic
main() {
    log_info "Starting deployment of $APP_NAME"
    
    # Check requirements
    check_requirements
    
    # Build image
    build_image
    
    # Deploy
    deploy
    
    log_info "Deployment completed successfully!"
    log_info "Application is available at: http://localhost:8000"
    log_info "Health check: http://localhost:8000/health"
    log_info "API docs: http://localhost:8000/docs"
}

# Handle command line arguments
case "${1:-deploy}" in
    deploy)
        main
        ;;
    rollback)
        rollback
        ;;
    *)
        echo "Usage: $0 {deploy|rollback}"
        exit 1
        ;;
esac
