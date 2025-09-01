"""
Basic tests for FinReflectKG
"""

import pytest
import asyncio
from datetime import datetime

from src.models.entities import FinancialEntity, EntityType, Company
from src.models.relationships import GenericRelationship, RelationshipType
from src.models.graph import FinancialKnowledgeGraph


class TestFinancialEntity:
    """Test financial entity models"""
    
    def test_company_creation(self):
        """Test company entity creation"""
        company = Company(
            id="AAPL",
            name="Apple Inc.",
            ticker="AAPL",
            sector="Technology",
            industry="Consumer Electronics",
            country="USA",
            market_cap=2000000000000,
            employees=154000
        )
        
        assert company.id == "AAPL"
        assert company.name == "Apple Inc."
        assert company.ticker == "AAPL"
        assert company.sector == "Technology"
    
    def test_financial_entity_creation(self):
        """Test generic financial entity creation"""
        entity = FinancialEntity(
            id="test_entity",
            type=EntityType.COMPANY,
            name="Test Company",
            symbol="TEST",
            properties={"test_prop": "test_value"}
        )
        
        assert entity.id == "test_entity"
        assert entity.type == EntityType.COMPANY
        assert entity.name == "Test Company"
        assert entity.symbol == "TEST"


class TestRelationship:
    """Test relationship models"""
    
    def test_generic_relationship_creation(self):
        """Test generic relationship creation"""
        rel = GenericRelationship(
            id="test_rel",
            source_id="source_entity",
            target_id="target_entity",
            relationship_type=RelationshipType.OWNS,
            properties={"ownership_percentage": 50.0}
        )
        
        assert rel.id == "test_rel"
        assert rel.source_id == "source_entity"
        assert rel.target_id == "target_entity"
        assert rel.relationship_type == RelationshipType.OWNS
        assert rel.properties["ownership_percentage"] == 50.0


class TestFinancialKnowledgeGraph:
    """Test financial knowledge graph"""
    
    def test_graph_creation(self):
        """Test graph creation"""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph",
            description="A test financial knowledge graph"
        )
        
        assert graph.id == "test_graph"
        assert graph.name == "Test Graph"
        assert len(graph.nodes) == 0
        assert len(graph.edges) == 0
    
    def test_add_node(self):
        """Test adding nodes to graph"""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        entity = FinancialEntity(
            id="test_entity",
            type=EntityType.COMPANY,
            name="Test Company",
            symbol="TEST"
        )
        
        node_id = graph.add_node(entity)
        assert len(graph.nodes) == 1
        assert graph.nodes[0].entity.id == "test_entity"
        assert node_id == "company_test_entity"
    
    def test_add_edge(self):
        """Test adding edges to graph"""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add nodes first
        entity1 = FinancialEntity(
            id="entity1",
            type=EntityType.COMPANY,
            name="Company 1",
            symbol="C1"
        )
        entity2 = FinancialEntity(
            id="entity2",
            type=EntityType.COMPANY,
            name="Company 2",
            symbol="C2"
        )
        
        graph.add_node(entity1)
        graph.add_node(entity2)
        
        # Add relationship
        rel = GenericRelationship(
            id="test_rel",
            source_id="company_entity1",
            target_id="company_entity2",
            relationship_type=RelationshipType.OWNS
        )
        
        edge_id = graph.add_edge("company_entity1", "company_entity2", rel)
        assert len(graph.edges) == 1
        assert graph.edges[0].relationship.relationship_type == RelationshipType.OWNS
        assert edge_id == "company_entity1_owns_company_entity2"
    
    def test_get_node(self):
        """Test getting node by ID"""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        entity = FinancialEntity(
            id="test_entity",
            type=EntityType.COMPANY,
            name="Test Company",
            symbol="TEST"
        )
        
        graph.add_node(entity)
        node = graph.get_node("company_test_entity")
        
        assert node is not None
        assert node.entity.id == "test_entity"
    
    def test_get_neighbors(self):
        """Test getting neighboring nodes"""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add nodes
        entity1 = FinancialEntity(
            id="entity1",
            type=EntityType.COMPANY,
            name="Company 1",
            symbol="C1"
        )
        entity2 = FinancialEntity(
            id="entity2",
            type=EntityType.COMPANY,
            name="Company 2",
            symbol="C2"
        )
        entity3 = FinancialEntity(
            id="entity3",
            type=EntityType.COMPANY,
            name="Company 3",
            symbol="C3"
        )
        
        graph.add_node(entity1)
        graph.add_node(entity2)
        graph.add_node(entity3)
        
        # Add relationships
        rel1 = GenericRelationship(
            id="rel1",
            source_id="company_entity1",
            target_id="company_entity2",
            relationship_type=RelationshipType.OWNS
        )
        rel2 = GenericRelationship(
            id="rel2",
            source_id="company_entity1",
            target_id="company_entity3",
            relationship_type=RelationshipType.OWNS
        )
        
        graph.add_edge("company_entity1", "company_entity2", rel1)
        graph.add_edge("company_entity1", "company_entity3", rel2)
        
        neighbors = graph.get_neighbors("company_entity1")
        assert len(neighbors) == 2
        neighbor_ids = [n.entity.id for n in neighbors]
        assert "entity2" in neighbor_ids
        assert "entity3" in neighbor_ids
    
    def test_get_statistics(self):
        """Test graph statistics"""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add some nodes and edges
        for i in range(3):
            entity = FinancialEntity(
                id=f"entity{i}",
                type=EntityType.COMPANY,
                name=f"Company {i}",
                symbol=f"C{i}"
            )
            graph.add_node(entity)
        
        # Add some relationships
        for i in range(2):
            rel = GenericRelationship(
                id=f"rel{i}",
                source_id=f"company_entity{i}",
                target_id=f"company_entity{i+1}",
                relationship_type=RelationshipType.OWNS
            )
            graph.add_edge(f"company_entity{i}", f"company_entity{i+1}", rel)
        
        stats = graph.get_statistics()
        assert stats["total_nodes"] == 3
        assert stats["total_edges"] == 2
        assert "company" in stats["node_types"]
        assert stats["node_types"]["company"] == 3
        assert "owns" in stats["edge_types"]
        assert stats["edge_types"]["owns"] == 2


class TestGraphOperations:
    """Test graph operations"""
    
    def test_filter_by_entity_type(self):
        """Test filtering graph by entity type"""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add different types of entities
        company = FinancialEntity(
            id="company1",
            type=EntityType.COMPANY,
            name="Company 1",
            symbol="C1"
        )
        stock = FinancialEntity(
            id="stock1",
            type=EntityType.STOCK,
            name="Stock 1",
            symbol="S1"
        )
        person = FinancialEntity(
            id="person1",
            type=EntityType.PERSON,
            name="Person 1"
        )
        
        graph.add_node(company)
        graph.add_node(stock)
        graph.add_node(person)
        
        # Filter by company type
        filtered_graph = graph.filter_by_entity_type(EntityType.COMPANY)
        assert len(filtered_graph.nodes) == 1
        assert filtered_graph.nodes[0].entity.type == EntityType.COMPANY
    
    def test_to_networkx(self):
        """Test conversion to NetworkX graph"""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add node and edge
        entity = FinancialEntity(
            id="test_entity",
            type=EntityType.COMPANY,
            name="Test Company",
            symbol="TEST"
        )
        graph.add_node(entity)
        
        nx_graph = graph.to_networkx()
        assert len(nx_graph.nodes) == 1
        assert "company_test_entity" in nx_graph.nodes


if __name__ == "__main__":
    pytest.main([__file__])
