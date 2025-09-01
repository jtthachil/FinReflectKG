"""
Integration tests for FinReflectKG system
Testing the complete system workflow and component interactions
"""

import pytest
import asyncio
import tempfile
import json
from pathlib import Path
from typing import Dict, Any
import time

from src.models.graph import FinancialKnowledgeGraph
from src.models.entities import FinancialEntity, EntityType, Company, Stock
from src.models.relationships import GenericRelationship, RelationshipType
from src.data_ingestion.yfinance_ingestion import YFinanceIngestion
from src.data_ingestion.alpha_vantage_ingestion import AlphaVantageIngestion
from src.data_ingestion.csv_ingestion import CSVIngestion
from src.graph_builder.graph_manager import GraphManager
from src.analytics.graph_analyzer import GraphAnalyzer
from src.visualization.graph_visualizer import GraphVisualizer
from src.core.metrics import (
    get_metrics_collector, get_system_collector, get_performance_profiler,
    get_memory_tracker, start_background_metrics_collection_sync
)
from src.ai.azure_openai_client import create_azure_openai_client, create_financial_analyzer


class TestSystemIntegration:
    """Test complete system integration workflows."""
    
    @pytest.fixture(autouse=True)
    async def setup_system(self, temp_dir):
        """Set up the complete system for testing."""
        self.temp_dir = temp_dir
        self.storage_dir = temp_dir / "graphs"
        self.storage_dir.mkdir()
        
        # Initialize components
        self.graph_manager = GraphManager(storage_dir=self.storage_dir)
        self.graph_analyzer = GraphAnalyzer()
        self.graph_visualizer = GraphVisualizer()
        
        # Start metrics collection
        self.metrics_thread = start_background_metrics_collection_sync(interval_seconds=5)
        
        # Take initial memory snapshot
        memory_tracker = get_memory_tracker()
        memory_tracker.take_snapshot("integration_test_start")
        
        yield
        
        # Cleanup
        if hasattr(self, 'metrics_thread'):
            self.metrics_thread.join(timeout=1)
    
    @pytest.mark.integration
    async def test_complete_data_pipeline(self, test_data_files):
        """Test complete data ingestion to visualization pipeline."""
        # 1. Create sample graph
        graph = FinancialKnowledgeGraph(
            id="integration_test_graph",
            name="Integration Test Graph",
            description="Testing complete pipeline"
        )
        
        # 2. Add sample entities
        company = Company(
            id="AAPL",
            name="Apple Inc.",
            ticker="AAPL",
            sector="Technology",
            industry="Consumer Electronics"
        )
        
        stock = Stock(
            id="AAPL_stock",
            symbol="AAPL",
            company_id="AAPL",
            exchange="NASDAQ"
        )
        
        # Add to graph
        company_node_id = graph.add_node(FinancialEntity(
            id=company.id,
            type=EntityType.COMPANY,
            name=company.name,
            symbol=company.ticker,
            properties=company.dict()
        ))
        
        stock_node_id = graph.add_node(FinancialEntity(
            id=stock.id,
            type=EntityType.STOCK,
            name=f"{company.name} Stock",
            symbol=stock.symbol,
            properties=stock.dict()
        ))
        
        # 3. Add relationship
        relationship = GenericRelationship(
            id="rel_1",
            source_id=company_node_id,
            target_id=stock_node_id,
            relationship_type=RelationshipType.ISSUES
        )
        
        graph.add_edge(company_node_id, stock_node_id, relationship)
        
        # 4. Save graph
        success = await self.graph_manager.save_graph(graph)
        assert success, "Graph should be saved successfully"
        
        # 5. Load graph
        loaded_graph = await self.graph_manager.load_graph("integration_test_graph")
        assert loaded_graph is not None, "Graph should be loaded successfully"
        assert len(loaded_graph.nodes) == 2, "Should have 2 nodes"
        assert len(loaded_graph.edges) == 1, "Should have 1 edge"
        
        # 6. Analyze graph
        nx_graph = loaded_graph.to_networkx()
        centrality = self.graph_analyzer.calculate_centrality(nx_graph, "degree")
        assert len(centrality) == 2, "Should have centrality for 2 nodes"
        
        # 7. Generate visualization
        viz_data = self.graph_visualizer.create_network_visualization(loaded_graph)
        assert "nodes" in viz_data, "Visualization should have nodes"
        assert "edges" in viz_data, "Visualization should have edges"
        
        # 8. Export graph
        export_path = self.temp_dir / "exported_graph.json"
        with open(export_path, 'w') as f:
            json.dump(loaded_graph.to_json(), f)
        
        assert export_path.exists(), "Graph should be exported"
        
        # 9. Verify metrics collection
        metrics_collector = get_metrics_collector()
        metrics = metrics_collector.get_metrics()
        assert len(metrics) > 0, "Should have collected metrics"
    
    @pytest.mark.integration
    async def test_csv_ingestion_pipeline(self, test_data_files):
        """Test CSV ingestion pipeline."""
        csv_file = test_data_files["csv"]
        
        # Initialize CSV ingestion
        csv_ingestion = CSVIngestion()
        
        # Test connection (should always succeed for CSV)
        connected = await csv_ingestion.connect()
        assert connected, "CSV ingestion should connect successfully"
        
        # Get schema
        schema = await csv_ingestion.get_schema()
        assert "columns" in schema, "Should have column information"
        
        # Ingest data
        entities = await csv_ingestion.get_entities()
        assert len(entities) > 0, "Should ingest entities from CSV"
        
        # Create graph from ingested data
        graph = FinancialKnowledgeGraph(
            id="csv_test_graph",
            name="CSV Test Graph"
        )
        
        for entity in entities:
            graph.add_node(entity)
        
        # Save and verify
        success = await self.graph_manager.save_graph(graph)
        assert success, "CSV graph should be saved"
        
        # Cleanup
        await csv_ingestion.disconnect()
    
    @pytest.mark.integration
    async def test_graph_analytics_pipeline(self):
        """Test complete graph analytics pipeline."""
        # Create complex test graph
        graph = FinancialKnowledgeGraph(
            id="analytics_test_graph",
            name="Analytics Test Graph"
        )
        
        # Add multiple entities
        entities = []
        for i in range(10):
            company = Company(
                id=f"COMP{i}",
                name=f"Company {i}",
                ticker=f"TST{i}",
                sector=f"Sector {i % 3}",
                industry=f"Industry {i % 5}"
            )
            
            entity = FinancialEntity(
                id=company.id,
                type=EntityType.COMPANY,
                name=company.name,
                symbol=company.ticker,
                properties=company.dict()
            )
            
            node_id = graph.add_node(entity)
            entities.append((node_id, entity))
        
        # Add relationships (create a network)
        for i in range(len(entities) - 1):
            source_id = entities[i][0]
            target_id = entities[i + 1][0]
            
            relationship = GenericRelationship(
                id=f"rel_{i}",
                source_id=source_id,
                target_id=target_id,
                relationship_type=RelationshipType.OWNS
            )
            
            graph.add_edge(source_id, target_id, relationship)
        
        # Add some cross-connections
        for i in range(0, len(entities), 2):
            if i + 2 < len(entities):
                source_id = entities[i][0]
                target_id = entities[i + 2][0]
                
                relationship = GenericRelationship(
                    id=f"cross_rel_{i}",
                    source_id=source_id,
                    target_id=target_id,
                    relationship_type=RelationshipType.TRADES
                )
                
                graph.add_edge(source_id, target_id, relationship)
        
        # Convert to NetworkX for analysis
        nx_graph = graph.to_networkx()
        
        # Test various analytics
        analyzer = self.graph_analyzer
        
        # Centrality analysis
        degree_centrality = analyzer.calculate_centrality(nx_graph, "degree")
        betweenness_centrality = analyzer.calculate_centrality(nx_graph, "betweenness")
        closeness_centrality = analyzer.calculate_centrality(nx_graph, "closeness")
        
        assert len(degree_centrality) == 10, "Should have centrality for all nodes"
        assert len(betweenness_centrality) == 10, "Should have betweenness for all nodes"
        assert len(closeness_centrality) == 10, "Should have closeness for all nodes"
        
        # Community detection
        communities = analyzer.detect_communities(nx_graph)
        assert len(communities) > 0, "Should detect communities"
        
        # Network metrics
        metrics = analyzer.calculate_network_metrics(nx_graph)
        assert "density" in metrics, "Should calculate density"
        assert "clustering_coefficient" in metrics, "Should calculate clustering"
        assert "average_path_length" in metrics, "Should calculate path length"
        
        # Shortest paths
        if len(entities) >= 2:
            source = entities[0][0]
            target = entities[-1][0]
            path = analyzer.find_shortest_path(nx_graph, source, target)
            assert path is not None, "Should find path between nodes"
        
        # Risk analysis
        risk_metrics = analyzer.analyze_risk(nx_graph)
        assert "centrality_risk" in risk_metrics, "Should analyze centrality risk"
        assert "connectivity_risk" in risk_metrics, "Should analyze connectivity risk"
        
        # Save graph with analytics
        graph.metadata["analytics"] = {
            "centrality": degree_centrality,
            "communities": len(communities),
            "density": metrics["density"],
            "risk_score": risk_metrics.get("overall_risk", 0)
        }
        
        success = await self.graph_manager.save_graph(graph)
        assert success, "Analytics graph should be saved"
    
    @pytest.mark.integration
    async def test_visualization_pipeline(self):
        """Test complete visualization pipeline."""
        # Create test graph
        graph = FinancialKnowledgeGraph(
            id="viz_test_graph",
            name="Visualization Test Graph"
        )
        
        # Add entities
        for i in range(5):
            entity = FinancialEntity(
                id=f"entity_{i}",
                type=EntityType.COMPANY,
                name=f"Entity {i}",
                symbol=f"ENT{i}",
                properties={"value": i * 1000}
            )
            graph.add_node(entity)
        
        # Add relationships
        for i in range(4):
            source_id = f"company_entity_{i}"
            target_id = f"company_entity_{i + 1}"
            
            relationship = GenericRelationship(
                id=f"rel_{i}",
                source_id=source_id,
                target_id=target_id,
                relationship_type=RelationshipType.OWNS
            )
            
            graph.add_edge(source_id, target_id, relationship)
        
        # Test all visualization types
        visualizer = self.graph_visualizer
        
        # Network visualization
        network_viz = visualizer.create_network_visualization(graph)
        assert "nodes" in network_viz, "Network viz should have nodes"
        assert "edges" in network_viz, "Network viz should have edges"
        
        # Centrality visualization
        nx_graph = graph.to_networkx()
        centrality_viz = visualizer.create_centrality_visualization(nx_graph)
        assert "data" in centrality_viz, "Centrality viz should have data"
        
        # Entity type distribution
        type_dist_viz = visualizer.create_entity_type_distribution(graph)
        assert "data" in type_dist_viz, "Type distribution viz should have data"
        
        # Relationship type distribution
        rel_dist_viz = visualizer.create_relationship_type_distribution(graph)
        assert "data" in rel_dist_viz, "Relationship distribution viz should have data"
        
        # Degree distribution
        degree_dist_viz = visualizer.create_degree_distribution(nx_graph)
        assert "data" in degree_dist_viz, "Degree distribution viz should have data"
        
        # Dashboard
        dashboard = visualizer.create_dashboard(graph)
        assert "layout" in dashboard, "Dashboard should have layout"
        assert "data" in dashboard, "Dashboard should have data"
        
        # Export visualizations
        export_dir = self.temp_dir / "visualizations"
        export_dir.mkdir()
        
        # Export HTML
        html_path = export_dir / "network.html"
        visualizer.export_network_visualization(graph, str(html_path))
        assert html_path.exists(), "HTML visualization should be exported"
        
        # Export JSON
        json_path = export_dir / "graph_data.json"
        visualizer.export_graph_data(graph, str(json_path))
        assert json_path.exists(), "Graph data should be exported"
    
    @pytest.mark.integration
    async def test_metrics_and_monitoring(self):
        """Test metrics collection and monitoring."""
        metrics_collector = get_metrics_collector()
        system_collector = get_system_collector()
        memory_tracker = get_memory_tracker()
        performance_profiler = get_performance_profiler()
        
        # Record some test metrics
        record_counter("test_counter", 1, {"test": "integration"})
        record_gauge("test_gauge", 42.5, {"test": "integration"})
        record_histogram("test_histogram", 100.0, {"test": "integration"})
        
        # Take memory snapshot
        snapshot = memory_tracker.take_snapshot("integration_test")
        assert "rss_bytes" in snapshot, "Snapshot should have RSS data"
        assert "vms_bytes" in snapshot, "Snapshot should have VMS data"
        
        # Profile a function
        @performance_profiler.profile_function("test_profile")
        def test_function():
            time.sleep(0.1)
            return "test_result"
        
        result = test_function()
        assert result == "test_result", "Profiled function should work"
        
        # Wait for background collection
        await asyncio.sleep(6)  # Wait for metrics collection cycle
        
        # Check collected metrics
        metrics = metrics_collector.get_metrics()
        assert len(metrics) > 0, "Should have collected metrics"
        
        # Check system metrics
        system_info = system_collector.get_system_info()
        assert "process" in system_info, "Should have process info"
        assert "memory" in system_info, "Should have memory info"
        assert "cpu" in system_info, "Should have CPU info"
        
        # Check memory trends
        memory_trend = memory_tracker.get_memory_trend(minutes=10)
        assert "trend" in memory_trend, "Should have memory trend"
        
        # Export metrics
        exporter = get_metrics_exporter()
        
        # Export JSON
        json_metrics = exporter.export_json()
        assert "timestamp" in json_metrics, "JSON export should have timestamp"
        assert "metrics" in json_metrics, "JSON export should have metrics"
        
        # Export Prometheus
        prometheus_metrics = exporter.export_prometheus()
        assert len(prometheus_metrics) > 0, "Prometheus export should have data"
        
        # Export CSV
        csv_path = self.temp_dir / "metrics.csv"
        exporter.export_csv(str(csv_path))
        assert csv_path.exists(), "CSV export should be created"
    
    @pytest.mark.integration
    async def test_error_handling_and_resilience(self):
        """Test system error handling and resilience."""
        # Test with invalid data
        graph = FinancialKnowledgeGraph(
            id="error_test_graph",
            name="Error Test Graph"
        )
        
        # Try to add invalid entity
        try:
            invalid_entity = FinancialEntity(
                id="",  # Invalid empty ID
                type=EntityType.COMPANY,
                name="Invalid Entity"
            )
            graph.add_node(invalid_entity)
            assert False, "Should not allow invalid entity"
        except ValueError:
            pass  # Expected error
        
        # Test with invalid relationship
        try:
            # Add valid entities first
            valid_entity = FinancialEntity(
                id="valid_entity",
                type=EntityType.COMPANY,
                name="Valid Entity"
            )
            node_id = graph.add_node(valid_entity)
            
            # Try invalid relationship
            invalid_rel = GenericRelationship(
                id="",  # Invalid empty ID
                source_id=node_id,
                target_id="nonexistent_target",
                relationship_type=RelationshipType.OWNS
            )
            graph.add_edge(node_id, "nonexistent_target", invalid_rel)
            assert False, "Should not allow invalid relationship"
        except ValueError:
            pass  # Expected error
        
        # Test graph operations with empty graph
        empty_graph = FinancialKnowledgeGraph(
            id="empty_test_graph",
            name="Empty Test Graph"
        )
        
        # Statistics should handle empty graph
        stats = empty_graph.get_statistics()
        assert stats["total_nodes"] == 0, "Empty graph should have 0 nodes"
        assert stats["total_edges"] == 0, "Empty graph should have 0 edges"
        
        # Get non-existent node
        node = empty_graph.get_node("nonexistent")
        assert node is None, "Should return None for non-existent node"
        
        # Get edges for non-existent node
        edges = empty_graph.get_edges("nonexistent")
        assert len(edges) == 0, "Should return empty list for non-existent node"
        
        # Test NetworkX conversion with empty graph
        nx_graph = empty_graph.to_networkx()
        assert nx_graph.number_of_nodes() == 0, "Empty NetworkX graph should have 0 nodes"
        assert nx_graph.number_of_edges() == 0, "Empty NetworkX graph should have 0 edges"
    
    @pytest.mark.integration
    async def test_performance_and_scalability(self, test_data_generator):
        """Test system performance and scalability."""
        # Generate large dataset
        companies = test_data_generator.generate_companies(100)
        stocks = test_data_generator.generate_stocks(companies)
        relationships = test_data_generator.generate_relationships(companies, stocks)
        
        # Create large graph
        large_graph = FinancialKnowledgeGraph(
            id="performance_test_graph",
            name="Performance Test Graph"
        )
        
        # Measure node addition performance
        start_time = time.time()
        
        for company in companies:
            entity = FinancialEntity(
                id=company.id,
                type=EntityType.COMPANY,
                name=company.name,
                symbol=company.ticker,
                properties=company.dict()
            )
            large_graph.add_node(entity)
        
        node_time = time.time() - start_time
        assert node_time < 5.0, "Node addition should complete within 5 seconds"
        
        # Measure edge addition performance
        start_time = time.time()
        
        for rel in relationships:
            large_graph.add_edge(rel.source_id, rel.target_id, rel)
        
        edge_time = time.time() - start_time
        assert edge_time < 5.0, "Edge addition should complete within 5 seconds"
        
        # Measure statistics calculation
        start_time = time.time()
        stats = large_graph.get_statistics()
        stats_time = time.time() - start_time
        assert stats_time < 1.0, "Statistics calculation should complete within 1 second"
        
        # Measure NetworkX conversion
        start_time = time.time()
        nx_graph = large_graph.to_networkx()
        nx_time = time.time() - start_time
        assert nx_time < 2.0, "NetworkX conversion should complete within 2 seconds"
        
        # Measure analytics performance
        analyzer = self.graph_analyzer
        
        start_time = time.time()
        centrality = analyzer.calculate_centrality(nx_graph, "degree")
        centrality_time = time.time() - start_time
        assert centrality_time < 2.0, "Centrality calculation should complete within 2 seconds"
        
        start_time = time.time()
        communities = analyzer.detect_communities(nx_graph)
        communities_time = time.time() - start_time
        assert communities_time < 3.0, "Community detection should complete within 3 seconds"
        
        # Measure memory usage
        memory_tracker = get_memory_tracker()
        memory_snapshot = memory_tracker.take_snapshot("performance_test")
        
        # Memory should be reasonable (less than 500MB for 100 entities)
        memory_mb = memory_snapshot["rss_mb"]
        assert memory_mb < 500, f"Memory usage should be reasonable, got {memory_mb}MB"
        
        # Save large graph
        start_time = time.time()
        success = await self.graph_manager.save_graph(large_graph)
        save_time = time.time() - start_time
        assert success, "Large graph should be saved successfully"
        assert save_time < 10.0, "Large graph save should complete within 10 seconds"
        
        # Load large graph
        start_time = time.time()
        loaded_graph = await self.graph_manager.load_graph("performance_test_graph")
        load_time = time.time() - start_time
        assert loaded_graph is not None, "Large graph should be loaded successfully"
        assert load_time < 5.0, "Large graph load should complete within 5 seconds"
        assert len(loaded_graph.nodes) == 100, "Should have 100 nodes"
        assert len(loaded_graph.edges) == 100, "Should have 100 edges"
    
    @pytest.mark.integration
    async def test_data_persistence_and_recovery(self):
        """Test data persistence and recovery mechanisms."""
        # Create test graph
        graph = FinancialKnowledgeGraph(
            id="persistence_test_graph",
            name="Persistence Test Graph"
        )
        
        # Add data
        entity = FinancialEntity(
            id="persistence_entity",
            type=EntityType.COMPANY,
            name="Persistence Test Company",
            symbol="PERS"
        )
        node_id = graph.add_node(entity)
        
        # Save graph
        success = await self.graph_manager.save_graph(graph)
        assert success, "Graph should be saved"
        
        # Verify file exists
        graph_file = self.storage_dir / "persistence_test_graph.json"
        assert graph_file.exists(), "Graph file should exist"
        
        # Load graph
        loaded_graph = await self.graph_manager.load_graph("persistence_test_graph")
        assert loaded_graph is not None, "Graph should be loaded"
        assert len(loaded_graph.nodes) == 1, "Should have 1 node"
        
        # Test graph update
        new_entity = FinancialEntity(
            id="new_entity",
            type=EntityType.STOCK,
            name="New Stock",
            symbol="NEW"
        )
        new_node_id = loaded_graph.add_node(new_entity)
        
        # Add relationship
        relationship = GenericRelationship(
            id="persistence_rel",
            source_id=node_id,
            target_id=new_node_id,
            relationship_type=RelationshipType.OWNS
        )
        loaded_graph.add_edge(node_id, new_node_id, relationship)
        
        # Save updated graph
        success = await self.graph_manager.save_graph(loaded_graph)
        assert success, "Updated graph should be saved"
        
        # Load updated graph
        updated_graph = await self.graph_manager.load_graph("persistence_test_graph")
        assert updated_graph is not None, "Updated graph should be loaded"
        assert len(updated_graph.nodes) == 2, "Should have 2 nodes"
        assert len(updated_graph.edges) == 1, "Should have 1 edge"
        
        # Test graph deletion
        success = await self.graph_manager.delete_graph("persistence_test_graph")
        assert success, "Graph should be deleted"
        
        # Verify file is removed
        assert not graph_file.exists(), "Graph file should be removed"
        
        # Test loading deleted graph
        deleted_graph = await self.graph_manager.load_graph("persistence_test_graph")
        assert deleted_graph is None, "Deleted graph should not be loadable"
    
    @pytest.mark.integration
    async def test_concurrent_operations(self):
        """Test concurrent operations and thread safety."""
        # Create multiple graphs concurrently
        async def create_graph(graph_id: str, entity_count: int):
            graph = FinancialKnowledgeGraph(
                id=graph_id,
                name=f"Concurrent Graph {graph_id}"
            )
            
            for i in range(entity_count):
                entity = FinancialEntity(
                    id=f"entity_{graph_id}_{i}",
                    type=EntityType.COMPANY,
                    name=f"Entity {i} from {graph_id}",
                    symbol=f"ENT{i}"
                )
                graph.add_node(entity)
            
            success = await self.graph_manager.save_graph(graph)
            return success
        
        # Run concurrent graph creation
        tasks = [
            create_graph(f"concurrent_{i}", 10) 
            for i in range(5)
        ]
        
        results = await asyncio.gather(*tasks)
        assert all(results), "All concurrent graph creations should succeed"
        
        # Verify all graphs were created
        for i in range(5):
            graph = await self.graph_manager.load_graph(f"concurrent_{i}")
            assert graph is not None, f"Graph concurrent_{i} should exist"
            assert len(graph.nodes) == 10, f"Graph concurrent_{i} should have 10 nodes"
        
        # Test concurrent graph loading
        async def load_graph(graph_id: str):
            return await self.graph_manager.load_graph(graph_id)
        
        load_tasks = [
            load_graph(f"concurrent_{i}") 
            for i in range(5)
        ]
        
        loaded_graphs = await asyncio.gather(*load_tasks)
        assert all(g is not None for g in loaded_graphs), "All graphs should be loaded"
        
        # Test concurrent analytics
        async def analyze_graph(graph_id: str):
            graph = await self.graph_manager.load_graph(graph_id)
            if graph:
                nx_graph = graph.to_networkx()
                analyzer = self.graph_analyzer
                centrality = analyzer.calculate_centrality(nx_graph, "degree")
                communities = analyzer.detect_communities(nx_graph)
                return len(centrality), len(communities)
            return 0, 0
        
        analysis_tasks = [
            analyze_graph(f"concurrent_{i}") 
            for i in range(5)
        ]
        
        analysis_results = await asyncio.gather(*analysis_tasks)
        assert all(result[0] == 10 for result in analysis_results), "All graphs should have 10 nodes"
        assert all(result[1] > 0 for result in analysis_results), "All graphs should have communities"
        
        # Cleanup
        for i in range(5):
            await self.graph_manager.delete_graph(f"concurrent_{i}")


class TestAzureOpenAIIntegration:
    """Test Azure OpenAI integration (requires API keys)."""
    
    @pytest.fixture(autouse=True)
    def setup_azure_client(self, mock_environment_variables):
        """Set up Azure OpenAI client for testing."""
        # This would normally use real API keys
        # For testing, we'll use mock configuration
        self.azure_config = {
            "api_key": "test_key",
            "endpoint": "https://test.openai.azure.com/",
            "deployment_name": "gpt-4"
        }
    
    @pytest.mark.integration
    @pytest.mark.external
    async def test_azure_openai_integration(self):
        """Test Azure OpenAI integration (requires real API keys)."""
        # Skip if no real API keys
        if self.azure_config["api_key"] == "test_key":
            pytest.skip("Skipping Azure OpenAI test - no real API keys")
        
        # Create client
        azure_client = create_azure_openai_client(**self.azure_config)
        
        # Test health check
        health = await azure_client.health_check()
        assert "status" in health, "Health check should return status"
        
        # Test basic analysis
        entity_data = {
            "name": "Apple Inc.",
            "type": "Company",
            "sector": "Technology",
            "industry": "Consumer Electronics",
            "market_cap": "2.5T"
        }
        
        response = await azure_client.analyze_financial_entity(entity_data)
        assert response.content is not None, "Should get analysis content"
        assert response.model is not None, "Should have model information"
        assert response.usage is not None, "Should have usage information"
        
        # Test streaming
        async for chunk in azure_client.stream_analysis(
            LLMRequest(prompt="Analyze the technology sector")
        ):
            assert chunk is not None, "Should get streaming chunks"
            break  # Just test first chunk
        
        # Test usage stats
        usage_stats = azure_client.get_usage_stats()
        assert "request_count" in usage_stats, "Should have request count"
        assert "total_tokens" in usage_stats, "Should have total tokens"
        assert "total_cost" in usage_stats, "Should have total cost"
    
    @pytest.mark.integration
    async def test_financial_analyzer(self):
        """Test financial LLM analyzer."""
        # Create mock Azure client for testing
        class MockAzureClient:
            async def _make_request(self, request):
                return type('MockResponse', (), {
                    'content': f"Mock analysis for {request.metadata.get('analysis_type', 'unknown')}",
                    'model': 'gpt-4',
                    'usage': {'total_tokens': 100},
                    'finish_reason': 'stop',
                    'response_time': 1.0,
                    'cost_estimate': 0.003,
                    'metadata': request.metadata
                })()
        
        mock_client = MockAzureClient()
        analyzer = create_financial_analyzer(mock_client)
        
        # Test portfolio risk analysis
        portfolio_data = {
            "holdings": {"AAPL": 0.3, "GOOGL": 0.4, "MSFT": 0.3},
            "risk_tolerance": "Medium",
            "investment_horizon": "5 years"
        }
        
        response = await analyzer.analyze_portfolio_risk(portfolio_data)
        assert "portfolio risk analysis" in response.content.lower(), "Should analyze portfolio risk"
        
        # Test investment report generation
        company_data = {
            "name": "Test Company",
            "ticker": "TEST",
            "sector": "Technology",
            "industry": "Software",
            "market_cap": "1B"
        }
        
        response = await analyzer.generate_investment_report(company_data)
        assert "investment report" in response.content.lower(), "Should generate investment report"
        
        # Test market sentiment analysis
        market_data = {
            "indicators": {"volatility": "High", "trend": "Bullish"},
            "recent_events": "Market rally",
            "economic_indicators": {"gdp_growth": "2.5%", "inflation": "3.2%"}
        }
        
        response = await analyzer.analyze_market_sentiment(market_data)
        assert "market sentiment" in response.content.lower(), "Should analyze market sentiment"


# Performance benchmarks
class TestPerformanceBenchmarks:
    """Performance benchmarks for the system."""
    
    @pytest.mark.performance
    async def test_large_graph_performance(self, test_data_generator):
        """Benchmark large graph operations."""
        # Generate large dataset
        companies = test_data_generator.generate_companies(1000)
        stocks = test_data_generator.generate_stocks(companies)
        relationships = test_data_generator.generate_relationships(companies, stocks)
        
        graph = FinancialKnowledgeGraph(
            id="benchmark_graph",
            name="Performance Benchmark Graph"
        )
        
        # Benchmark node addition
        start_time = time.time()
        for company in companies:
            entity = FinancialEntity(
                id=company.id,
                type=EntityType.COMPANY,
                name=company.name,
                symbol=company.ticker,
                properties=company.dict()
            )
            graph.add_node(entity)
        
        node_time = time.time() - start_time
        logger.info(f"Added 1000 nodes in {node_time:.2f} seconds ({1000/node_time:.0f} nodes/sec)")
        
        # Benchmark edge addition
        start_time = time.time()
        for rel in relationships:
            graph.add_edge(rel.source_id, rel.target_id, rel)
        
        edge_time = time.time() - start_time
        logger.info(f"Added 1000 edges in {edge_time:.2f} seconds ({1000/edge_time:.0f} edges/sec)")
        
        # Benchmark statistics calculation
        start_time = time.time()
        stats = graph.get_statistics()
        stats_time = time.time() - start_time
        logger.info(f"Calculated statistics in {stats_time:.3f} seconds")
        
        # Benchmark NetworkX conversion
        start_time = time.time()
        nx_graph = graph.to_networkx()
        nx_time = time.time() - start_time
        logger.info(f"Converted to NetworkX in {nx_time:.3f} seconds")
        
        # Benchmark analytics
        analyzer = GraphAnalyzer()
        
        start_time = time.time()
        centrality = analyzer.calculate_centrality(nx_graph, "degree")
        centrality_time = time.time() - start_time
        logger.info(f"Calculated degree centrality in {centrality_time:.3f} seconds")
        
        start_time = time.time()
        communities = analyzer.detect_communities(nx_graph)
        communities_time = time.time() - start_time
        logger.info(f"Detected communities in {communities_time:.3f} seconds")
        
        # Performance assertions
        assert node_time < 2.0, f"Node addition too slow: {node_time:.2f}s"
        assert edge_time < 2.0, f"Edge addition too slow: {edge_time:.2f}s"
        assert stats_time < 0.5, f"Statistics calculation too slow: {stats_time:.3f}s"
        assert nx_time < 1.0, f"NetworkX conversion too slow: {nx_time:.3f}s"
        assert centrality_time < 1.0, f"Centrality calculation too slow: {centrality_time:.3f}s"
        assert communities_time < 2.0, f"Community detection too slow: {communities_time:.3f}s"
    
    @pytest.mark.performance
    async def test_memory_efficiency(self, test_data_generator):
        """Benchmark memory efficiency."""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        # Generate and process large dataset
        companies = test_data_generator.generate_companies(5000)
        stocks = test_data_generator.generate_stocks(companies)
        relationships = test_data_generator.generate_relationships(companies, stocks)
        
        graph = FinancialKnowledgeGraph(
            id="memory_benchmark_graph",
            name="Memory Benchmark Graph"
        )
        
        # Add all data
        for company in companies:
            entity = FinancialEntity(
                id=company.id,
                type=EntityType.COMPANY,
                name=company.name,
                symbol=company.ticker,
                properties=company.dict()
            )
            graph.add_node(entity)
        
        for rel in relationships:
            graph.add_edge(rel.source_id, rel.target_id, rel)
        
        # Measure memory usage
        final_memory = process.memory_info().rss
        memory_increase = final_memory - initial_memory
        memory_increase_mb = memory_increase / 1024 / 1024
        
        logger.info(f"Memory usage: {memory_increase_mb:.1f}MB for 5000 entities")
        
        # Memory should be reasonable (less than 200MB for 5000 entities)
        assert memory_increase_mb < 200, f"Memory usage too high: {memory_increase_mb:.1f}MB"
        
        # Test memory cleanup
        del graph
        import gc
        gc.collect()
        
        cleanup_memory = process.memory_info().rss
        cleanup_increase = cleanup_memory - initial_memory
        cleanup_increase_mb = cleanup_increase / 1024 / 1024
        
        logger.info(f"Memory after cleanup: {cleanup_increase_mb:.1f}MB")
        
        # Cleanup should reduce memory significantly
        assert cleanup_increase_mb < memory_increase_mb * 0.5, "Memory cleanup should be effective"
