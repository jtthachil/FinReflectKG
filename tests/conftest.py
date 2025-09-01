"""
Pytest configuration and fixtures for FinReflectKG
"""

import pytest
import asyncio
import tempfile
import os
from pathlib import Path
from typing import Generator, Dict, Any
from unittest.mock import Mock, AsyncMock

# Add src to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.models.graph import FinancialKnowledgeGraph
from src.models.entities import FinancialEntity, EntityType, Company, Stock
from src.models.relationships import GenericRelationship, RelationshipType
from src.core.interfaces import Repository, Service, DataIngestionStrategy
from src.core.factory import DependencyContainer, ServiceLocator


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield Path(temp_dir)


@pytest.fixture
def sample_company_data() -> Dict[str, Any]:
    """Sample company data for testing."""
    return {
        "id": "AAPL",
        "name": "Apple Inc.",
        "ticker": "AAPL",
        "sector": "Technology",
        "industry": "Consumer Electronics",
        "country": "USA",
        "market_cap": 2000000000000,
        "employees": 154000,
        "website": "https://www.apple.com",
        "description": "Apple Inc. designs, manufactures, and markets smartphones, personal computers, tablets, wearables, and accessories worldwide."
    }


@pytest.fixture
def sample_stock_data() -> Dict[str, Any]:
    """Sample stock data for testing."""
    return {
        "id": "AAPL_stock",
        "symbol": "AAPL",
        "company_id": "AAPL",
        "exchange": "NASDAQ",
        "currency": "USD",
        "shares_outstanding": 16000000000,
        "beta": 1.2,
        "pe_ratio": 25.5,
        "pb_ratio": 15.2,
        "dividend_yield": 0.6
    }


@pytest.fixture
def sample_relationship_data() -> Dict[str, Any]:
    """Sample relationship data for testing."""
    return {
        "id": "rel_1",
        "source_id": "company_AAPL",
        "target_id": "stock_AAPL_stock",
        "relationship_type": RelationshipType.ISSUES,
        "properties": {
            "source": "test",
            "symbol": "AAPL"
        }
    }


@pytest.fixture
def sample_company() -> Company:
    """Create a sample company entity."""
    return Company(
        id="AAPL",
        name="Apple Inc.",
        ticker="AAPL",
        sector="Technology",
        industry="Consumer Electronics",
        country="USA",
        market_cap=2000000000000,
        employees=154000,
        website="https://www.apple.com",
        description="Apple Inc. designs, manufactures, and markets smartphones, personal computers, tablets, wearables, and accessories worldwide."
    )


@pytest.fixture
def sample_stock() -> Stock:
    """Create a sample stock entity."""
    return Stock(
        id="AAPL_stock",
        symbol="AAPL",
        company_id="AAPL",
        exchange="NASDAQ",
        currency="USD",
        shares_outstanding=16000000000,
        beta=1.2,
        pe_ratio=25.5,
        pb_ratio=15.2,
        dividend_yield=0.6
    )


@pytest.fixture
def sample_financial_entity() -> FinancialEntity:
    """Create a sample financial entity."""
    return FinancialEntity(
        id="test_entity",
        type=EntityType.COMPANY,
        name="Test Company",
        symbol="TEST",
        properties={"test_prop": "test_value"}
    )


@pytest.fixture
def sample_relationship() -> GenericRelationship:
    """Create a sample relationship."""
    return GenericRelationship(
        id="test_rel",
        source_id="source_entity",
        target_id="target_entity",
        relationship_type=RelationshipType.OWNS,
        properties={"ownership_percentage": 50.0}
    )


@pytest.fixture
def sample_graph() -> FinancialKnowledgeGraph:
    """Create a sample knowledge graph."""
    graph = FinancialKnowledgeGraph(
        id="test_graph",
        name="Test Graph",
        description="A test financial knowledge graph"
    )
    
    # Add sample entities
    company = Company(
        id="AAPL",
        name="Apple Inc.",
        ticker="AAPL",
        sector="Technology"
    )
    
    stock = Stock(
        id="AAPL_stock",
        symbol="AAPL",
        company_id="AAPL",
        exchange="NASDAQ"
    )
    
    graph.add_node(FinancialEntity(
        id=company.id,
        type=EntityType.COMPANY,
        name=company.name,
        symbol=company.ticker,
        properties=company.dict()
    ))
    
    graph.add_node(FinancialEntity(
        id=stock.id,
        type=EntityType.STOCK,
        name=f"{company.name} Stock",
        symbol=stock.symbol,
        properties=stock.dict()
    ))
    
    # Add relationship
    rel = GenericRelationship(
        id="rel_1",
        source_id="company_AAPL",
        target_id="stock_AAPL_stock",
        relationship_type=RelationshipType.ISSUES
    )
    
    graph.add_edge("company_AAPL", "stock_AAPL_stock", rel)
    
    return graph


@pytest.fixture
def mock_repository() -> Mock:
    """Create a mock repository."""
    mock_repo = Mock(spec=Repository)
    mock_repo.create = AsyncMock()
    mock_repo.read = AsyncMock()
    mock_repo.update = AsyncMock()
    mock_repo.delete = AsyncMock()
    mock_repo.list = AsyncMock()
    return mock_repo


@pytest.fixture
def mock_service() -> Mock:
    """Create a mock service."""
    mock_svc = Mock(spec=Service)
    mock_svc.process = AsyncMock()
    return mock_svc


@pytest.fixture
def mock_data_ingestion_strategy() -> Mock:
    """Create a mock data ingestion strategy."""
    mock_strategy = Mock(spec=DataIngestionStrategy)
    mock_strategy.connect = AsyncMock(return_value=True)
    mock_strategy.disconnect = AsyncMock(return_value=True)
    mock_strategy.extract = AsyncMock(return_value=[])
    mock_strategy.transform = AsyncMock(return_value=[])
    mock_strategy.load = AsyncMock(return_value=True)
    return mock_strategy


@pytest.fixture
def dependency_container() -> DependencyContainer:
    """Create a dependency container for testing."""
    return DependencyContainer()


@pytest.fixture
def service_locator() -> ServiceLocator:
    """Create a service locator for testing."""
    return ServiceLocator.get_instance()


@pytest.fixture
def mock_config() -> Dict[str, Any]:
    """Mock configuration for testing."""
    return {
        "app": {
            "name": "FinReflectKG Test",
            "version": "1.0.0",
            "debug": True,
            "host": "127.0.0.1",
            "port": 8000
        },
        "database": {
            "sqlite": {
                "url": "sqlite:///./test.db"
            },
            "neo4j": {
                "uri": "bolt://localhost:7687",
                "user": "neo4j",
                "password": "test_password"
            },
            "redis": {
                "url": "redis://localhost:6379"
            }
        },
        "api_keys": {
            "alpha_vantage": "test_key",
            "quandl": "test_key"
        },
        "data_sources": ["yfinance", "alpha_vantage", "csv"],
        "graph": {
            "max_size": 1000,
            "cache_ttl": 1800
        }
    }


@pytest.fixture
def mock_environment_variables(monkeypatch):
    """Set mock environment variables for testing."""
    env_vars = {
        "DEBUG": "true",
        "HOST": "127.0.0.1",
        "PORT": "8000",
        "DATABASE_URL": "sqlite:///./test.db",
        "NEO4J_URI": "bolt://localhost:7687",
        "NEO4J_USER": "neo4j",
        "NEO4J_PASSWORD": "test_password",
        "REDIS_URL": "redis://localhost:6379",
        "ALPHA_VANTAGE_API_KEY": "test_key",
        "QUANDL_API_KEY": "test_key",
        "SECRET_KEY": "test_secret_key",
        "LOG_LEVEL": "DEBUG"
    }
    
    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)


@pytest.fixture
def test_data_files(temp_dir) -> Dict[str, Path]:
    """Create test data files."""
    # Create sample CSV file
    csv_file = temp_dir / "test_companies.csv"
    csv_content = """id,name,ticker,sector,industry,country,market_cap,employees
AAPL,Apple Inc.,AAPL,Technology,Consumer Electronics,USA,2000000000000,154000
GOOGL,Alphabet Inc.,GOOGL,Technology,Internet Content & Information,USA,1500000000000,156500
MSFT,Microsoft Corporation,MSFT,Technology,Software—Infrastructure,USA,1800000000000,181000"""
    
    csv_file.write_text(csv_content)
    
    # Create sample JSON file
    json_file = temp_dir / "test_graph.json"
    json_content = """{
        "id": "test_json_graph",
        "name": "Test JSON Graph",
        "description": "A test graph from JSON",
        "nodes": [],
        "edges": []
    }"""
    
    json_file.write_text(json_content)
    
    return {
        "csv": csv_file,
        "json": json_file
    }


@pytest.fixture
def mock_neo4j_graph():
    """Create a mock Neo4j graph."""
    mock_graph = Mock()
    mock_graph.run = Mock()
    mock_graph.run.return_value.data = Mock(return_value=[])
    return mock_graph


@pytest.fixture
def mock_redis_client():
    """Create a mock Redis client."""
    mock_client = AsyncMock()
    mock_client.ping = AsyncMock(return_value=True)
    mock_client.get = AsyncMock()
    mock_client.set = AsyncMock()
    mock_client.setex = AsyncMock()
    mock_client.delete = AsyncMock()
    return mock_client


@pytest.fixture
def mock_yfinance_ticker():
    """Create a mock YFinance ticker."""
    mock_ticker = Mock()
    mock_ticker.info = {
        "symbol": "AAPL",
        "longName": "Apple Inc.",
        "shortName": "Apple Inc.",
        "sector": "Technology",
        "industry": "Consumer Electronics",
        "country": "USA",
        "marketCap": 2000000000000,
        "fullTimeEmployees": 154000,
        "website": "https://www.apple.com",
        "longBusinessSummary": "Apple Inc. designs, manufactures, and markets smartphones...",
        "exchange": "NASDAQ",
        "currency": "USD",
        "sharesOutstanding": 16000000000,
        "beta": 1.2,
        "trailingPE": 25.5,
        "priceToBook": 15.2,
        "dividendYield": 0.006
    }
    mock_ticker.history = Mock(return_value=Mock())
    mock_ticker.institutional_holders = Mock(return_value=None)
    return mock_ticker


@pytest.fixture
def mock_aiohttp_session():
    """Create a mock aiohttp session."""
    mock_session = AsyncMock()
    mock_response = AsyncMock()
    mock_response.status = 200
    mock_response.json = AsyncMock(return_value={
        "Name": "Apple Inc.",
        "Sector": "Technology",
        "Industry": "Consumer Electronics",
        "Country": "USA",
        "MarketCapitalization": "2000000000000",
        "FullTimeEmployees": "154000",
        "Description": "Apple Inc. designs, manufactures...",
        "Exchange": "NASDAQ",
        "Currency": "USD",
        "SharesOutstanding": "16000000000",
        "PERatio": "25.5",
        "PriceToBookRatio": "15.2",
        "DividendYield": "0.006"
    })
    
    mock_session.get = AsyncMock(return_value=mock_response)
    mock_session.close = AsyncMock()
    return mock_session


@pytest.fixture
def mock_networkx_graph():
    """Create a mock NetworkX graph."""
    mock_nx_graph = Mock()
    mock_nx_graph.nodes = Mock(return_value=["node1", "node2", "node3"])
    mock_nx_graph.edges = Mock(return_value=[("node1", "node2"), ("node2", "node3")])
    mock_nx_graph.number_of_nodes = Mock(return_value=3)
    mock_nx_graph.number_of_edges = Mock(return_value=2)
    mock_nx_graph.degree = Mock(return_value={"node1": 1, "node2": 2, "node3": 1})
    mock_nx_graph.neighbors = Mock(return_value=["node2"])
    mock_nx_graph.is_connected = Mock(return_value=True)
    mock_nx_graph.subgraph = Mock(return_value=mock_nx_graph)
    
    # Mock centrality methods
    mock_nx_graph.betweenness_centrality = Mock(return_value={"node1": 0.0, "node2": 1.0, "node3": 0.0})
    mock_nx_graph.closeness_centrality = Mock(return_value={"node1": 0.5, "node2": 1.0, "node3": 0.5})
    mock_nx_graph.eigenvector_centrality_numpy = Mock(return_value={"node1": 0.5, "node2": 1.0, "node3": 0.5})
    mock_nx_graph.degree_centrality = Mock(return_value={"node1": 0.5, "node2": 1.0, "node3": 0.5})
    mock_nx_graph.pagerank = Mock(return_value={"node1": 0.33, "node2": 0.34, "node3": 0.33})
    
    # Mock community detection methods
    mock_nx_graph.community = Mock()
    mock_nx_graph.community.label_propagation_communities = Mock(return_value=[{"node1", "node2"}, {"node3"}])
    
    # Mock path finding
    mock_nx_graph.shortest_path = Mock(return_value=["node1", "node2", "node3"])
    
    # Mock clustering
    mock_nx_graph.average_clustering = Mock(return_value=0.5)
    mock_nx_graph.density = Mock(return_value=0.33)
    
    return mock_nx_graph


@pytest.fixture
def mock_plotly_figure():
    """Create a mock Plotly figure."""
    mock_fig = Mock()
    mock_fig.add_trace = Mock()
    mock_fig.update_layout = Mock()
    mock_fig.write_html = Mock()
    mock_fig.data = []
    return mock_fig


@pytest.fixture
def performance_benchmark():
    """Performance benchmarking fixture."""
    import time
    
    class PerformanceBenchmark:
        def __init__(self):
            self.start_time = None
            self.end_time = None
        
        def start(self):
            self.start_time = time.time()
        
        def stop(self):
            self.end_time = time.time()
        
        def get_duration(self) -> float:
            if self.start_time and self.end_time:
                return self.end_time - self.start_time
            return 0.0
        
        def get_duration_ms(self) -> float:
            return self.get_duration() * 1000
        
        def __enter__(self):
            self.start()
            return self
        
        def __exit__(self, exc_type, exc_val, exc_tb):
            self.stop()
    
    return PerformanceBenchmark


@pytest.fixture
def memory_profiler():
    """Memory profiling fixture."""
    import psutil
    import os
    
    class MemoryProfiler:
        def __init__(self):
            self.process = psutil.Process(os.getpid())
            self.start_memory = None
            self.end_memory = None
        
        def start(self):
            self.start_memory = self.process.memory_info().rss
        
        def stop(self):
            self.end_memory = self.process.memory_info().rss
        
        def get_memory_usage(self) -> int:
            if self.start_memory and self.end_memory:
                return self.end_memory - self.start_memory
            return 0
        
        def get_memory_usage_mb(self) -> float:
            return self.get_memory_usage() / 1024 / 1024
        
        def __enter__(self):
            self.start()
            return self
        
        def __exit__(self, exc_type, exc_val, exc_tb):
            self.stop()
    
    return MemoryProfiler


# Custom markers for different test types
def pytest_configure(config):
    """Configure custom pytest markers."""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "performance: mark test as a performance test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
    config.addinivalue_line(
        "markers", "api: mark test as an API test"
    )
    config.addinivalue_line(
        "markers", "database: mark test as a database test"
    )
    config.addinivalue_line(
        "markers", "external: mark test as requiring external services"
    )


# Test data generators
class TestDataGenerator:
    """Generate test data for various scenarios."""
    
    @staticmethod
    def generate_companies(count: int) -> list[Company]:
        """Generate a list of test companies."""
        companies = []
        for i in range(count):
            company = Company(
                id=f"COMP{i}",
                name=f"Test Company {i}",
                ticker=f"TST{i}",
                sector=f"Sector {i % 5}",
                industry=f"Industry {i % 10}",
                country=f"Country {i % 3}",
                market_cap=1000000000 * (i + 1),
                employees=1000 * (i + 1)
            )
            companies.append(company)
        return companies
    
    @staticmethod
    def generate_stocks(companies: list[Company]) -> list[Stock]:
        """Generate stocks for given companies."""
        stocks = []
        for i, company in enumerate(companies):
            stock = Stock(
                id=f"{company.id}_stock",
                symbol=company.ticker,
                company_id=company.id,
                exchange=f"Exchange {i % 3}",
                currency="USD",
                shares_outstanding=1000000 * (i + 1),
                beta=0.5 + (i * 0.1),
                pe_ratio=10.0 + (i * 2.0),
                pb_ratio=1.0 + (i * 0.5),
                dividend_yield=0.01 + (i * 0.005)
            )
            stocks.append(stock)
        return stocks
    
    @staticmethod
    def generate_relationships(companies: list[Company], stocks: list[Stock]) -> list[GenericRelationship]:
        """Generate relationships between companies and stocks."""
        relationships = []
        for company, stock in zip(companies, stocks):
            rel = GenericRelationship(
                id=f"rel_{company.id}_{stock.id}",
                source_id=f"company_{company.id}",
                target_id=f"stock_{stock.id}",
                relationship_type=RelationshipType.ISSUES,
                properties={"source": "test", "symbol": company.ticker}
            )
            relationships.append(rel)
        return relationships


@pytest.fixture
def test_data_generator():
    """Provide test data generator."""
    return TestDataGenerator
