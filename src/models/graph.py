"""
Graph model for financial knowledge graph
"""

from typing import List, Dict, Any, Optional, Set
from pydantic import BaseModel, Field
from datetime import datetime
import networkx as nx
import json

from .entities import FinancialEntity, EntityType
from .relationships import GenericRelationship, RelationshipType


class GraphNode(BaseModel):
    """Node in the financial knowledge graph"""
    id: str = Field(..., description="Node identifier")
    entity: FinancialEntity = Field(..., description="Financial entity")
    properties: Dict[str, Any] = Field(default_factory=dict, description="Additional node properties")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class GraphEdge(BaseModel):
    """Edge in the financial knowledge graph"""
    id: str = Field(..., description="Edge identifier")
    source_id: str = Field(..., description="Source node ID")
    target_id: str = Field(..., description="Target node ID")
    relationship: GenericRelationship = Field(..., description="Relationship data")
    properties: Dict[str, Any] = Field(default_factory=dict, description="Additional edge properties")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class FinancialKnowledgeGraph(BaseModel):
    """Financial knowledge graph model"""
    id: str = Field(..., description="Graph identifier")
    name: str = Field(..., description="Graph name")
    description: Optional[str] = Field(None, description="Graph description")
    nodes: List[GraphNode] = Field(default_factory=list, description="Graph nodes")
    edges: List[GraphEdge] = Field(default_factory=list, description="Graph edges")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Graph metadata")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
    
    def add_node(self, entity: FinancialEntity, properties: Optional[Dict[str, Any]] = None) -> str:
        """Add a node to the graph"""
        node_id = f"{entity.type.value}_{entity.id}"
        
        # Check if node already exists
        if any(node.id == node_id for node in self.nodes):
            return node_id
        
        node = GraphNode(
            id=node_id,
            entity=entity,
            properties=properties or {}
        )
        self.nodes.append(node)
        self.updated_at = datetime.utcnow()
        return node_id
    
    def add_edge(self, source_id: str, target_id: str, relationship: GenericRelationship, 
                 properties: Optional[Dict[str, Any]] = None) -> str:
        """Add an edge to the graph"""
        edge_id = f"{source_id}_{relationship.relationship_type.value}_{target_id}"
        
        # Check if edge already exists
        if any(edge.id == edge_id for edge in self.edges):
            return edge_id
        
        edge = GraphEdge(
            id=edge_id,
            source_id=source_id,
            target_id=target_id,
            relationship=relationship,
            properties=properties or {}
        )
        self.edges.append(edge)
        self.updated_at = datetime.utcnow()
        return edge_id
    
    def get_node(self, node_id: str) -> Optional[GraphNode]:
        """Get a node by ID"""
        for node in self.nodes:
            if node.id == node_id:
                return node
        return None
    
    def get_edges(self, node_id: str) -> List[GraphEdge]:
        """Get all edges connected to a node"""
        edges = []
        for edge in self.edges:
            if edge.source_id == node_id or edge.target_id == node_id:
                edges.append(edge)
        return edges
    
    def get_neighbors(self, node_id: str) -> List[GraphNode]:
        """Get neighboring nodes"""
        neighbors = []
        for edge in self.edges:
            if edge.source_id == node_id:
                neighbor = self.get_node(edge.target_id)
                if neighbor:
                    neighbors.append(neighbor)
            elif edge.target_id == node_id:
                neighbor = self.get_node(edge.source_id)
                if neighbor:
                    neighbors.append(neighbor)
        return neighbors
    
    def to_networkx(self) -> nx.Graph:
        """Convert to NetworkX graph"""
        G = nx.Graph()
        
        # Add nodes
        for node in self.nodes:
            G.add_node(node.id, **node.entity.dict(), **node.properties)
        
        # Add edges
        for edge in self.edges:
            G.add_edge(
                edge.source_id, 
                edge.target_id, 
                **edge.relationship.dict(), 
                **edge.properties
            )
        
        return G
    
    def from_networkx(self, G: nx.Graph):
        """Load from NetworkX graph"""
        self.nodes.clear()
        self.edges.clear()
        
        # Add nodes
        for node_id, node_data in G.nodes(data=True):
            # Extract entity data
            entity_data = {k: v for k, v in node_data.items() 
                          if k in ['id', 'type', 'name', 'symbol', 'properties']}
            entity = FinancialEntity(**entity_data)
            
            # Extract properties
            properties = {k: v for k, v in node_data.items() 
                         if k not in ['id', 'type', 'name', 'symbol', 'properties']}
            
            self.add_node(entity, properties)
        
        # Add edges
        for source, target, edge_data in G.edges(data=True):
            # Extract relationship data
            rel_data = {k: v for k, v in edge_data.items() 
                       if k in ['id', 'source_id', 'target_id', 'relationship_type', 'properties']}
            relationship = GenericRelationship(**rel_data)
            
            # Extract properties
            properties = {k: v for k, v in edge_data.items() 
                         if k not in ['id', 'source_id', 'target_id', 'relationship_type', 'properties']}
            
            self.add_edge(source, target, relationship, properties)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get graph statistics"""
        node_types = {}
        edge_types = {}
        
        for node in self.nodes:
            node_type = node.entity.type.value
            node_types[node_type] = node_types.get(node_type, 0) + 1
        
        for edge in self.edges:
            edge_type = edge.relationship.relationship_type.value
            edge_types[edge_type] = edge_types.get(edge_type, 0) + 1
        
        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "node_types": node_types,
            "edge_types": edge_types,
            "density": len(self.edges) / (len(self.nodes) * (len(self.nodes) - 1)) if len(self.nodes) > 1 else 0
        }
    
    def filter_by_entity_type(self, entity_type: EntityType) -> 'FinancialKnowledgeGraph':
        """Filter graph by entity type"""
        filtered_graph = FinancialKnowledgeGraph(
            id=f"{self.id}_filtered_{entity_type.value}",
            name=f"{self.name} - {entity_type.value}",
            description=f"Filtered view of {self.name} showing only {entity_type.value} entities"
        )
        
        # Add nodes of specified type
        for node in self.nodes:
            if node.entity.type == entity_type:
                filtered_graph.nodes.append(node)
        
        # Add edges between filtered nodes
        filtered_node_ids = {node.id for node in filtered_graph.nodes}
        for edge in self.edges:
            if edge.source_id in filtered_node_ids and edge.target_id in filtered_node_ids:
                filtered_graph.edges.append(edge)
        
        return filtered_graph
    
    def to_json(self) -> str:
        """Export graph to JSON"""
        return self.json()
    
    @classmethod
    def from_json(cls, json_str: str) -> 'FinancialKnowledgeGraph':
        """Import graph from JSON"""
        data = json.loads(json_str)
        return cls(**data)
