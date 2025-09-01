#!/usr/bin/env python3
"""
FinReflectKG Startup Script
"""

import sys
import os
import asyncio
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.main import app
from src.utils.config import get_settings, create_directories
from loguru import logger


def setup_logging():
    """Setup logging configuration"""
    settings = get_settings()
    
    # Create logs directory
    Path(settings.log_file).parent.mkdir(parents=True, exist_ok=True)
    
    # Configure loguru
    logger.remove()  # Remove default handler
    logger.add(
        sys.stdout,
        level=settings.log_level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}"
    )
    logger.add(
        settings.log_file,
        level=settings.log_level,
        rotation="10 MB",
        retention="7 days",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}"
    )


def main():
    """Main entry point"""
    try:
        # Setup
        setup_logging()
        create_directories()
        
        settings = get_settings()
        
        logger.info("Starting FinReflectKG...")
        logger.info(f"Version: {settings.version}")
        logger.info(f"Debug mode: {settings.debug}")
        logger.info(f"Host: {settings.host}")
        logger.info(f"Port: {settings.port}")
        
        # Import uvicorn here to avoid issues with async context
        import uvicorn
        
        # Run the application
        uvicorn.run(
            "src.main:app",
            host=settings.host,
            port=settings.port,
            reload=settings.debug,
            log_level="info"
        )
        
    except KeyboardInterrupt:
        logger.info("Shutting down FinReflectKG...")
    except Exception as e:
        logger.error(f"Error starting FinReflectKG: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
