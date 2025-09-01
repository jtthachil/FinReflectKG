"""
Base data ingestion class
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import asyncio
from datetime import datetime
import pandas as pd

from src.models.entities import FinancialEntity, EntityType
from src.models.relationships import GenericRelationship, RelationshipType
from src.models.graph import FinancialKnowledgeGraph


class DataIngestionBase(ABC):
    """Base class for data ingestion"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.name = self.__class__.__name__
    
    @abstractmethod
    async def connect(self) -> bool:
        """Connect to data source"""
        pass
    
    @abstractmethod
    async def disconnect(self) -> bool:
        """Disconnect from data source"""
        pass
    
    @abstractmethod
    async def get_entities(self, filters: Optional[Dict[str, Any]] = None) -> List[FinancialEntity]:
        """Get entities from data source"""
        pass
    
    @abstractmethod
    async def get_relationships(self, filters: Optional[Dict[str, Any]] = None) -> List[GenericRelationship]:
        """Get relationships from data source"""
        pass
    
    @abstractmethod
    async def get_historical_data(self, entity_id: str, start_date: datetime, 
                                end_date: datetime) -> pd.DataFrame:
        """Get historical data for an entity"""
        pass
    
    async def ingest_to_graph(self, graph: FinancialKnowledgeGraph, 
                            filters: Optional[Dict[str, Any]] = None) -> FinancialKnowledgeGraph:
        """Ingest data into a knowledge graph"""
        try:
            # Connect to data source
            if not await self.connect():
                raise Exception(f"Failed to connect to {self.name}")
            
            # Get entities
            entities = await self.get_entities(filters)
            
            # Add entities to graph
            for entity in entities:
                graph.add_node(entity)
            
            # Get relationships
            relationships = await self.get_relationships(filters)
            
            # Add relationships to graph
            for rel in relationships:
                source_id = f"{rel.source_id}"
                target_id = f"{rel.target_id}"
                
                # Check if both nodes exist
                if graph.get_node(source_id) and graph.get_node(target_id):
                    graph.add_edge(source_id, target_id, rel)
            
            return graph
            
        except Exception as e:
            raise Exception(f"Error ingesting data from {self.name}: {str(e)}")
        
        finally:
            await self.disconnect()
    
    async def validate_data(self, data: Any) -> bool:
        """Validate ingested data"""
        if data is None:
            return False
        
        if isinstance(data, list) and len(data) == 0:
            return False
        
        return True
    
    def get_metadata(self) -> Dict[str, Any]:
        """Get ingestion metadata"""
        return {
            "name": self.name,
            "config": self.config,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def health_check(self) -> Dict[str, Any]:
        """Check health of data source"""
        try:
            connected = await self.connect()
            if connected:
                await self.disconnect()
                return {
                    "status": "healthy",
                    "source": self.name,
                    "connected": True
                }
            else:
                return {
                    "status": "unhealthy",
                    "source": self.name,
                    "connected": False,
                    "error": "Failed to connect"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "source": self.name,
                "connected": False,
                "error": str(e)
            }
