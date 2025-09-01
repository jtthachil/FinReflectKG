"""
Core interfaces and abstract base classes for FinReflectKG
Following SOLID principles and design patterns
"""

from abc import ABC, abstractmethod
from typing import Protocol, Generic, TypeVar, Dict, Any, List, Optional
from datetime import datetime
import asyncio

# Type variables for generic classes
T = TypeVar('T')
K = TypeVar('K')
V = TypeVar('V')


class Identifiable(Protocol):
    """Protocol for objects that have an ID"""
    id: str


class Timestamped(Protocol):
    """Protocol for objects that have timestamps"""
    created_at: datetime
    updated_at: datetime


class Entity(Identifiable, Timestamped, Protocol):
    """Protocol for basic entities"""
    pass


class Repository(Generic[T], ABC):
    """Abstract repository pattern for data access"""
    
    @abstractmethod
    async def create(self, entity: T) -> T:
        """Create a new entity"""
        pass
    
    @abstractmethod
    async def read(self, entity_id: str) -> Optional[T]:
        """Read an entity by ID"""
        pass
    
    @abstractmethod
    async def update(self, entity: T) -> T:
        """Update an existing entity"""
        pass
    
    @abstractmethod
    async def delete(self, entity_id: str) -> bool:
        """Delete an entity by ID"""
        pass
    
    @abstractmethod
    async def list(self, filters: Optional[Dict[str, Any]] = None) -> List[T]:
        """List entities with optional filtering"""
        pass


class Service(Generic[T], ABC):
    """Abstract service layer for business logic"""
    
    def __init__(self, repository: Repository[T]):
        self.repository = repository
    
    @abstractmethod
    async def process(self, data: Any) -> T:
        """Process business logic"""
        pass


class DataIngestionStrategy(ABC):
    """Strategy pattern for data ingestion"""
    
    @abstractmethod
    async def connect(self) -> bool:
        """Connect to data source"""
        pass
    
    @abstractmethod
    async def disconnect(self) -> bool:
        """Disconnect from data source"""
        pass
    
    @abstractmethod
    async def extract(self, filters: Optional[Dict[str, Any]] = None) -> List[Any]:
        """Extract data from source"""
        pass
    
    @abstractmethod
    async def transform(self, raw_data: List[Any]) -> List[Any]:
        """Transform raw data to domain models"""
        pass
    
    @abstractmethod
    async def load(self, transformed_data: List[Any]) -> bool:
        """Load transformed data into target system"""
        pass


class GraphAlgorithm(ABC):
    """Strategy pattern for graph algorithms"""
    
    @abstractmethod
    async def execute(self, graph: Any, **kwargs) -> Dict[str, Any]:
        """Execute the algorithm on the graph"""
        pass
    
    @abstractmethod
    def get_complexity(self) -> str:
        """Get algorithm complexity"""
        pass
    
    @abstractmethod
    def get_requirements(self) -> List[str]:
        """Get algorithm requirements"""
        pass


class CacheStrategy(ABC):
    """Strategy pattern for caching"""
    
    @abstractmethod
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        pass
    
    @abstractmethod
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache"""
        pass
    
    @abstractmethod
    async def delete(self, key: str) -> bool:
        """Delete value from cache"""
        pass
    
    @abstractmethod
    async def clear(self) -> bool:
        """Clear all cache"""
        pass


class EventPublisher(ABC):
    """Observer pattern for event publishing"""
    
    def __init__(self):
        self._subscribers: List[Any] = []
    
    def subscribe(self, subscriber: Any) -> None:
        """Subscribe to events"""
        if subscriber not in self._subscribers:
            self._subscribers.append(subscriber)
    
    def unsubscribe(self, subscriber: Any) -> None:
        """Unsubscribe from events"""
        if subscriber in self._subscribers:
            self._subscribers.remove(subscriber)
    
    @abstractmethod
    async def publish(self, event: Any) -> None:
        """Publish an event to all subscribers"""
        pass


class MetricsCollector(ABC):
    """Interface for metrics collection"""
    
    @abstractmethod
    def record_counter(self, name: str, value: int = 1, labels: Optional[Dict[str, str]] = None) -> None:
        """Record a counter metric"""
        pass
    
    @abstractmethod
    def record_gauge(self, name: str, value: float, labels: Optional[Dict[str, str]] = None) -> None:
        """Record a gauge metric"""
        pass
    
    @abstractmethod
    def record_histogram(self, name: str, value: float, labels: Optional[Dict[str, str]] = None) -> None:
        """Record a histogram metric"""
        pass


class ConfigurationProvider(ABC):
    """Interface for configuration management"""
    
    @abstractmethod
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        pass
    
    @abstractmethod
    def get_section(self, section: str) -> Dict[str, Any]:
        """Get configuration section"""
        pass
    
    @abstractmethod
    def reload(self) -> None:
        """Reload configuration"""
        pass


class Logger(ABC):
    """Interface for logging"""
    
    @abstractmethod
    def debug(self, message: str, **kwargs) -> None:
        """Log debug message"""
        pass
    
    @abstractmethod
    def info(self, message: str, **kwargs) -> None:
        """Log info message"""
        pass
    
    @abstractmethod
    def warning(self, message: str, **kwargs) -> None:
        """Log warning message"""
        pass
    
    @abstractmethod
    def error(self, message: str, **kwargs) -> None:
        """Log error message"""
        pass
    
    @abstractmethod
    def critical(self, message: str, **kwargs) -> None:
        """Log critical message"""
        pass


class HealthCheck(ABC):
    """Interface for health checks"""
    
    @abstractmethod
    async def check(self) -> Dict[str, Any]:
        """Perform health check"""
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """Get health check name"""
        pass


class RateLimiter(ABC):
    """Interface for rate limiting"""
    
    @abstractmethod
    async def is_allowed(self, key: str) -> bool:
        """Check if request is allowed"""
        pass
    
    @abstractmethod
    async def record_request(self, key: str) -> None:
        """Record a request"""
        pass


class ValidationRule(ABC):
    """Interface for validation rules"""
    
    @abstractmethod
    def validate(self, value: Any) -> bool:
        """Validate a value"""
        pass
    
    @abstractmethod
    def get_error_message(self) -> str:
        """Get error message for validation failure"""
        pass


class DataProcessor(ABC):
    """Interface for data processing pipelines"""
    
    @abstractmethod
    async def process(self, data: Any) -> Any:
        """Process data through the pipeline"""
        pass
    
    @abstractmethod
    def add_step(self, step: Any) -> None:
        """Add a processing step"""
        pass
    
    @abstractmethod
    def remove_step(self, step: Any) -> None:
        """Remove a processing step"""
        pass


class GraphBuilder(ABC):
    """Interface for graph construction"""
    
    @abstractmethod
    async def build(self, data: Any) -> Any:
        """Build graph from data"""
        pass
    
    @abstractmethod
    async def add_node(self, node: Any) -> str:
        """Add node to graph"""
        pass
    
    @abstractmethod
    async def add_edge(self, source: str, target: str, relationship: Any) -> str:
        """Add edge to graph"""
        pass
    
    @abstractmethod
    async def optimize(self) -> None:
        """Optimize graph structure"""
        pass


class ExportStrategy(ABC):
    """Strategy pattern for data export"""
    
    @abstractmethod
    async def export(self, data: Any, format: str, **kwargs) -> Any:
        """Export data in specified format"""
        pass
    
    @abstractmethod
    def supports_format(self, format: str) -> bool:
        """Check if format is supported"""
        pass
    
    @abstractmethod
    def get_supported_formats(self) -> List[str]:
        """Get list of supported formats"""
        pass
