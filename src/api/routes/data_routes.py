"""
Data routes for FinReflectKG API
"""

from fastapi import APIRouter, HTTPException, Query, UploadFile, File
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

from src.data_ingestion.yfinance_ingestion import YFinanceIngestion
from src.data_ingestion.alpha_vantage_ingestion import AlphaVantageIngestion
from src.data_ingestion.csv_ingestion import CSVIngestion
from src.graph_builder.graph_manager import GraphManager
from src.models.graph import FinancialKnowledgeGraph

router = APIRouter()


@router.post("/ingest/yfinance")
async def ingest_yfinance_data(
    symbols: List[str] = Query(..., description="List of stock symbols to ingest"),
    graph_id: Optional[str] = Query(None, description="Target graph ID (will create new if not provided)")
):
    """Ingest data from YFinance"""
    try:
        # Create or get graph
        graph_manager = GraphManager()
        if graph_id:
            graph = await graph_manager.get_graph(graph_id)
            if not graph:
                raise HTTPException(status_code=404, detail="Graph not found")
        else:
            graph_id = str(uuid.uuid4())
            graph = FinancialKnowledgeGraph(
                id=graph_id,
                name=f"YFinance Graph - {datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
                description=f"Graph created from YFinance data for symbols: {', '.join(symbols)}"
            )
        
        # Configure YFinance ingestion
        config = {"symbols": symbols}
        yf_ingestion = YFinanceIngestion(config)
        
        # Ingest data
        graph = await yf_ingestion.ingest_to_graph(graph, {"symbols": symbols})
        
        # Save graph
        await graph_manager.save_graph(graph)
        
        return {
            "graph_id": graph_id,
            "symbols": symbols,
            "nodes_added": len(graph.nodes),
            "edges_added": len(graph.edges),
            "message": "YFinance data ingested successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest/alpha-vantage")
async def ingest_alpha_vantage_data(
    symbols: List[str] = Query(..., description="List of stock symbols to ingest"),
    graph_id: Optional[str] = Query(None, description="Target graph ID (will create new if not provided)")
):
    """Ingest data from Alpha Vantage"""
    try:
        # Create or get graph
        graph_manager = GraphManager()
        if graph_id:
            graph = await graph_manager.get_graph(graph_id)
            if not graph:
                raise HTTPException(status_code=404, detail="Graph not found")
        else:
            graph_id = str(uuid.uuid4())
            graph = FinancialKnowledgeGraph(
                id=graph_id,
                name=f"Alpha Vantage Graph - {datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
                description=f"Graph created from Alpha Vantage data for symbols: {', '.join(symbols)}"
            )
        
        # Configure Alpha Vantage ingestion
        config = {"symbols": symbols}
        av_ingestion = AlphaVantageIngestion(config)
        
        # Ingest data
        graph = await av_ingestion.ingest_to_graph(graph, {"symbols": symbols})
        
        # Save graph
        await graph_manager.save_graph(graph)
        
        return {
            "graph_id": graph_id,
            "symbols": symbols,
            "nodes_added": len(graph.nodes),
            "edges_added": len(graph.edges),
            "message": "Alpha Vantage data ingested successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest/csv")
async def ingest_csv_data(
    file: UploadFile = File(..., description="CSV file to ingest"),
    graph_id: Optional[str] = Query(None, description="Target graph ID (will create new if not provided)"),
    entity_type: str = Query("company", description="Type of entities in the CSV")
):
    """Ingest data from CSV file"""
    try:
        # Create or get graph
        graph_manager = GraphManager()
        if graph_id:
            graph = await graph_manager.get_graph(graph_id)
            if not graph:
                raise HTTPException(status_code=404, detail="Graph not found")
        else:
            graph_id = str(uuid.uuid4())
            graph = FinancialKnowledgeGraph(
                id=graph_id,
                name=f"CSV Graph - {datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
                description=f"Graph created from CSV file: {file.filename}"
            )
        
        # Save uploaded file temporarily
        file_path = f"temp_{file.filename}"
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Configure CSV ingestion
        config = {"file_path": file_path, "entity_type": entity_type}
        csv_ingestion = CSVIngestion(config)
        
        # Ingest data
        graph = await csv_ingestion.ingest_to_graph(graph)
        
        # Save graph
        await graph_manager.save_graph(graph)
        
        # Clean up temporary file
        import os
        os.remove(file_path)
        
        return {
            "graph_id": graph_id,
            "filename": file.filename,
            "nodes_added": len(graph.nodes),
            "edges_added": len(graph.edges),
            "message": "CSV data ingested successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sources/health")
async def get_data_sources_health():
    """Get health status of all data sources"""
    try:
        health_status = {}
        
        # Check YFinance
        yf_config = {}
        yf_ingestion = YFinanceIngestion(yf_config)
        health_status["yfinance"] = await yf_ingestion.health_check()
        
        # Check Alpha Vantage
        av_config = {}
        av_ingestion = AlphaVantageIngestion(av_config)
        health_status["alpha_vantage"] = await av_ingestion.health_check()
        
        return health_status
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sources/yfinance/search")
async def search_yfinance_symbols(query: str = Query(..., description="Search query")):
    """Search for symbols in YFinance"""
    try:
        yf_config = {}
        yf_ingestion = YFinanceIngestion(yf_config)
        results = await yf_ingestion.search_symbols(query)
        
        return {
            "query": query,
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sources/yfinance/market-data")
async def get_yfinance_market_data(
    symbols: List[str] = Query(..., description="List of stock symbols")
):
    """Get current market data from YFinance"""
    try:
        yf_config = {}
        yf_ingestion = YFinanceIngestion(yf_config)
        market_data = await yf_ingestion.get_market_data(symbols)
        
        return {
            "symbols": symbols,
            "market_data": market_data,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sources/yfinance/historical")
async def get_yfinance_historical_data(
    symbol: str = Query(..., description="Stock symbol"),
    start_date: datetime = Query(..., description="Start date"),
    end_date: datetime = Query(..., description="End date")
):
    """Get historical data from YFinance"""
    try:
        yf_config = {}
        yf_ingestion = YFinanceIngestion(yf_config)
        historical_data = await yf_ingestion.get_historical_data(symbol, start_date, end_date)
        
        return {
            "symbol": symbol,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "data_points": len(historical_data),
            "data": historical_data.to_dict('records') if not historical_data.empty else []
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/merge")
async def merge_graphs(
    graph_ids: List[str] = Query(..., description="List of graph IDs to merge"),
    new_graph_name: Optional[str] = Query(None, description="Name for the merged graph")
):
    """Merge multiple graphs into one"""
    try:
        graph_manager = GraphManager()
        
        # Get all graphs
        graphs = []
        for graph_id in graph_ids:
            graph = await graph_manager.get_graph(graph_id)
            if not graph:
                raise HTTPException(status_code=404, detail=f"Graph {graph_id} not found")
            graphs.append(graph)
        
        # Create merged graph
        merged_graph_id = str(uuid.uuid4())
        merged_graph = FinancialKnowledgeGraph(
            id=merged_graph_id,
            name=new_graph_name or f"Merged Graph - {datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            description=f"Merged from graphs: {', '.join(graph_ids)}"
        )
        
        # Merge nodes and edges
        for graph in graphs:
            for node in graph.nodes:
                merged_graph.add_node(node.entity, node.properties)
            for edge in graph.edges:
                merged_graph.add_edge(
                    edge.source_id,
                    edge.target_id,
                    edge.relationship,
                    edge.properties
                )
        
        # Save merged graph
        await graph_manager.save_graph(merged_graph)
        
        return {
            "merged_graph_id": merged_graph_id,
            "source_graph_ids": graph_ids,
            "total_nodes": len(merged_graph.nodes),
            "total_edges": len(merged_graph.edges),
            "message": "Graphs merged successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export/{graph_id}")
async def export_graph_data(
    graph_id: str,
    format: str = Query("json", description="Export format (json, csv, neo4j)")
):
    """Export graph data in various formats"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        if format.lower() == "json":
            return {
                "graph_id": graph_id,
                "format": format,
                "data": graph.dict()
            }
        elif format.lower() == "csv":
            # Export nodes and edges as CSV
            import pandas as pd
            import io
            
            # Nodes CSV
            nodes_data = []
            for node in graph.nodes:
                nodes_data.append({
                    "id": node.id,
                    "type": node.entity.type.value,
                    "name": node.entity.name,
                    "symbol": node.entity.symbol,
                    **node.properties
                })
            
            nodes_df = pd.DataFrame(nodes_data)
            nodes_buffer = io.StringIO()
            nodes_df.to_csv(nodes_buffer, index=False)
            
            # Edges CSV
            edges_data = []
            for edge in graph.edges:
                edges_data.append({
                    "source_id": edge.source_id,
                    "target_id": edge.target_id,
                    "relationship_type": edge.relationship.relationship_type.value,
                    **edge.relationship.properties
                })
            
            edges_df = pd.DataFrame(edges_data)
            edges_buffer = io.StringIO()
            edges_df.to_csv(edges_buffer, index=False)
            
            return {
                "graph_id": graph_id,
                "format": format,
                "nodes_csv": nodes_buffer.getvalue(),
                "edges_csv": edges_buffer.getvalue()
            }
        else:
            raise HTTPException(status_code=400, detail="Unsupported export format")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
