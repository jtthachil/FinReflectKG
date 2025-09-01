"""
Database utilities for FinReflectKG
"""

import asyncio
from typing import Optional
from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from py2neo import Graph
import redis.asyncio as redis
from loguru import logger

from src.utils.config import get_settings


# Global database connections
_engine = None
_session_factory = None
_neo4j_graph = None
_redis_client = None


async def init_database():
    """Initialize database connections"""
    global _engine, _session_factory, _neo4j_graph, _redis_client
    
    settings = get_settings()
    
    try:
        # Initialize SQL database
        if settings.database_url.startswith("sqlite"):
            # Convert to async URL for SQLite
            async_url = settings.database_url.replace("sqlite:///", "sqlite+aiosqlite:///")
        else:
            async_url = settings.database_url.replace("postgresql://", "postgresql+asyncpg://")
        
        _engine = create_async_engine(
            async_url,
            echo=settings.debug,
            pool_pre_ping=True,
            pool_recycle=300
        )
        
        _session_factory = sessionmaker(
            _engine, class_=AsyncSession, expire_on_commit=False
        )
        
        # Initialize Neo4j
        _neo4j_graph = Graph(
            settings.neo4j_uri,
            auth=(settings.neo4j_user, settings.neo4j_password)
        )
        
        # Test Neo4j connection
        _neo4j_graph.run("RETURN 1")
        logger.info("Neo4j connection established")
        
        # Initialize Redis
        _redis_client = redis.from_url(settings.redis_url)
        await _redis_client.ping()
        logger.info("Redis connection established")
        
        logger.info("All database connections initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize database connections: {e}")
        raise


async def close_database():
    """Close database connections"""
    global _engine, _redis_client
    
    try:
        if _engine:
            await _engine.dispose()
            logger.info("SQL database connection closed")
        
        if _redis_client:
            await _redis_client.close()
            logger.info("Redis connection closed")
            
    except Exception as e:
        logger.error(f"Error closing database connections: {e}")


def get_session() -> AsyncSession:
    """Get database session"""
    if _session_factory is None:
        raise RuntimeError("Database not initialized. Call init_database() first.")
    return _session_factory()


def get_neo4j_graph() -> Graph:
    """Get Neo4j graph instance"""
    if _neo4j_graph is None:
        raise RuntimeError("Neo4j not initialized. Call init_database() first.")
    return _neo4j_graph


async def get_redis_client() -> redis.Redis:
    """Get Redis client"""
    if _redis_client is None:
        raise RuntimeError("Redis not initialized. Call init_database() first.")
    return _redis_client


async def health_check() -> dict:
    """Check health of all database connections"""
    health_status = {
        "sql": False,
        "neo4j": False,
        "redis": False
    }
    
    try:
        # Check SQL database
        async with get_session() as session:
            await session.execute("SELECT 1")
        health_status["sql"] = True
    except Exception as e:
        logger.error(f"SQL health check failed: {e}")
    
    try:
        # Check Neo4j
        graph = get_neo4j_graph()
        graph.run("RETURN 1")
        health_status["neo4j"] = True
    except Exception as e:
        logger.error(f"Neo4j health check failed: {e}")
    
    try:
        # Check Redis
        redis_client = await get_redis_client()
        await redis_client.ping()
        health_status["redis"] = True
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
    
    return health_status
