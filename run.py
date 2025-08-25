#!/usr/bin/env python3
"""Simple script to run the AI Agent LangGraph application."""

import os
import sys
from pathlib import Path

# Add src to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

if __name__ == "__main__":
    # Set default run mode if not specified
    if "RUN_MODE" not in os.environ:
        os.environ["RUN_MODE"] = "langgraph"
    
    # Import and run main
    from src.main import main
    import asyncio
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
    except Exception as e:
        print(f"Application error: {e}")
        sys.exit(1)
