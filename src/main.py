"""
Main application entry point for FinReflectKG
"""

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from contextlib import asynccontextmanager
import logging
from loguru import logger

from src.api.routes import graph_routes, analytics_routes, data_routes
from src.utils.config import get_settings
from src.utils.database import init_database, close_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting FinReflectKG application...")
    await init_database()
    logger.info("Database initialized successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down FinReflectKG application...")
    await close_database()
    logger.info("Application shutdown complete")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application"""
    settings = get_settings()
    
    app = FastAPI(
        title="FinReflectKG API",
        description="Financial Knowledge Graphs API",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan
    )
    
    # Add middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(GZipMiddleware, minimum_size=1000)
    
    # Include routers
    app.include_router(graph_routes.router, prefix="/api/v1/graph", tags=["Graph Operations"])
    app.include_router(analytics_routes.router, prefix="/api/v1/analytics", tags=["Analytics"])
    app.include_router(data_routes.router, prefix="/api/v1/data", tags=["Data Management"])
    
    @app.get("/")
    async def root():
        """Root endpoint"""
        return {
            "message": "Welcome to FinReflectKG API",
            "version": "1.0.0",
            "docs": "/docs",
            "status": "running"
        }
    
    @app.get("/health")
    async def health_check():
        """Health check endpoint"""
        return {"status": "healthy", "service": "FinReflectKG"}
    
    return app


app = create_app()


if __name__ == "__main__":
    settings = get_settings()
    uvicorn.run(
        "src.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info"
    )
