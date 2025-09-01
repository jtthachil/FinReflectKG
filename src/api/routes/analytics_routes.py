"""
Analytics routes for FinReflectKG API
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import networkx as nx

from src.models.graph import FinancialKnowledgeGraph
from src.analytics.graph_analyzer import GraphAnalyzer
from src.graph_builder.graph_manager import GraphManager

router = APIRouter()


@router.get("/{graph_id}/centrality")
async def get_centrality_analysis(
    graph_id: str,
    centrality_type: str = Query("betweenness", description="Type of centrality analysis")
):
    """Get centrality analysis for a graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        analyzer = GraphAnalyzer(graph)
        centrality = await analyzer.calculate_centrality(centrality_type)
        
        return {
            "graph_id": graph_id,
            "centrality_type": centrality_type,
            "centrality_scores": centrality
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/communities")
async def get_community_detection(
    graph_id: str,
    algorithm: str = Query("louvain", description="Community detection algorithm")
):
    """Get community detection analysis for a graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        analyzer = GraphAnalyzer(graph)
        communities = await analyzer.detect_communities(algorithm)
        
        return {
            "graph_id": graph_id,
            "algorithm": algorithm,
            "communities": communities
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/shortest-path")
async def get_shortest_path(
    graph_id: str,
    source_id: str = Query(..., description="Source node ID"),
    target_id: str = Query(..., description="Target node ID")
):
    """Get shortest path between two nodes"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        analyzer = GraphAnalyzer(graph)
        path = await analyzer.find_shortest_path(source_id, target_id)
        
        return {
            "graph_id": graph_id,
            "source_id": source_id,
            "target_id": target_id,
            "path": path
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/correlation")
async def get_correlation_analysis(
    graph_id: str,
    entity_ids: List[str] = Query(..., description="List of entity IDs to analyze"),
    time_period: int = Query(30, description="Time period in days for correlation analysis")
):
    """Get correlation analysis between entities"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        analyzer = GraphAnalyzer(graph)
        correlation_matrix = await analyzer.calculate_correlation(entity_ids, time_period)
        
        return {
            "graph_id": graph_id,
            "entity_ids": entity_ids,
            "time_period": time_period,
            "correlation_matrix": correlation_matrix
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/risk-analysis")
async def get_risk_analysis(graph_id: str):
    """Get risk analysis for a graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        analyzer = GraphAnalyzer(graph)
        risk_metrics = await analyzer.analyze_risk()
        
        return {
            "graph_id": graph_id,
            "risk_metrics": risk_metrics
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/network-metrics")
async def get_network_metrics(graph_id: str):
    """Get network metrics for a graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        analyzer = GraphAnalyzer(graph)
        metrics = await analyzer.calculate_network_metrics()
        
        return {
            "graph_id": graph_id,
            "network_metrics": metrics
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/influence-analysis")
async def get_influence_analysis(
    graph_id: str,
    node_id: Optional[str] = Query(None, description="Specific node ID to analyze")
):
    """Get influence analysis for nodes in a graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        analyzer = GraphAnalyzer(graph)
        
        if node_id:
            influence = await analyzer.analyze_node_influence(node_id)
            return {
                "graph_id": graph_id,
                "node_id": node_id,
                "influence_metrics": influence
            }
        else:
            top_influencers = await analyzer.get_top_influencers()
            return {
                "graph_id": graph_id,
                "top_influencers": top_influencers
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/temporal-analysis")
async def get_temporal_analysis(
    graph_id: str,
    start_date: datetime = Query(..., description="Start date for analysis"),
    end_date: datetime = Query(..., description="End date for analysis")
):
    """Get temporal analysis for a graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        analyzer = GraphAnalyzer(graph)
        temporal_data = await analyzer.analyze_temporal_patterns(start_date, end_date)
        
        return {
            "graph_id": graph_id,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "temporal_analysis": temporal_data
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/anomaly-detection")
async def get_anomaly_detection(
    graph_id: str,
    threshold: float = Query(0.95, description="Anomaly detection threshold")
):
    """Get anomaly detection for a graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        analyzer = GraphAnalyzer(graph)
        anomalies = await analyzer.detect_anomalies(threshold)
        
        return {
            "graph_id": graph_id,
            "threshold": threshold,
            "anomalies": anomalies
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/portfolio-analysis")
async def get_portfolio_analysis(
    graph_id: str,
    portfolio_weights: Dict[str, float] = Query(..., description="Portfolio weights by entity ID")
):
    """Get portfolio analysis for a graph"""
    try:
        graph_manager = GraphManager()
        graph = await graph_manager.get_graph(graph_id)
        if not graph:
            raise HTTPException(status_code=404, detail="Graph not found")
        
        analyzer = GraphAnalyzer(graph)
        portfolio_metrics = await analyzer.analyze_portfolio(portfolio_weights)
        
        return {
            "graph_id": graph_id,
            "portfolio_weights": portfolio_weights,
            "portfolio_metrics": portfolio_metrics
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
