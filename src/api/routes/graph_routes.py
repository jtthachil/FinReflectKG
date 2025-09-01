"""
Graph routes for FinReflectKG API
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

from src.models.graph import FinancialKnowledgeGraph
from src.models.entities import FinancialEntity, EntityType
from src.models.relationships import GenericRelationship, RelationshipType
from src.graph_builder.graph_manager import GraphManager
from src.utils.database import get_neo4j_graph

router = APIRouter()


@router.get("/")
async def get_graphs():
    """Get all graphs"""
    try:
        graph_manager = GraphManager()
        graphs = await graph_manager.list_graphs()
        return {"graphs": graphs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}")
async def get_graph(graph_id: str):
    """Get a specific graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        return graph
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/")
async def create_graph(graph_data: Dict[str, Any]):
    """Create a new graph"""
    try:
        graph_manager = GraphManager()
        graph_id = str(uuid.uuid4())
        
        graph = FinancialKnowledgeGraph(
            id=graph_id,
            name=graph_data.get("name", f"Graph_{graph_id}"),
            description=graph_data.get("description", ""),
            metadata=graph_data.get("metadata", {})
        )
        
        await graph_manager.save_graph(graph)
        return {"graph_id": graph_id, "message": "Graph created successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{graph_id}")
async def delete_graph(graph_id: str):
    """Delete a graph"""
    try:
        graph_manager = GraphManager()
        success = await graph_manager.delete_graph(graph_id)
        if not success:
            raise HTTPException(status_code=404, detail="Graph not found")
        return {"message": "Graph deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{graph_id}/nodes")
async def add_node(graph_id: str, entity: FinancialEntity):
    """Add a node to a graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        node_id = graph.add_node(entity)
        await graph_manager.save_graph(graph)
        
        return {"node_id": node_id, "message": "Node added successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/nodes")
async def get_nodes(
    graph_id: str,
    entity_type: Optional[EntityType] = Query(None, description="Filter by entity type"),
    limit: int = Query(100, description="Maximum number of nodes to return")
):
    """Get nodes from a graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        nodes = graph.nodes
        if entity_type:
            nodes = [node for node in nodes if node.entity.type == entity_type]
        
        nodes = nodes[:limit]
        return {"nodes": [node.dict() for node in nodes]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/nodes/{node_id}")
async def get_node(graph_id: str, node_id: str):
    """Get a specific node from a graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        node = graph.get_node(node_id)
        if not node:
            raise HTTPException(status_code=404, detail="Node not found")
        
        return node
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/nodes/{node_id}/neighbors")
async def get_neighbors(graph_id: str, node_id: str):
    """Get neighboring nodes of a specific node"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        neighbors = graph.get_neighbors(node_id)
        return {"neighbors": [node.dict() for node in neighbors]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{graph_id}/edges")
async def add_edge(graph_id: str, edge_data: Dict[str, Any]):
    """Add an edge to a graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        relationship = GenericRelationship(**edge_data["relationship"])
        edge_id = graph.add_edge(
            edge_data["source_id"],
            edge_data["target_id"],
            relationship,
            edge_data.get("properties")
        )
        
        await graph_manager.save_graph(graph)
        return {"edge_id": edge_id, "message": "Edge added successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/edges")
async def get_edges(
    graph_id: str,
    relationship_type: Optional[RelationshipType] = Query(None, description="Filter by relationship type"),
    limit: int = Query(100, description="Maximum number of edges to return")
):
    """Get edges from a graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        edges = graph.edges
        if relationship_type:
            edges = [edge for edge in edges if edge.relationship.relationship_type == relationship_type]
        
        edges = edges[:limit]
        return {"edges": [edge.dict() for edge in edges]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/statistics")
async def get_graph_statistics(graph_id: str):
    """Get graph statistics"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        stats = graph.get_statistics()
        return stats
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{graph_id}/filter")
async def filter_graph(graph_id: str, filter_data: Dict[str, Any]):
    """Filter graph by entity type"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        entity_type = EntityType(filter_data["entity_type"])
        filtered_graph = graph.filter_by_entity_type(entity_type)
        
        # Save filtered graph
        await graph_manager.save_graph(filtered_graph)
        
        return {
            "filtered_graph_id": filtered_graph.id,
            "message": "Graph filtered successfully",
            "statistics": filtered_graph.get_statistics()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/export")
async def export_graph(graph_id: str, format: str = Query("json", description="Export format")):
    """Export graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        if format.lower() == "json":
            return {"graph": graph.dict()}
        elif format.lower() == "networkx":
            nx_graph = graph.to_networkx()
            # Convert to dict format
            graph_dict = {
                "nodes": [{"id": node, **data} for node, data in nx_graph.nodes(data=True)],
                "edges": [{"source": u, "target": v, **data} for u, v, data in nx_graph.edges(data=True)]
            }
            return {"graph": graph_dict}
        else:
            raise HTTPException(status_code=400, detail="Unsupported format")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
