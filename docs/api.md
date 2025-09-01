# FinReflectKG API Documentation

## Overview

The FinReflectKG API provides endpoints for building, managing, and analyzing financial knowledge graphs. The API is built using FastAPI and provides RESTful endpoints for all major operations.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication for basic operations. In production, you should implement proper authentication and authorization.

## API Endpoints

### Health Check

#### GET /health
Check the health status of the application.

**Response:**
```json
{
  "status": "healthy",
  "service": "FinReflectKG"
}
```

### Graph Operations

#### GET /api/v1/graph/
Get all available graphs.

**Response:**
```json
{
  "graphs": [
    {
      "id": "graph_id",
      "name": "Graph Name",
      "description": "Graph Description",
      "created_at": "2024-01-01T00:00:00",
      "updated_at": "2024-01-01T00:00:00",
      "node_count": 100,
      "edge_count": 500
    }
  ]
}
```

#### GET /api/v1/graph/{graph_id}
Get a specific graph by ID.

**Parameters:**
- `graph_id` (string): The unique identifier of the graph

**Response:**
```json
{
  "id": "graph_id",
  "name": "Graph Name",
  "description": "Graph Description",
  "nodes": [...],
  "edges": [...],
  "metadata": {},
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

#### POST /api/v1/graph/
Create a new graph.

**Request Body:**
```json
{
  "name": "New Graph",
  "description": "A new financial knowledge graph",
  "metadata": {}
}
```

**Response:**
```json
{
  "graph_id": "new_graph_id",
  "message": "Graph created successfully"
}
```

#### DELETE /api/v1/graph/{graph_id}
Delete a graph.

**Parameters:**
- `graph_id` (string): The unique identifier of the graph

**Response:**
```json
{
  "message": "Graph deleted successfully"
}
```

#### GET /api/v1/graph/{graph_id}/nodes
Get nodes from a graph.

**Parameters:**
- `graph_id` (string): The unique identifier of the graph
- `entity_type` (optional, string): Filter by entity type
- `limit` (optional, integer): Maximum number of nodes to return (default: 100)

**Response:**
```json
{
  "nodes": [
    {
      "id": "node_id",
      "entity": {
        "id": "entity_id",
        "type": "company",
        "name": "Company Name",
        "symbol": "SYMBOL"
      },
      "properties": {}
    }
  ]
}
```

#### POST /api/v1/graph/{graph_id}/nodes
Add a node to a graph.

**Parameters:**
- `graph_id` (string): The unique identifier of the graph

**Request Body:**
```json
{
  "id": "entity_id",
  "type": "company",
  "name": "Company Name",
  "symbol": "SYMBOL",
  "properties": {}
}
```

**Response:**
```json
{
  "node_id": "node_id",
  "message": "Node added successfully"
}
```

#### GET /api/v1/graph/{graph_id}/edges
Get edges from a graph.

**Parameters:**
- `graph_id` (string): The unique identifier of the graph
- `relationship_type` (optional, string): Filter by relationship type
- `limit` (optional, integer): Maximum number of edges to return (default: 100)

**Response:**
```json
{
  "edges": [
    {
      "id": "edge_id",
      "source_id": "source_node_id",
      "target_id": "target_node_id",
      "relationship": {
        "id": "rel_id",
        "source_id": "source_id",
        "target_id": "target_id",
        "relationship_type": "owns",
        "properties": {}
      }
    }
  ]
}
```

#### GET /api/v1/graph/{graph_id}/statistics
Get graph statistics.

**Parameters:**
- `graph_id` (string): The unique identifier of the graph

**Response:**
```json
{
  "total_nodes": 100,
  "total_edges": 500,
  "node_types": {
    "company": 50,
    "stock": 50
  },
  "edge_types": {
    "owns": 300,
    "trades": 200
  },
  "density": 0.1
}
```

### Analytics

#### GET /api/v1/analytics/{graph_id}/centrality
Calculate centrality measures for nodes in a graph.

**Parameters:**
- `graph_id` (string): The unique identifier of the graph
- `centrality_type` (string): Type of centrality (betweenness, closeness, eigenvector, degree, pagerank)

**Response:**
```json
{
  "graph_id": "graph_id",
  "centrality_type": "betweenness",
  "centrality_scores": {
    "node_id_1": 0.5,
    "node_id_2": 0.3
  }
}
```

#### GET /api/v1/analytics/{graph_id}/communities
Detect communities in a graph.

**Parameters:**
- `graph_id` (string): The unique identifier of the graph
- `algorithm` (string): Community detection algorithm (louvain, girvan_newman, label_propagation)

**Response:**
```json
{
  "graph_id": "graph_id",
  "algorithm": "louvain",
  "communities": {
    "0": ["node_id_1", "node_id_2"],
    "1": ["node_id_3", "node_id_4"]
  }
}
```

#### GET /api/v1/analytics/{graph_id}/shortest-path
Find shortest path between two nodes.

**Parameters:**
- `graph_id` (string): The unique identifier of the graph
- `source_id` (string): Source node ID
- `target_id` (string): Target node ID

**Response:**
```json
{
  "graph_id": "graph_id",
  "source_id": "source_id",
  "target_id": "target_id",
  "path": ["source_id", "intermediate_id", "target_id"]
}
```

#### GET /api/v1/analytics/{graph_id}/risk-analysis
Analyze risk metrics for a graph.

**Parameters:**
- `graph_id` (string): The unique identifier of the graph

**Response:**
```json
{
  "graph_id": "graph_id",
  "risk_metrics": {
    "network_density": 0.1,
    "average_clustering": 0.3,
    "concentration_risk": 0.2,
    "financial_risk": {
      "diversification_risk": 0.4,
      "sector_concentration_risk": 0.3
    }
  }
}
```

### Data Management

#### POST /api/v1/data/ingest/yfinance
Ingest data from YFinance.

**Parameters:**
- `symbols` (array): List of stock symbols to ingest
- `graph_id` (optional, string): Target graph ID (will create new if not provided)

**Response:**
```json
{
  "graph_id": "graph_id",
  "symbols": ["AAPL", "GOOGL"],
  "nodes_added": 4,
  "edges_added": 2,
  "message": "YFinance data ingested successfully"
}
```

#### POST /api/v1/data/ingest/csv
Ingest data from CSV file.

**Parameters:**
- `file` (file): CSV file to upload
- `graph_id` (optional, string): Target graph ID (will create new if not provided)
- `entity_type` (string): Type of entities in the CSV

**Response:**
```json
{
  "graph_id": "graph_id",
  "filename": "data.csv",
  "nodes_added": 10,
  "edges_added": 5,
  "message": "CSV data ingested successfully"
}
```

#### GET /api/v1/data/sources/health
Get health status of all data sources.

**Response:**
```json
{
  "yfinance": {
    "status": "healthy",
    "source": "YFinanceIngestion",
    "connected": true
  },
  "alpha_vantage": {
    "status": "healthy",
    "source": "AlphaVantageIngestion",
    "connected": true
  }
}
```

## Error Responses

All endpoints may return the following error responses:

### 404 Not Found
```json
{
  "detail": "Graph not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error message"
}
```

## Data Models

### FinancialEntity
```json
{
  "id": "string",
  "type": "company|stock|person|institution|...",
  "name": "string",
  "symbol": "string (optional)",
  "properties": {}
}
```

### GenericRelationship
```json
{
  "id": "string",
  "source_id": "string",
  "target_id": "string",
  "relationship_type": "owns|trades|employs|...",
  "properties": {},
  "weight": "number (optional)",
  "confidence": "number (optional)"
}
```

## Rate Limiting

The API implements rate limiting to prevent abuse. Limits are:
- 100 requests per minute per IP address
- 1000 requests per hour per IP address

## CORS

The API supports CORS for cross-origin requests. All origins are allowed in development mode.

## Examples

### Creating a Graph and Ingesting Data

1. Create a new graph:
```bash
curl -X POST "http://localhost:8000/api/v1/graph/" \
  -H "Content-Type: application/json" \
  -d '{"name": "Tech Companies", "description": "Technology companies graph"}'
```

2. Ingest YFinance data:
```bash
curl -X POST "http://localhost:8000/api/v1/data/ingest/yfinance?symbols=AAPL&symbols=GOOGL&symbols=MSFT"
```

3. Get graph statistics:
```bash
curl "http://localhost:8000/api/v1/graph/{graph_id}/statistics"
```

4. Analyze centrality:
```bash
curl "http://localhost:8000/api/v1/analytics/{graph_id}/centrality?centrality_type=betweenness"
```

## SDK and Client Libraries

The API is compatible with standard HTTP clients. You can use any programming language to interact with the API.

### Python Example
```python
import requests

# Create a graph
response = requests.post("http://localhost:8000/api/v1/graph/", json={
    "name": "My Graph",
    "description": "A test graph"
})
graph_id = response.json()["graph_id"]

# Ingest data
requests.post(f"http://localhost:8000/api/v1/data/ingest/yfinance", params={
    "symbols": ["AAPL", "GOOGL"],
    "graph_id": graph_id
})

# Get analytics
analytics = requests.get(f"http://localhost:8000/api/v1/analytics/{graph_id}/centrality", params={
    "centrality_type": "betweenness"
})
```

### JavaScript Example
```javascript
// Create a graph
const response = await fetch("http://localhost:8000/api/v1/graph/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
        name: "My Graph",
        description: "A test graph"
    })
});
const { graph_id } = await response.json();

// Ingest data
await fetch(`http://localhost:8000/api/v1/data/ingest/yfinance?symbols=AAPL&symbols=GOOGL&graph_id=${graph_id}`, {
    method: "POST"
});

// Get analytics
const analytics = await fetch(`http://localhost:8000/api/v1/analytics/${graph_id}/centrality?centrality_type=betweenness`);
```
