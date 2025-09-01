# 🚀 **FinReflectKG Environment Setup Guide**

## 📋 **Prerequisites**

### **System Requirements**
- **Python**: 3.9+ (3.11+ recommended)
- **Memory**: 8GB+ RAM (16GB+ for large graphs)
- **Storage**: 10GB+ free space
- **OS**: Linux, macOS, or Windows 10+

### **Required Software**
- **Python 3.9+**: [Download here](https://www.python.org/downloads/)
- **Git**: [Download here](https://git-scm.com/downloads)
- **Docker** (optional): [Download here](https://www.docker.com/products/docker-desktop/)

## 🔧 **Environment Variables Setup**

### **1. Create `.env` File**
Create a `.env` file in your project root:

```bash
# Application Configuration
DEBUG=true
HOST=127.0.0.1
PORT=8000
SECRET_KEY=your-super-secret-key-here
LOG_LEVEL=INFO

# Database Configuration
DATABASE_URL=sqlite:///./finreflectkg.db
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-neo4j-password
REDIS_URL=redis://localhost:6379

# Azure OpenAI Configuration
AZURE_OPENAI_API_KEY=your-azure-openai-api-key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_API_VERSION=2024-02-15-preview

# Financial Data API Keys
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-api-key
QUANDL_API_KEY=your-quandl-api-key
YAHOO_FINANCE_ENABLED=true

# Graph Configuration
GRAPH_MAX_SIZE=10000
GRAPH_CACHE_TTL=1800
GRAPH_STORAGE_DIR=./data/graphs

# Security Configuration
CORS_ORIGINS=["http://localhost:3000", "http://127.0.0.1:3000"]
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60

# Monitoring Configuration
METRICS_ENABLED=true
METRICS_EXPORT_INTERVAL=30
METRICS_RETENTION_DAYS=30

# File Upload Configuration
MAX_FILE_SIZE=10485760
ALLOWED_FILE_TYPES=["csv", "json", "xlsx"]
UPLOAD_DIR=./data/uploads

# Logging Configuration
LOG_FILE=./logs/finreflectkg.log
LOG_ROTATION=10 MB
LOG_RETENTION=7 days
```

### **2. Azure OpenAI Setup**

#### **Get Azure OpenAI Credentials**
1. Go to [Azure Portal](https://portal.azure.com/)
2. Create or navigate to your Azure OpenAI resource
3. Go to "Keys and Endpoint" section
4. Copy the API key and endpoint URL

#### **Environment Variables for Azure OpenAI**
```bash
AZURE_OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_API_VERSION=2024-02-15-preview
```

### **3. Financial Data API Keys**

#### **Alpha Vantage**
1. Go to [Alpha Vantage](https://www.alphavantage.co/support/#api-key)
2. Get your free API key
3. Set in `.env`:
```bash
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-key
```

#### **Quandl (Nasdaq Data Link)**
1. Go to [Nasdaq Data Link](https://data.nasdaq.com/)
2. Create account and get API key
3. Set in `.env`:
```bash
QUANDL_API_KEY=your-quandl-key
```

## 🗄️ **Database Setup**

### **1. SQLite (Default - No Setup Required)**
SQLite is used by default and requires no additional setup.

### **2. Neo4j (Recommended for Production)**

#### **Option A: Docker (Recommended)**
```bash
# Pull Neo4j image
docker pull neo4j:5.15

# Run Neo4j container
docker run \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/your-password \
  -e NEO4J_PLUGINS='["apoc"]' \
  -v neo4j_data:/data \
  -v neo4j_logs:/logs \
  -v neo4j_import:/var/lib/neo4j/import \
  -v neo4j_plugins:/plugins \
  neo4j:5.15

# Access Neo4j Browser at: http://localhost:7474
```

#### **Option B: Local Installation**
1. Download from [Neo4j Download Center](https://neo4j.com/download/)
2. Install and start the service
3. Set password and update `.env`

### **3. Redis (Optional - for Caching)**

#### **Docker Installation**
```bash
# Pull Redis image
docker pull redis:7-alpine

# Run Redis container
docker run \
  --name redis \
  -p 6379:6379 \
  -v redis_data:/data \
  redis:7-alpine redis-server --appendonly yes
```

#### **Local Installation**
- **macOS**: `brew install redis`
- **Ubuntu**: `sudo apt-get install redis-server`
- **Windows**: Download from [Redis for Windows](https://github.com/microsoftarchive/redis/releases)

## 📦 **Python Environment Setup**

### **1. Create Virtual Environment**
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### **2. Install Dependencies**
```bash
# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt
```

### **3. Verify Installation**
```bash
# Check Python version
python --version

# Check installed packages
pip list

# Run basic tests
python -m pytest tests/unit/ -v
```

## 🚀 **Application Setup**

### **1. Create Required Directories**
```bash
# Create data directories
mkdir -p data/graphs
mkdir -p data/uploads
mkdir -p logs
mkdir -p exports
mkdir -p cache
```

### **2. Initialize Database**
```bash
# Run database initialization
python -c "from src.utils.database import init_database; import asyncio; asyncio.run(init_database())"
```

### **3. Start the Application**
```bash
# Development mode
python run.py

# Or using uvicorn directly
uvicorn src.main:app --host 127.0.0.1 --port 8000 --reload
```

## 🧪 **Testing Setup**

### **1. Install Test Dependencies**
```bash
pip install pytest pytest-asyncio pytest-cov pytest-mock
pip install httpx  # For async testing
```

### **2. Run Tests**
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test categories
pytest tests/unit/ -v
pytest tests/integration/ -v
pytest tests/performance/ -v

# Run with markers
pytest -m "unit" -v
pytest -m "integration" -v
pytest -m "performance" -v
```

### **3. Test Configuration**
Create `tests/test_config.py`:
```python
import pytest
from src.utils.config import get_settings

@pytest.fixture
def test_settings():
    """Test configuration settings."""
    return get_settings()

def test_settings_loaded(test_settings):
    """Test that settings are loaded correctly."""
    assert test_settings.debug is not None
    assert test_settings.host is not None
    assert test_settings.port is not None
```

## 📊 **Monitoring and Metrics**

### **1. Enable Metrics Collection**
```bash
# Metrics are enabled by default
METRICS_ENABLED=true

# Access metrics dashboard
curl http://localhost:8000/metrics/dashboard

# Export metrics
curl http://localhost:8000/metrics/export/prometheus
curl http://localhost:8000/metrics/export/json
```

### **2. Prometheus Integration**
```yaml
# prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'finreflectkg'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/metrics/prometheus'
```

### **3. Grafana Dashboard**
Import the provided Grafana dashboard JSON for visualization.

## 🔒 **Security Configuration**

### **1. CORS Settings**
```bash
# Development
CORS_ORIGINS=["http://localhost:3000", "http://127.0.0.1:3000"]

# Production
CORS_ORIGINS=["https://yourdomain.com"]
```

### **2. Rate Limiting**
```bash
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60
```

### **3. API Key Management**
```bash
# Store API keys securely
# Never commit .env files to version control
# Use environment-specific .env files
```

## 🐳 **Docker Setup (Optional)**

### **1. Create Dockerfile**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "run.py"]
```

### **2. Create docker-compose.yml**
```yaml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/finreflectkg
    depends_on:
      - db
      - neo4j
      - redis

  db:
    image: postgres:15
    environment:
      POSTGRES_DB: finreflectkg
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  neo4j:
    image: neo4j:5.15
    environment:
      NEO4J_AUTH: neo4j/password
    ports:
      - "7474:7474"
      - "7687:7687"
    volumes:
      - neo4j_data:/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  neo4j_data:
  redis_data:
```

### **3. Run with Docker**
```bash
# Build and run
docker-compose up --build

# Run in background
docker-compose up -d

# Stop services
docker-compose down
```

## 🔍 **Troubleshooting**

### **Common Issues**

#### **1. Import Errors**
```bash
# Ensure you're in the project root
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"

# Or add to .env
PYTHONPATH=./src
```

#### **2. Database Connection Issues**
```bash
# Check Neo4j status
docker ps | grep neo4j

# Check Redis status
docker ps | grep redis

# Test connections
python -c "from src.utils.database import health_check; import asyncio; print(asyncio.run(health_check()))"
```

#### **3. Memory Issues**
```bash
# Increase memory limits
export PYTHONUNBUFFERED=1
export PYTHONDONTWRITEBYTECODE=1

# Monitor memory usage
python -c "from src.core.metrics import get_memory_tracker; tracker = get_memory_tracker(); print(tracker.take_snapshot('debug'))"
```

#### **4. API Key Issues**
```bash
# Verify API keys
python -c "from src.utils.config import get_settings; settings = get_settings(); print(f'Azure OpenAI: {bool(settings.azure_openai_api_key)}')"
```

## 📚 **Next Steps**

### **1. Verify Installation**
```bash
# Check application health
curl http://localhost:8000/health

# Check API documentation
open http://localhost:8000/docs
```

### **2. Run Sample Analysis**
```bash
# Create sample graph
python examples/create_sample_graph.py

# Run analysis
python examples/run_analysis.py
```

### **3. Explore Features**
- **Graph Builder**: Build knowledge graphs from data
- **Analytics**: Run graph analysis algorithms
- **Visualization**: Create interactive visualizations
- **LLM Integration**: Use Azure OpenAI for analysis
- **API**: Access via RESTful API endpoints

## 🆘 **Support**

### **Getting Help**
- **Documentation**: Check the `/docs` folder
- **API Docs**: Visit `/docs` endpoint
- **Issues**: Create GitHub issue
- **Discussions**: Use GitHub Discussions

### **Useful Commands**
```bash
# Check system status
python -c "from src.utils.database import health_check; import asyncio; print(asyncio.run(health_check()))"

# View metrics
python -c "from src.core.metrics import get_metrics_collector; print(get_metrics_collector().get_metrics())"

# Check configuration
python -c "from src.utils.config import get_settings; print(get_settings().dict())"
```

---

**🎉 Congratulations!** You've successfully set up FinReflectKG. The system is now ready for building, analyzing, and visualizing financial knowledge graphs with AI-powered insights.
