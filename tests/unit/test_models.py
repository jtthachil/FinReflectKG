"""
Unit tests for FinReflectKG data models
"""

import pytest
from datetime import datetime
from decimal import Decimal
import json

from src.models.entities import (
    FinancialEntity, EntityType, Company, Stock, Bond, Currency,
    Commodity, Index, ETF, Person, Institution
)
from src.models.relationships import (
    GenericRelationship, RelationshipType, OwnershipRelationship,
    TradingRelationship, OrganizationalRelationship
)
from src.models.graph import (
    FinancialKnowledgeGraph, GraphNode, GraphEdge
)


class TestEntityType:
    """Test EntityType enum."""
    
    def test_entity_type_values(self):
        """Test that all entity types have valid values."""
        assert EntityType.COMPANY == "company"
        assert EntityType.STOCK == "stock"
        assert EntityType.BOND == "bond"
        assert EntityType.CURRENCY == "currency"
        assert EntityType.COMMODITY == "commodity"
        assert EntityType.INDEX == "index"
        assert EntityType.ETF == "etf"
        assert EntityType.PERSON == "person"
        assert EntityType.INSTITUTION == "institution"
    
    def test_entity_type_uniqueness(self):
        """Test that all entity types are unique."""
        values = [e.value for e in EntityType]
        assert len(values) == len(set(values))
    
    def test_entity_type_from_string(self):
        """Test creating EntityType from string."""
        assert EntityType("company") == EntityType.COMPANY
        assert EntityType("stock") == EntityType.STOCK
        assert EntityType("bond") == EntityType.BOND


class TestCompany:
    """Test Company entity model."""
    
    def test_company_creation(self, sample_company_data):
        """Test company creation with valid data."""
        company = Company(**sample_company_data)
        
        assert company.id == "AAPL"
        assert company.name == "Apple Inc."
        assert company.ticker == "AAPL"
        assert company.sector == "Technology"
        assert company.industry == "Consumer Electronics"
        assert company.country == "USA"
        assert company.market_cap == 2000000000000
        assert company.employees == 154000
        assert company.website == "https://www.apple.com"
        assert company.description is not None
    
    def test_company_creation_minimal(self):
        """Test company creation with minimal required data."""
        company = Company(
            id="TEST",
            name="Test Company",
            ticker="TEST"
        )
        
        assert company.id == "TEST"
        assert company.name == "Test Company"
        assert company.ticker == "TEST"
        assert company.sector is None
        assert company.industry is None
        assert company.country is None
        assert company.market_cap is None
        assert company.employees is None
    
    def test_company_timestamps(self):
        """Test that company has proper timestamps."""
        company = Company(
            id="TEST",
            name="Test Company",
            ticker="TEST"
        )
        
        assert isinstance(company.created_at, datetime)
        assert isinstance(company.updated_at, datetime)
        assert company.created_at <= company.updated_at
    
    def test_company_validation(self):
        """Test company data validation."""
        # Test with invalid market cap (negative)
        with pytest.raises(ValueError):
            Company(
                id="TEST",
                name="Test Company",
                ticker="TEST",
                market_cap=-1000
            )
        
        # Test with invalid employees (negative)
        with pytest.raises(ValueError):
            Company(
                id="TEST",
                name="Test Company",
                ticker="TEST",
                employees=-100
            )
    
    def test_company_serialization(self, sample_company_data):
        """Test company serialization to dict and JSON."""
        company = Company(**sample_company_data)
        
        # Test to dict
        company_dict = company.dict()
        assert company_dict["id"] == "AAPL"
        assert company_dict["name"] == "Apple Inc."
        assert company_dict["ticker"] == "AAPL"
        
        # Test to JSON
        company_json = company.json()
        assert "AAPL" in company_json
        assert "Apple Inc." in company_json
    
    def test_company_equality(self):
        """Test company equality comparison."""
        company1 = Company(id="TEST", name="Test Company", ticker="TEST")
        company2 = Company(id="TEST", name="Test Company", ticker="TEST")
        company3 = Company(id="DIFF", name="Different Company", ticker="DIFF")
        
        assert company1 == company2
        assert company1 != company3
        assert hash(company1) == hash(company2)
        assert hash(company1) != hash(company3)


class TestStock:
    """Test Stock entity model."""
    
    def test_stock_creation(self, sample_stock_data):
        """Test stock creation with valid data."""
        stock = Stock(**sample_stock_data)
        
        assert stock.id == "AAPL_stock"
        assert stock.symbol == "AAPL"
        assert stock.company_id == "AAPL"
        assert stock.exchange == "NASDAQ"
        assert stock.currency == "USD"
        assert stock.shares_outstanding == 16000000000
        assert stock.beta == 1.2
        assert stock.pe_ratio == 25.5
        assert stock.pb_ratio == 15.2
        assert stock.dividend_yield == 0.6
    
    def test_stock_creation_minimal(self):
        """Test stock creation with minimal required data."""
        stock = Stock(
            id="TEST_stock",
            symbol="TEST",
            company_id="TEST"
        )
        
        assert stock.id == "TEST_stock"
        assert stock.symbol == "TEST"
        assert stock.company_id == "TEST"
        assert stock.exchange is None
        assert stock.currency is None
        assert stock.shares_outstanding is None
    
    def test_stock_validation(self):
        """Test stock data validation."""
        # Test with invalid beta (negative)
        with pytest.raises(ValueError):
            Stock(
                id="TEST_stock",
                symbol="TEST",
                company_id="TEST",
                beta=-1.0
            )
        
        # Test with invalid PE ratio (negative)
        with pytest.raises(ValueError):
            Stock(
                id="TEST_stock",
                symbol="TEST",
                company_id="TEST",
                pe_ratio=-5.0
            )
    
    def test_stock_serialization(self, sample_stock_data):
        """Test stock serialization."""
        stock = Stock(**sample_stock_data)
        
        stock_dict = stock.dict()
        assert stock_dict["symbol"] == "AAPL"
        assert stock_dict["company_id"] == "AAPL"
        assert stock_dict["exchange"] == "NASDAQ"


class TestFinancialEntity:
    """Test FinancialEntity model."""
    
    def test_financial_entity_creation(self):
        """Test financial entity creation."""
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
        assert entity.properties["test_prop"] == "test_value"
    
    def test_financial_entity_timestamps(self):
        """Test financial entity timestamps."""
        entity = FinancialEntity(
            id="test_entity",
            type=EntityType.COMPANY,
            name="Test Company"
        )
        
        assert isinstance(entity.created_at, datetime)
        assert isinstance(entity.updated_at, datetime)
    
    def test_financial_entity_equality(self):
        """Test financial entity equality."""
        entity1 = FinancialEntity(
            id="test_entity",
            type=EntityType.COMPANY,
            name="Test Company"
        )
        entity2 = FinancialEntity(
            id="test_entity",
            type=EntityType.COMPANY,
            name="Test Company"
        )
        
        assert entity1 == entity2
        assert hash(entity1) == hash(entity2)


class TestRelationshipType:
    """Test RelationshipType enum."""
    
    def test_relationship_type_values(self):
        """Test that all relationship types have valid values."""
        assert RelationshipType.OWNS == "owns"
        assert RelationshipType.ISSUES == "issues"
        assert RelationshipType.HOLDS == "holds"
        assert RelationshipType.TRADES == "trades"
        assert RelationshipType.CORRELATES_WITH == "correlates_with"
        assert RelationshipType.EMPLOYS == "employs"
        assert RelationshipType.REPORTS_TO == "reports_to"
    
    def test_relationship_type_uniqueness(self):
        """Test that all relationship types are unique."""
        values = [r.value for r in RelationshipType]
        assert len(values) == len(set(values))


class TestGenericRelationship:
    """Test GenericRelationship model."""
    
    def test_relationship_creation(self):
        """Test relationship creation."""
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
    
    def test_relationship_timestamps(self):
        """Test relationship timestamps."""
        rel = GenericRelationship(
            id="test_rel",
            source_id="source_entity",
            target_id="target_entity",
            relationship_type=RelationshipType.OWNS
        )
        
        assert isinstance(rel.created_at, datetime)
        assert isinstance(rel.updated_at, datetime)
    
    def test_relationship_validation(self):
        """Test relationship validation."""
        # Test with invalid weight (negative)
        with pytest.raises(ValueError):
            GenericRelationship(
                id="test_rel",
                source_id="source_entity",
                target_id="target_entity",
                relationship_type=RelationshipType.OWNS,
                weight=-1.0
            )
        
        # Test with invalid confidence (out of range)
        with pytest.raises(ValueError):
            GenericRelationship(
                id="test_rel",
                source_id="source_entity",
                target_id="target_entity",
                relationship_type=RelationshipType.OWNS,
                confidence=1.5
            )
    
    def test_relationship_serialization(self):
        """Test relationship serialization."""
        rel = GenericRelationship(
            id="test_rel",
            source_id="source_entity",
            target_id="target_entity",
            relationship_type=RelationshipType.OWNS,
            properties={"test_prop": "test_value"}
        )
        
        rel_dict = rel.dict()
        assert rel_dict["id"] == "test_rel"
        assert rel_dict["source_id"] == "source_entity"
        assert rel_dict["target_id"] == "target_entity"
        assert rel_dict["relationship_type"] == "owns"


class TestGraphNode:
    """Test GraphNode model."""
    
    def test_graph_node_creation(self, sample_financial_entity):
        """Test graph node creation."""
        node = GraphNode(
            id="test_node",
            entity=sample_financial_entity,
            properties={"node_prop": "node_value"}
        )
        
        assert node.id == "test_node"
        assert node.entity == sample_financial_entity
        assert node.properties["node_prop"] == "node_value"
    
    def test_graph_node_timestamps(self, sample_financial_entity):
        """Test graph node timestamps."""
        node = GraphNode(
            id="test_node",
            entity=sample_financial_entity
        )
        
        assert isinstance(node.created_at, datetime)
        assert isinstance(node.updated_at, datetime)


class TestGraphEdge:
    """Test GraphEdge model."""
    
    def test_graph_edge_creation(self, sample_relationship):
        """Test graph edge creation."""
        edge = GraphEdge(
            id="test_edge",
            source_id="source_node",
            target_id="target_node",
            relationship=sample_relationship,
            properties={"edge_prop": "edge_value"}
        )
        
        assert edge.id == "test_edge"
        assert edge.source_id == "source_node"
        assert edge.target_id == "target_node"
        assert edge.relationship == sample_relationship
        assert edge.properties["edge_prop"] == "edge_value"
    
    def test_graph_edge_timestamps(self, sample_relationship):
        """Test graph edge timestamps."""
        edge = GraphEdge(
            id="test_edge",
            source_id="source_node",
            target_id="target_node",
            relationship=sample_relationship
        )
        
        assert isinstance(edge.created_at, datetime)
        assert isinstance(edge.updated_at, datetime)


class TestFinancialKnowledgeGraph:
    """Test FinancialKnowledgeGraph model."""
    
    def test_graph_creation(self):
        """Test graph creation."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph",
            description="A test financial knowledge graph"
        )
        
        assert graph.id == "test_graph"
        assert graph.name == "Test Graph"
        assert graph.description == "A test financial knowledge graph"
        assert len(graph.nodes) == 0
        assert len(graph.edges) == 0
        assert isinstance(graph.metadata, dict)
    
    def test_graph_timestamps(self):
        """Test graph timestamps."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        assert isinstance(graph.created_at, datetime)
        assert isinstance(graph.updated_at, datetime)
    
    def test_add_node(self, sample_financial_entity):
        """Test adding nodes to graph."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        node_id = graph.add_node(sample_financial_entity)
        assert len(graph.nodes) == 1
        assert graph.nodes[0].entity == sample_financial_entity
        assert node_id == f"{sample_financial_entity.type.value}_{sample_financial_entity.id}"
    
    def test_add_duplicate_node(self, sample_financial_entity):
        """Test adding duplicate nodes to graph."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add same entity twice
        node_id1 = graph.add_node(sample_financial_entity)
        node_id2 = graph.add_node(sample_financial_entity)
        
        assert node_id1 == node_id2
        assert len(graph.nodes) == 1  # Should not add duplicate
    
    def test_add_edge(self, sample_financial_entity, sample_relationship):
        """Test adding edges to graph."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add nodes first
        source_id = graph.add_node(sample_financial_entity)
        target_entity = FinancialEntity(
            id="target_entity",
            type=EntityType.STOCK,
            name="Target Entity"
        )
        target_id = graph.add_node(target_entity)
        
        # Add edge
        edge_id = graph.add_edge(source_id, target_id, sample_relationship)
        assert len(graph.edges) == 1
        assert graph.edges[0].relationship == sample_relationship
        assert edge_id == f"{source_id}_{sample_relationship.relationship_type.value}_{target_id}"
    
    def test_add_duplicate_edge(self, sample_financial_entity, sample_relationship):
        """Test adding duplicate edges to graph."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add nodes
        source_id = graph.add_node(sample_financial_entity)
        target_entity = FinancialEntity(
            id="target_entity",
            type=EntityType.STOCK,
            name="Target Entity"
        )
        target_id = graph.add_node(target_entity)
        
        # Add same edge twice
        edge_id1 = graph.add_edge(source_id, target_id, sample_relationship)
        edge_id2 = graph.add_edge(source_id, target_id, sample_relationship)
        
        assert edge_id1 == edge_id2
        assert len(graph.edges) == 1  # Should not add duplicate
    
    def test_get_node(self, sample_financial_entity):
        """Test getting node by ID."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        node_id = graph.add_node(sample_financial_entity)
        retrieved_node = graph.get_node(node_id)
        
        assert retrieved_node is not None
        assert retrieved_node.entity == sample_financial_entity
    
    def test_get_nonexistent_node(self):
        """Test getting non-existent node."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        node = graph.get_node("nonexistent")
        assert node is None
    
    def test_get_edges(self, sample_financial_entity, sample_relationship):
        """Test getting edges for a node."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add nodes and edge
        source_id = graph.add_node(sample_financial_entity)
        target_entity = FinancialEntity(
            id="target_entity",
            type=EntityType.STOCK,
            name="Target Entity"
        )
        target_id = graph.add_node(target_entity)
        
        graph.add_edge(source_id, target_id, sample_relationship)
        
        # Get edges for source node
        source_edges = graph.get_edges(source_id)
        assert len(source_edges) == 1
        assert source_edges[0].source_id == source_id
        
        # Get edges for target node
        target_edges = graph.get_edges(target_id)
        assert len(target_edges) == 1
        assert target_edges[0].target_id == target_id
    
    def test_get_neighbors(self, sample_financial_entity, sample_relationship):
        """Test getting neighboring nodes."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add nodes and edge
        source_id = graph.add_node(sample_financial_entity)
        target_entity = FinancialEntity(
            id="target_entity",
            type=EntityType.STOCK,
            name="Target Entity"
        )
        target_id = graph.add_node(target_entity)
        
        graph.add_edge(source_id, target_id, sample_relationship)
        
        # Get neighbors of source
        source_neighbors = graph.get_neighbors(source_id)
        assert len(source_neighbors) == 1
        assert source_neighbors[0].entity == target_entity
        
        # Get neighbors of target
        target_neighbors = graph.get_neighbors(target_id)
        assert len(target_neighbors) == 1
        assert target_neighbors[0].entity == sample_financial_entity
    
    def test_get_statistics(self, sample_financial_entity, sample_relationship):
        """Test getting graph statistics."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add nodes and edge
        source_id = graph.add_node(sample_financial_entity)
        target_entity = FinancialEntity(
            id="target_entity",
            type=EntityType.STOCK,
            name="Target Entity"
        )
        target_id = graph.add_node(target_entity)
        
        graph.add_edge(source_id, target_id, sample_relationship)
        
        stats = graph.get_statistics()
        
        assert stats["total_nodes"] == 2
        assert stats["total_edges"] == 1
        assert "company" in stats["node_types"]
        assert "stock" in stats["node_types"]
        assert stats["node_types"]["company"] == 1
        assert stats["node_types"]["stock"] == 1
        assert "owns" in stats["edge_types"]
        assert stats["edge_types"]["owns"] == 1
        assert stats["density"] == 0.5  # 1 edge / (2 * 1) = 0.5
    
    def test_filter_by_entity_type(self, sample_financial_entity, sample_relationship):
        """Test filtering graph by entity type."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add different types of entities
        company_id = graph.add_node(sample_financial_entity)
        stock_entity = FinancialEntity(
            id="stock_entity",
            type=EntityType.STOCK,
            name="Stock Entity"
        )
        stock_id = graph.add_node(stock_entity)
        
        # Add edge between them
        graph.add_edge(company_id, stock_id, sample_relationship)
        
        # Filter by company type
        filtered_graph = graph.filter_by_entity_type(EntityType.COMPANY)
        assert len(filtered_graph.nodes) == 1
        assert filtered_graph.nodes[0].entity.type == EntityType.COMPANY
        assert len(filtered_graph.edges) == 0  # No edges between same type
    
    def test_to_networkx(self, sample_financial_entity, sample_relationship):
        """Test conversion to NetworkX graph."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add node and edge
        node_id = graph.add_node(sample_financial_entity)
        target_entity = FinancialEntity(
            id="target_entity",
            type=EntityType.STOCK,
            name="Target Entity"
        )
        target_id = graph.add_node(target_entity)
        
        graph.add_edge(node_id, target_id, sample_relationship)
        
        nx_graph = graph.to_networkx()
        assert nx_graph.number_of_nodes() == 2
        assert nx_graph.number_of_edges() == 1
    
    def test_from_networkx(self, sample_financial_entity, sample_relationship):
        """Test loading from NetworkX graph."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add node and edge
        node_id = graph.add_node(sample_financial_entity)
        target_entity = FinancialEntity(
            id="target_entity",
            type=EntityType.STOCK,
            name="Target Entity"
        )
        target_id = graph.add_node(target_entity)
        
        graph.add_edge(node_id, target_id, sample_relationship)
        
        # Convert to NetworkX and back
        nx_graph = graph.to_networkx()
        new_graph = FinancialKnowledgeGraph(
            id="new_graph",
            name="New Graph"
        )
        new_graph.from_networkx(nx_graph)
        
        assert len(new_graph.nodes) == 2
        assert len(new_graph.edges) == 1
    
    def test_serialization(self, sample_financial_entity, sample_relationship):
        """Test graph serialization."""
        graph = FinancialKnowledgeGraph(
            id="test_graph",
            name="Test Graph"
        )
        
        # Add node and edge
        node_id = graph.add_node(sample_financial_entity)
        target_entity = FinancialEntity(
            id="target_entity",
            type=EntityType.STOCK,
            name="Target Entity"
        )
        target_id = graph.add_node(target_entity)
        
        graph.add_edge(node_id, target_id, sample_relationship)
        
        # Test to JSON
        graph_json = graph.to_json()
        assert "test_graph" in graph_json
        assert "Test Graph" in graph_json
        
        # Test from JSON
        loaded_graph = FinancialKnowledgeGraph.from_json(graph_json)
        assert loaded_graph.id == "test_graph"
        assert loaded_graph.name == "Test Graph"
        assert len(loaded_graph.nodes) == 2
        assert len(loaded_graph.edges) == 1


class TestModelValidation:
    """Test model validation rules."""
    
    def test_company_validation_rules(self):
        """Test company validation rules."""
        # Valid company
        company = Company(
            id="VALID",
            name="Valid Company",
            ticker="VALID"
        )
        assert company.id == "VALID"
        
        # Test required fields
        with pytest.raises(ValueError):
            Company(
                id="",  # Empty ID
                name="Valid Company",
                ticker="VALID"
            )
        
        with pytest.raises(ValueError):
            Company(
                id="VALID",
                name="",  # Empty name
                ticker="VALID"
            )
    
    def test_stock_validation_rules(self):
        """Test stock validation rules."""
        # Valid stock
        stock = Stock(
            id="VALID_stock",
            symbol="VALID",
            company_id="VALID"
        )
        assert stock.symbol == "VALID"
        
        # Test required fields
        with pytest.raises(ValueError):
            Stock(
                id="VALID_stock",
                symbol="",  # Empty symbol
                company_id="VALID"
            )
    
    def test_relationship_validation_rules(self):
        """Test relationship validation rules."""
        # Valid relationship
        rel = GenericRelationship(
            id="valid_rel",
            source_id="source",
            target_id="target",
            relationship_type=RelationshipType.OWNS
        )
        assert rel.id == "valid_rel"
        
        # Test required fields
        with pytest.raises(ValueError):
            GenericRelationship(
                id="",  # Empty ID
                source_id="source",
                target_id="target",
                relationship_type=RelationshipType.OWNS
            )


class TestModelPerformance:
    """Test model performance characteristics."""
    
    @pytest.mark.performance
    def test_large_graph_performance(self, test_data_generator):
        """Test performance with large graphs."""
        # Generate large dataset
        companies = test_data_generator.generate_companies(1000)
        stocks = test_data_generator.generate_stocks(companies)
        relationships = test_data_generator.generate_relationships(companies, stocks)
        
        graph = FinancialKnowledgeGraph(
            id="large_graph",
            name="Large Test Graph"
        )
        
        # Measure node addition performance
        import time
        start_time = time.time()
        
        for company in companies:
            graph.add_node(FinancialEntity(
                id=company.id,
                type=EntityType.COMPANY,
                name=company.name,
                symbol=company.ticker,
                properties=company.dict()
            ))
        
        node_time = time.time() - start_time
        assert node_time < 1.0  # Should complete within 1 second
        
        # Measure edge addition performance
        start_time = time.time()
        
        for rel in relationships:
            graph.add_edge(rel.source_id, rel.target_id, rel)
        
        edge_time = time.time() - start_time
        assert edge_time < 1.0  # Should complete within 1 second
        
        # Measure statistics calculation performance
        start_time = time.time()
        stats = graph.get_statistics()
        stats_time = time.time() - start_time
        assert stats_time < 0.1  # Should complete within 0.1 seconds
        
        assert stats["total_nodes"] == 1000
        assert stats["total_edges"] == 1000
    
    @pytest.mark.performance
    def test_memory_usage(self, test_data_generator):
        """Test memory usage with large datasets."""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        # Generate large dataset
        companies = test_data_generator.generate_companies(5000)
        stocks = test_data_generator.generate_stocks(companies)
        relationships = test_data_generator.generate_relationships(companies, stocks)
        
        graph = FinancialKnowledgeGraph(
            id="memory_test_graph",
            name="Memory Test Graph"
        )
        
        # Add all data
        for company in companies:
            graph.add_node(FinancialEntity(
                id=company.id,
                type=EntityType.COMPANY,
                name=company.name,
                symbol=company.ticker,
                properties=company.dict()
            ))
        
        for rel in relationships:
            graph.add_edge(rel.source_id, rel.target_id, rel)
        
        final_memory = process.memory_info().rss
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable (less than 100MB for 5000 entities)
        assert memory_increase < 100 * 1024 * 1024  # 100MB


class TestModelEdgeCases:
    """Test model edge cases and error handling."""
    
    def test_empty_graph_operations(self):
        """Test operations on empty graph."""
        graph = FinancialKnowledgeGraph(
            id="empty_graph",
            name="Empty Graph"
        )
        
        # Statistics on empty graph
        stats = graph.get_statistics()
        assert stats["total_nodes"] == 0
        assert stats["total_edges"] == 0
        assert stats["density"] == 0
        
        # Get non-existent node
        node = graph.get_node("nonexistent")
        assert node is None
        
        # Get edges for non-existent node
        edges = graph.get_edges("nonexistent")
        assert len(edges) == 0
        
        # Get neighbors for non-existent node
        neighbors = graph.get_neighbors("nonexistent")
        assert len(neighbors) == 0
    
    def test_single_node_graph(self):
        """Test operations on graph with single node."""
        graph = FinancialKnowledgeGraph(
            id="single_node_graph",
            name="Single Node Graph"
        )
        
        entity = FinancialEntity(
            id="single",
            type=EntityType.COMPANY,
            name="Single Company"
        )
        
        node_id = graph.add_node(entity)
        
        # Statistics
        stats = graph.get_statistics()
        assert stats["total_nodes"] == 1
        assert stats["total_edges"] == 0
        assert stats["density"] == 0  # No edges possible with single node
        
        # Get edges for single node
        edges = graph.get_edges(node_id)
        assert len(edges) == 0
        
        # Get neighbors for single node
        neighbors = graph.get_neighbors(node_id)
        assert len(neighbors) == 0
    
    def test_circular_relationships(self):
        """Test handling of circular relationships."""
        graph = FinancialKnowledgeGraph(
            id="circular_graph",
            name="Circular Graph"
        )
        
        entity1 = FinancialEntity(
            id="entity1",
            type=EntityType.COMPANY,
            name="Entity 1"
        )
        
        entity2 = FinancialEntity(
            id="entity2",
            type=EntityType.COMPANY,
            name="Entity 2"
        )
        
        node1_id = graph.add_node(entity1)
        node2_id = graph.add_node(entity2)
        
        # Create circular relationship
        rel1 = GenericRelationship(
            id="rel1",
            source_id=node1_id,
            target_id=node2_id,
            relationship_type=RelationshipType.OWNS
        )
        
        rel2 = GenericRelationship(
            id="rel2",
            source_id=node2_id,
            target_id=node1_id,
            relationship_type=RelationshipType.OWNS
        )
        
        graph.add_edge(node1_id, node2_id, rel1)
        graph.add_edge(node2_id, node1_id, rel2)
        
        # Should handle circular relationships gracefully
        assert len(graph.edges) == 2
        
        # Get neighbors
        neighbors1 = graph.get_neighbors(node1_id)
        neighbors2 = graph.get_neighbors(node2_id)
        
        assert len(neighbors1) == 1
        assert len(neighbors2) == 1
        assert neighbors1[0].entity == entity2
        assert neighbors2[0].entity == entity1
