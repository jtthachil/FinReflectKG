"""
Graph manager for FinReflectKG
"""

import json
import asyncio
from typing import List, Optional, Dict, Any
from datetime import datetime
import os
from pathlib import Path
from loguru import logger

from src.models.graph import FinancialKnowledgeGraph
from src.utils.config import get_settings
from src.utils.database import get_neo4j_graph, get_redis_client


class GraphManager:
    """Manages graph storage and retrieval"""
    
    def __init__(self):
        self.settings = get_settings()
        self.storage_dir = Path(self.settings.data_dir) / "graphs"
        self.storage_dir.mkdir(parents=True, exist_ok=True)
    
    async def save_graph(self, graph: FinancialKnowledgeGraph) -> bool:
        """Save graph to storage"""
        try:
            # Save to file system
            file_path = self.storage_dir / f"{graph.id}.json"
            with open(file_path, 'w') as f:
                json.dump(graph.dict(), f, indent=2, default=str)
            
            # Save to Neo4j
            await self._save_to_neo4j(graph)
            
            # Cache in Redis
            await self._cache_graph(graph)
            
            logger.info(f"Graph {graph.id} saved successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save graph {graph.id}: {e}")
            return False
    
    async def get_graph(self, graph_id: str) -> Optional[FinancialKnowledgeGraph]:
        """Get graph from storage"""
        try:
            # Try to get from cache first
            cached_graph = await self._get_from_cache(graph_id)
            if cached_graph:
                return cached_graph
            
            # Get from file system
            file_path = self.storage_dir / f"{graph_id}.json"
            if not file_path.exists():
                return None
            
            with open(file_path, 'r') as f:
                graph_data = json.load(f)
            
            graph = FinancialKnowledgeGraph(**graph_data)
            
            # Cache the graph
            await self._cache_graph(graph)
            
            return graph
            
        except Exception as e:
            logger.error(f"Failed to get graph {graph_id}: {e}")
            return None
    
    async def delete_graph(self, graph_id: str) -> bool:
        """Delete graph from storage"""
        try:
            # Delete from file system
            file_path = self.storage_dir / f"{graph_id}.json"
            if file_path.exists():
                file_path.unlink()
            
            # Delete from Neo4j
            await self._delete_from_neo4j(graph_id)
            
            # Delete from cache
            await self._delete_from_cache(graph_id)
            
            logger.info(f"Graph {graph_id} deleted successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete graph {graph_id}: {e}")
            return False
    
    async def list_graphs(self) -> List[Dict[str, Any]]:
        """List all available graphs"""
        try:
            graphs = []
            
            for file_path in self.storage_dir.glob("*.json"):
                try:
                    with open(file_path, 'r') as f:
                        graph_data = json.load(f)
                    
                    graphs.append({
                        "id": graph_data["id"],
                        "name": graph_data["name"],
                        "description": graph_data.get("description", ""),
                        "created_at": graph_data["created_at"],
                        "updated_at": graph_data["updated_at"],
                        "node_count": len(graph_data.get("nodes", [])),
                        "edge_count": len(graph_data.get("edges", []))
                    })
                    
                except Exception as e:
                    logger.warning(f"Failed to read graph file {file_path}: {e}")
                    continue
            
            return sorted(graphs, key=lambda x: x["updated_at"], reverse=True)
            
        except Exception as e:
            logger.error(f"Failed to list graphs: {e}")
            return []
    
    async def _save_to_neo4j(self, graph: FinancialKnowledgeGraph):
        """Save graph to Neo4j"""
        try:
            neo4j_graph = get_neo4j_graph()
            
            # Clear existing graph data
            neo4j_graph.run(f"MATCH (n) WHERE n.graph_id = '{graph.id}' DETACH DELETE n")
            
            # Create graph node
            neo4j_graph.run("""
                CREATE (g:Graph {
                    id: $graph_id,
                    name: $name,
                    description: $description,
                    created_at: $created_at,
                    updated_at: $updated_at
                })
            """, graph_id=graph.id, name=graph.name, description=graph.description,
                 created_at=graph.created_at.isoformat(), updated_at=graph.updated_at.isoformat())
            
            # Create entity nodes
            for node in graph.nodes:
                entity = node.entity
                neo4j_graph.run("""
                    CREATE (e:Entity {
                        id: $id,
                        type: $type,
                        name: $name,
                        symbol: $symbol,
                        graph_id: $graph_id,
                        properties: $properties
                    })
                """, id=node.id, type=entity.type.value, name=entity.name,
                     symbol=entity.symbol, graph_id=graph.id, properties=json.dumps(entity.properties))
            
            # Create relationships
            for edge in graph.edges:
                neo4j_graph.run("""
                    MATCH (source:Entity {id: $source_id, graph_id: $graph_id})
                    MATCH (target:Entity {id: $target_id, graph_id: $graph_id})
                    CREATE (source)-[r:RELATES_TO {
                        id: $edge_id,
                        type: $rel_type,
                        properties: $properties
                    }]->(target)
                """, source_id=edge.source_id, target_id=edge.target_id, graph_id=graph.id,
                     edge_id=edge.id, rel_type=edge.relationship.relationship_type.value,
                     properties=json.dumps(edge.relationship.properties))
            
            logger.info(f"Graph {graph.id} saved to Neo4j")
            
        except Exception as e:
            logger.error(f"Failed to save graph to Neo4j: {e}")
    
    async def _delete_from_neo4j(self, graph_id: str):
        """Delete graph from Neo4j"""
        try:
            neo4j_graph = get_neo4j_graph()
            neo4j_graph.run(f"MATCH (n) WHERE n.graph_id = '{graph_id}' DETACH DELETE n")
            logger.info(f"Graph {graph_id} deleted from Neo4j")
        except Exception as e:
            logger.error(f"Failed to delete graph from Neo4j: {e}")
    
    async def _cache_graph(self, graph: FinancialKnowledgeGraph):
        """Cache graph in Redis"""
        try:
            redis_client = await get_redis_client()
            cache_key = f"graph:{graph.id}"
            cache_data = graph.json()
            
            await redis_client.setex(
                cache_key,
                self.settings.cache_ttl,
                cache_data
            )
            
            logger.debug(f"Graph {graph.id} cached in Redis")
            
        except Exception as e:
            logger.error(f"Failed to cache graph: {e}")
    
    async def _get_from_cache(self, graph_id: str) -> Optional[FinancialKnowledgeGraph]:
        """Get graph from Redis cache"""
        try:
            redis_client = await get_redis_client()
            cache_key = f"graph:{graph_id}"
            
            cached_data = await redis_client.get(cache_key)
            if cached_data:
                graph_data = json.loads(cached_data)
                return FinancialKnowledgeGraph(**graph_data)
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get graph from cache: {e}")
            return None
    
    async def _delete_from_cache(self, graph_id: str):
        """Delete graph from Redis cache"""
        try:
            redis_client = await get_redis_client()
            cache_key = f"graph:{graph_id}"
            await redis_client.delete(cache_key)
            logger.debug(f"Graph {graph_id} deleted from cache")
        except Exception as e:
            logger.error(f"Failed to delete graph from cache: {e}")
    
    async def get_graph_statistics(self, graph_id: str) -> Optional[Dict[str, Any]]:
        """Get graph statistics from Neo4j"""
        try:
            neo4j_graph = get_neo4j_graph()
            
            # Get node count by type
            node_stats = neo4j_graph.run("""
                MATCH (e:Entity {graph_id: $graph_id})
                RETURN e.type as type, count(e) as count
            """, graph_id=graph_id).data()
            
            # Get relationship count by type
            rel_stats = neo4j_graph.run("""
                MATCH (source:Entity {graph_id: $graph_id})-[r:RELATES_TO]->(target:Entity {graph_id: $graph_id})
                RETURN r.type as type, count(r) as count
            """, graph_id=graph_id).data()
            
            return {
                "node_types": {stat["type"]: stat["count"] for stat in node_stats},
                "relationship_types": {stat["type"]: stat["count"] for stat in rel_stats}
            }
            
        except Exception as e:
            logger.error(f"Failed to get graph statistics: {e}")
            return None
