#!/bin/bash

# AI Agent LangGraph Startup Script

set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting AI Agent LangGraph...${NC}"

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Warning: .env file not found. Copying from env.example...${NC}"
    cp env.example .env
    echo -e "${YELLOW}Please edit .env file and set your OPENAI_API_KEY${NC}"
    echo -e "${YELLOW}Then run this script again.${NC}"
    exit 1
fi

# Check if OPENAI_API_KEY is set
if ! grep -q "OPENAI_API_KEY=your_openai_api_key_here" .env; then
    echo -e "${GREEN}Environment configured. Starting application...${NC}"
else
    echo -e "${YELLOW}Please set your OPENAI_API_KEY in the .env file${NC}"
    exit 1
fi

# Create logs directory if it doesn't exist
mkdir -p logs

# Determine run mode
RUN_MODE=${RUN_MODE:-"langgraph"}
echo -e "${GREEN}Running in ${RUN_MODE} mode${NC}"

# Start the application
case $RUN_MODE in
    "api")
        echo -e "${GREEN}Starting FastAPI server...${NC}"
        python -m src.main
        ;;
    "langgraph")
        echo -e "${GREEN}Starting LangGraph runtime...${NC}"
        python -m src.main
        ;;
    "both")
        echo -e "${GREEN}Starting both API and LangGraph...${NC}"
        python -m src.main
        ;;
    *)
        echo -e "${YELLOW}Invalid RUN_MODE: $RUN_MODE. Using 'langgraph'${NC}"
        RUN_MODE=langgraph python -m src.main
        ;;
esac
