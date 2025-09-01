"""
Factory patterns and dependency injection for FinReflectKG
Following Factory Method and Abstract Factory patterns
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Type, Optional, Callable
from functools import wraps
import asyncio
from loguru import logger

from .interfaces import (
    DataIngestionStrategy, GraphAlgorithm, CacheStrategy, 
    ExportStrategy, ValidationRule, HealthCheck
)


class DataIngestionFactory(ABC):
    """Abstract factory for data ingestion strategies"""
    
    @abstractmethod
    def create_strategy(self, source_type: str, config: Dict[str, Any]) -> DataIngestionStrategy:
        """Create data ingestion strategy"""
        pass
    
    @abstractmethod
    def get_supported_sources(self) -> list[str]:
        """Get list of supported data sources"""
        pass


class GraphAlgorithmFactory(ABC):
    """Abstract factory for graph algorithms"""
    
    @abstractmethod
    def create_algorithm(self, algorithm_type: str, config: Dict[str, Any]) -> GraphAlgorithm:
        """Create graph algorithm"""
        pass
    
    @abstractmethod
    def get_supported_algorithms(self) -> list[str]:
        """Get list of supported algorithms"""
        pass


class CacheFactory(ABC):
    """Abstract factory for cache strategies"""
    
    @abstractmethod
    def create_cache(self, cache_type: str, config: Dict[str, Any]) -> CacheStrategy:
        """Create cache strategy"""
        pass
    
    @abstractmethod
    def get_supported_cache_types(self) -> list[str]:
        """Get list of supported cache types"""
        pass


class ExportFactory(ABC):
    """Abstract factory for export strategies"""
    
    @abstractmethod
    def create_exporter(self, format_type: str, config: Dict[str, Any]) -> ExportStrategy:
        """Create export strategy"""
        pass
    
    @abstractmethod
    def get_supported_formats(self) -> list[str]:
        """Get list of supported export formats"""
        pass


class ValidationRuleFactory(ABC):
    """Abstract factory for validation rules"""
    
    @abstractmethod
    def create_rule(self, rule_type: str, config: Dict[str, Any]) -> ValidationRule:
        """Create validation rule"""
        pass
    
    @abstractmethod
    def get_supported_rules(self) -> list[str]:
        """Get list of supported validation rules"""
        pass


class HealthCheckFactory(ABC):
    """Abstract factory for health checks"""
    
    @abstractmethod
    def create_health_check(self, check_type: str, config: Dict[str, Any]) -> HealthCheck:
        """Create health check"""
        pass
    
    @abstractmethod
    def get_supported_checks(self) -> list[str]:
        """Get list of supported health check types"""
        pass


class DependencyContainer:
    """Dependency injection container following IoC principle"""
    
    def __init__(self):
        self._services: Dict[str, Any] = {}
        self._factories: Dict[str, Callable] = {}
        self._singletons: Dict[str, Any] = {}
    
    def register_service(self, name: str, service: Any) -> None:
        """Register a service instance"""
        self._services[name] = service
        logger.debug(f"Registered service: {name}")
    
    def register_factory(self, name: str, factory: Callable) -> None:
        """Register a factory function"""
        self._factories[name] = factory
        logger.debug(f"Registered factory: {name}")
    
    def register_singleton(self, name: str, factory: Callable) -> None:
        """Register a singleton factory"""
        self._factories[name] = factory
        self._singletons[name] = None
        logger.debug(f"Registered singleton: {name}")
    
    def get_service(self, name: str) -> Any:
        """Get a service instance"""
        if name in self._services:
            return self._services[name]
        
        if name in self._factories:
            if name in self._singletons:
                # Singleton pattern
                if self._singletons[name] is None:
                    self._singletons[name] = self._factories[name]()
                return self._singletons[name]
            else:
                # Factory pattern
                return self._factories[name]()
        
        raise KeyError(f"Service '{name}' not found")
    
    def has_service(self, name: str) -> bool:
        """Check if service exists"""
        return name in self._services or name in self._factories
    
    def clear(self) -> None:
        """Clear all registered services and factories"""
        self._services.clear()
        self._factories.clear()
        self._singletons.clear()
        logger.debug("Cleared dependency container")


class ServiceLocator:
    """Service locator pattern for global service access"""
    
    _instance: Optional['ServiceLocator'] = None
    _container: Optional[DependencyContainer] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    @classmethod
    def get_instance(cls) -> 'ServiceLocator':
        """Get singleton instance"""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def set_container(self, container: DependencyContainer) -> None:
        """Set dependency container"""
        self._container = container
        logger.debug("Service locator container set")
    
    def get_service(self, name: str) -> Any:
        """Get service from container"""
        if self._container is None:
            raise RuntimeError("Dependency container not set")
        return self._container.get_service(name)
    
    def has_service(self, name: str) -> bool:
        """Check if service exists in container"""
        if self._container is None:
            return False
        return self._container.has_service(name)


class ObjectPool:
    """Object pool pattern for resource management"""
    
    def __init__(self, factory: Callable, max_size: int = 10):
        self._factory = factory
        self._max_size = max_size
        self._pool: list[Any] = []
        self._in_use: set[Any] = set()
        self._lock = asyncio.Lock()
    
    async def acquire(self) -> Any:
        """Acquire object from pool"""
        async with self._lock:
            if self._pool:
                obj = self._pool.pop()
            else:
                obj = self._factory()
            
            self._in_use.add(obj)
            return obj
    
    async def release(self, obj: Any) -> None:
        """Release object back to pool"""
        async with self._lock:
            if obj in self._in_use:
                self._in_use.remove(obj)
                if len(self._pool) < self._max_size:
                    self._pool.append(obj)
    
    async def clear(self) -> None:
        """Clear all objects in pool"""
        async with self._lock:
            self._pool.clear()
            self._in_use.clear()


class Builder:
    """Builder pattern for complex object construction"""
    
    def __init__(self):
        self.reset()
    
    def reset(self) -> None:
        """Reset builder state"""
        self._product = {}
    
    def add_part(self, part_name: str, part_value: Any) -> 'Builder':
        """Add a part to the product"""
        self._product[part_name] = part_value
        return self
    
    def build(self) -> Dict[str, Any]:
        """Build the final product"""
        result = self._product.copy()
        self.reset()
        return result


class Prototype:
    """Prototype pattern for object cloning"""
    
    def clone(self) -> 'Prototype':
        """Create a clone of this object"""
        import copy
        return copy.deepcopy(self)


class Decorator:
    """Decorator pattern for adding functionality"""
    
    def __init__(self, component: Any):
        self._component = component
    
    def operation(self) -> str:
        """Base operation"""
        return self._component.operation()


class Adapter:
    """Adapter pattern for interface compatibility"""
    
    def __init__(self, adaptee: Any):
        self._adaptee = adaptee
    
    def request(self) -> str:
        """Adapt the interface"""
        return self._adaptee.specific_request()


class Facade:
    """Facade pattern for simplifying complex subsystem"""
    
    def __init__(self, subsystem_a: Any, subsystem_b: Any):
        self._subsystem_a = subsystem_a
        self._subsystem_b = subsystem_b
    
    def operation(self) -> str:
        """Simplified operation interface"""
        result = []
        result.append(self._subsystem_a.operation_a())
        result.append(self._subsystem_b.operation_b())
        return " ".join(result)


class Observer:
    """Observer pattern for event handling"""
    
    def __init__(self):
        self._observers: list[Callable] = []
    
    def attach(self, observer: Callable) -> None:
        """Attach an observer"""
        if observer not in self._observers:
            self._observers.append(observer)
    
    def detach(self, observer: Callable) -> None:
        """Detach an observer"""
        if observer in self._observers:
            self._observers.remove(observer)
    
    def notify(self, event: Any) -> None:
        """Notify all observers"""
        for observer in self._observers:
            try:
                observer(event)
            except Exception as e:
                logger.error(f"Error notifying observer: {e}")


class Command:
    """Command pattern for encapsulating requests"""
    
    def __init__(self, receiver: Any):
        self._receiver = receiver
    
    def execute(self) -> None:
        """Execute the command"""
        self._receiver.action()


class Invoker:
    """Invoker for command pattern"""
    
    def __init__(self):
        self._commands: list[Command] = []
    
    def store_command(self, command: Command) -> None:
        """Store a command"""
        self._commands.append(command)
    
    def execute_commands(self) -> None:
        """Execute all stored commands"""
        for command in self._commands:
            command.execute()
        self._commands.clear()


class State:
    """State pattern for object behavior changes"""
    
    def handle(self, context: Any) -> None:
        """Handle state-specific behavior"""
        pass


class Context:
    """Context for state pattern"""
    
    def __init__(self, state: State):
        self._state = state
    
    def request(self) -> None:
        """Request state-specific behavior"""
        self._state.handle(self)
    
    def change_state(self, state: State) -> None:
        """Change the current state"""
        self._state = state


# Utility decorators
def singleton(cls: Type[T]) -> Type[T]:
    """Singleton decorator"""
    instances: Dict[Type[T], T] = {}
    
    @wraps(cls)
    def get_instance(*args: Any, **kwargs: Any) -> T:
        if cls not in instances:
            instances[cls] = cls(*args, **kwargs)
        return instances[cls]
    
    return get_instance


def retry(max_attempts: int = 3, delay: float = 1.0):
    """Retry decorator for resilience"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        await asyncio.sleep(delay * (2 ** attempt))  # Exponential backoff
                    logger.warning(f"Attempt {attempt + 1} failed: {e}")
            
            raise last_exception
        
        return wrapper
    return decorator


def circuit_breaker(failure_threshold: int = 5, recovery_timeout: float = 60.0):
    """Circuit breaker decorator for fault tolerance"""
    def decorator(func: Callable) -> Callable:
        failures = 0
        last_failure_time = 0
        state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
        
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            nonlocal failures, last_failure_time, state
            
            current_time = asyncio.get_event_loop().time()
            
            if state == "OPEN":
                if current_time - last_failure_time > recovery_timeout:
                    state = "HALF_OPEN"
                else:
                    raise Exception("Circuit breaker is OPEN")
            
            try:
                result = await func(*args, **kwargs)
                if state == "HALF_OPEN":
                    state = "CLOSED"
                    failures = 0
                return result
            except Exception as e:
                failures += 1
                last_failure_time = current_time
                
                if failures >= failure_threshold:
                    state = "OPEN"
                
                raise e
        
        return wrapper
    return decorator
