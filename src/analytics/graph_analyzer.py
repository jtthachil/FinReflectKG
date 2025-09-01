"""
Graph analyzer for financial knowledge graphs
"""

import networkx as nx
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from loguru import logger
import asyncio

from src.models.graph import FinancialKnowledgeGraph
from src.models.entities import EntityType
from src.models.relationships import RelationshipType


class GraphAnalyzer:
    """Analyzer for financial knowledge graphs"""
    
    def __init__(self, graph: FinancialKnowledgeGraph):
        self.graph = graph
        self.nx_graph = graph.to_networkx()
    
    async def calculate_centrality(self, centrality_type: str = "betweenness") -> Dict[str, float]:
        """Calculate centrality measures for nodes"""
        try:
            centrality_scores = {}
            
            if centrality_type == "betweenness":
                scores = nx.betweenness_centrality(self.nx_graph)
            elif centrality_type == "closeness":
                scores = nx.closeness_centrality(self.nx_graph)
            elif centrality_type == "eigenvector":
                scores = nx.eigenvector_centrality_numpy(self.nx_graph)
            elif centrality_type == "degree":
                scores = nx.degree_centrality(self.nx_graph)
            elif centrality_type == "pagerank":
                scores = nx.pagerank(self.nx_graph)
            else:
                raise ValueError(f"Unsupported centrality type: {centrality_type}")
            
            # Convert to node ID -> score mapping
            for node_id, score in scores.items():
                centrality_scores[node_id] = float(score)
            
            return centrality_scores
            
        except Exception as e:
            logger.error(f"Error calculating centrality: {e}")
            return {}
    
    async def detect_communities(self, algorithm: str = "louvain") -> Dict[str, List[str]]:
        """Detect communities in the graph"""
        try:
            communities = {}
            
            if algorithm == "louvain":
                from community import best_partition
                partition = best_partition(self.nx_graph)
                
                # Group nodes by community
                for node, community_id in partition.items():
                    if community_id not in communities:
                        communities[community_id] = []
                    communities[community_id].append(node)
            
            elif algorithm == "girvan_newman":
                # Use Girvan-Newman algorithm
                comp = nx.community.girvan_newman(self.nx_graph)
                communities_list = list(next(comp))
                
                for i, community in enumerate(communities_list):
                    communities[i] = list(community)
            
            elif algorithm == "label_propagation":
                # Use label propagation
                communities_list = list(nx.community.label_propagation_communities(self.nx_graph))
                
                for i, community in enumerate(communities_list):
                    communities[i] = list(community)
            
            else:
                raise ValueError(f"Unsupported community detection algorithm: {algorithm}")
            
            return communities
            
        except Exception as e:
            logger.error(f"Error detecting communities: {e}")
            return {}
    
    async def find_shortest_path(self, source_id: str, target_id: str) -> Optional[List[str]]:
        """Find shortest path between two nodes"""
        try:
            if source_id not in self.nx_graph or target_id not in self.nx_graph:
                return None
            
            path = nx.shortest_path(self.nx_graph, source_id, target_id)
            return path
            
        except nx.NetworkXNoPath:
            logger.warning(f"No path found between {source_id} and {target_id}")
            return None
        except Exception as e:
            logger.error(f"Error finding shortest path: {e}")
            return None
    
    async def calculate_correlation(self, entity_ids: List[str], time_period: int = 30) -> Dict[str, Dict[str, float]]:
        """Calculate correlation matrix between entities"""
        try:
            # This is a simplified implementation
            # In a real scenario, you would fetch historical price data
            correlation_matrix = {}
            
            for i, entity_id1 in enumerate(entity_ids):
                correlation_matrix[entity_id1] = {}
                for j, entity_id2 in enumerate(entity_ids):
                    if i == j:
                        correlation_matrix[entity_id1][entity_id2] = 1.0
                    else:
                        # Simulate correlation based on graph structure
                        correlation = self._calculate_structural_correlation(entity_id1, entity_id2)
                        correlation_matrix[entity_id1][entity_id2] = correlation
            
            return correlation_matrix
            
        except Exception as e:
            logger.error(f"Error calculating correlation: {e}")
            return {}
    
    def _calculate_structural_correlation(self, entity_id1: str, entity_id2: str) -> float:
        """Calculate structural correlation based on graph topology"""
        try:
            if entity_id1 not in self.nx_graph or entity_id2 not in self.nx_graph:
                return 0.0
            
            # Calculate structural similarity
            neighbors1 = set(self.nx_graph.neighbors(entity_id1))
            neighbors2 = set(self.nx_graph.neighbors(entity_id2))
            
            if not neighbors1 and not neighbors2:
                return 0.0
            
            # Jaccard similarity
            intersection = len(neighbors1.intersection(neighbors2))
            union = len(neighbors1.union(neighbors2))
            
            if union == 0:
                return 0.0
            
            return intersection / union
            
        except Exception as e:
            logger.error(f"Error calculating structural correlation: {e}")
            return 0.0
    
    async def analyze_risk(self) -> Dict[str, Any]:
        """Analyze risk metrics for the graph"""
        try:
            risk_metrics = {}
            
            # Network risk metrics
            risk_metrics["network_density"] = nx.density(self.nx_graph)
            risk_metrics["average_clustering"] = nx.average_clustering(self.nx_graph)
            risk_metrics["average_shortest_path"] = nx.average_shortest_path_length(self.nx_graph) if nx.is_connected(self.nx_graph) else float('inf')
            
            # Concentration risk
            degree_centrality = nx.degree_centrality(self.nx_graph)
            risk_metrics["concentration_risk"] = np.std(list(degree_centrality.values()))
            
            # Connectivity risk
            risk_metrics["connectivity_risk"] = 1 - (len(list(nx.connected_components(self.nx_graph))) / len(self.nx_graph.nodes))
            
            # Financial risk indicators
            risk_metrics["financial_risk"] = self._calculate_financial_risk()
            
            return risk_metrics
            
        except Exception as e:
            logger.error(f"Error analyzing risk: {e}")
            return {}
    
    def _calculate_financial_risk(self) -> Dict[str, float]:
        """Calculate financial risk indicators"""
        try:
            financial_risk = {}
            
            # Count different entity types
            entity_types = {}
            for node in self.graph.nodes:
                entity_type = node.entity.type.value
                entity_types[entity_type] = entity_types.get(entity_type, 0) + 1
            
            # Diversification risk
            total_entities = sum(entity_types.values())
            if total_entities > 0:
                financial_risk["diversification_risk"] = 1 - (max(entity_types.values()) / total_entities)
            else:
                financial_risk["diversification_risk"] = 1.0
            
            # Sector concentration risk
            sectors = {}
            for node in self.graph.nodes:
                if hasattr(node.entity, 'sector') and node.entity.sector:
                    sectors[node.entity.sector] = sectors.get(node.entity.sector, 0) + 1
            
            if sectors:
                financial_risk["sector_concentration_risk"] = 1 - (max(sectors.values()) / sum(sectors.values()))
            else:
                financial_risk["sector_concentration_risk"] = 1.0
            
            return financial_risk
            
        except Exception as e:
            logger.error(f"Error calculating financial risk: {e}")
            return {}
    
    async def calculate_network_metrics(self) -> Dict[str, Any]:
        """Calculate comprehensive network metrics"""
        try:
            metrics = {}
            
            # Basic metrics
            metrics["node_count"] = self.nx_graph.number_of_nodes()
            metrics["edge_count"] = self.nx_graph.number_of_edges()
            metrics["density"] = nx.density(self.nx_graph)
            
            # Connectivity metrics
            metrics["connected_components"] = nx.number_connected_components(self.nx_graph)
            metrics["is_connected"] = nx.is_connected(self.nx_graph)
            
            # Centrality metrics
            metrics["average_degree"] = sum(dict(self.nx_graph.degree()).values()) / len(self.nx_graph.nodes)
            metrics["average_clustering"] = nx.average_clustering(self.nx_graph)
            
            # Path metrics
            if nx.is_connected(self.nx_graph):
                metrics["average_shortest_path"] = nx.average_shortest_path_length(self.nx_graph)
                metrics["diameter"] = nx.diameter(self.nx_graph)
            else:
                metrics["average_shortest_path"] = float('inf')
                metrics["diameter"] = float('inf')
            
            # Entity type distribution
            entity_type_counts = {}
            for node in self.graph.nodes:
                entity_type = node.entity.type.value
                entity_type_counts[entity_type] = entity_type_counts.get(entity_type, 0) + 1
            
            metrics["entity_type_distribution"] = entity_type_counts
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error calculating network metrics: {e}")
            return {}
    
    async def analyze_node_influence(self, node_id: str) -> Dict[str, Any]:
        """Analyze influence of a specific node"""
        try:
            if node_id not in self.nx_graph:
                return {}
            
            influence_metrics = {}
            
            # Degree centrality
            influence_metrics["degree_centrality"] = nx.degree_centrality(self.nx_graph)[node_id]
            
            # Betweenness centrality
            influence_metrics["betweenness_centrality"] = nx.betweenness_centrality(self.nx_graph)[node_id]
            
            # Closeness centrality
            influence_metrics["closeness_centrality"] = nx.closeness_centrality(self.nx_graph)[node_id]
            
            # PageRank
            influence_metrics["pagerank"] = nx.pagerank(self.nx_graph)[node_id]
            
            # Neighbor analysis
            neighbors = list(self.nx_graph.neighbors(node_id))
            influence_metrics["neighbor_count"] = len(neighbors)
            
            # Second-order neighbors
            second_order_neighbors = set()
            for neighbor in neighbors:
                second_order_neighbors.update(self.nx_graph.neighbors(neighbor))
            influence_metrics["second_order_neighbor_count"] = len(second_order_neighbors)
            
            return influence_metrics
            
        except Exception as e:
            logger.error(f"Error analyzing node influence: {e}")
            return {}
    
    async def get_top_influencers(self, top_k: int = 10) -> List[Dict[str, Any]]:
        """Get top influential nodes in the graph"""
        try:
            # Calculate multiple centrality measures
            degree_centrality = nx.degree_centrality(self.nx_graph)
            betweenness_centrality = nx.betweenness_centrality(self.nx_graph)
            pagerank = nx.pagerank(self.nx_graph)
            
            # Combine scores
            influencer_scores = []
            for node_id in self.nx_graph.nodes():
                combined_score = (
                    degree_centrality[node_id] * 0.3 +
                    betweenness_centrality[node_id] * 0.4 +
                    pagerank[node_id] * 0.3
                )
                
                # Get node entity info
                node = self.graph.get_node(node_id)
                if node:
                    influencer_scores.append({
                        "node_id": node_id,
                        "name": node.entity.name,
                        "type": node.entity.type.value,
                        "symbol": node.entity.symbol,
                        "combined_score": combined_score,
                        "degree_centrality": degree_centrality[node_id],
                        "betweenness_centrality": betweenness_centrality[node_id],
                        "pagerank": pagerank[node_id]
                    })
            
            # Sort by combined score and return top k
            influencer_scores.sort(key=lambda x: x["combined_score"], reverse=True)
            return influencer_scores[:top_k]
            
        except Exception as e:
            logger.error(f"Error getting top influencers: {e}")
            return []
    
    async def analyze_temporal_patterns(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Analyze temporal patterns in the graph"""
        try:
            # This is a simplified implementation
            # In a real scenario, you would analyze how the graph evolves over time
            
            temporal_data = {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "analysis_period_days": (end_date - start_date).days,
                "graph_snapshot": {
                    "node_count": self.nx_graph.number_of_nodes(),
                    "edge_count": self.nx_graph.number_of_edges(),
                    "density": nx.density(self.nx_graph)
                }
            }
            
            return temporal_data
            
        except Exception as e:
            logger.error(f"Error analyzing temporal patterns: {e}")
            return {}
    
    async def detect_anomalies(self, threshold: float = 0.95) -> List[Dict[str, Any]]:
        """Detect anomalies in the graph"""
        try:
            anomalies = []
            
            # Detect nodes with unusual degree
            degrees = dict(self.nx_graph.degree())
            degree_values = list(degrees.values())
            
            if degree_values:
                mean_degree = np.mean(degree_values)
                std_degree = np.std(degree_values)
                
                for node_id, degree in degrees.items():
                    z_score = abs((degree - mean_degree) / std_degree) if std_degree > 0 else 0
                    
                    if z_score > threshold:
                        node = self.graph.get_node(node_id)
                        if node:
                            anomalies.append({
                                "node_id": node_id,
                                "name": node.entity.name,
                                "type": node.entity.type.value,
                                "anomaly_type": "unusual_degree",
                                "degree": degree,
                                "z_score": z_score,
                                "threshold": threshold
                            })
            
            return anomalies
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {e}")
            return []
    
    async def analyze_portfolio(self, portfolio_weights: Dict[str, float]) -> Dict[str, Any]:
        """Analyze portfolio based on graph structure"""
        try:
            portfolio_metrics = {}
            
            # Validate portfolio weights
            total_weight = sum(portfolio_weights.values())
            if abs(total_weight - 1.0) > 0.01:
                logger.warning(f"Portfolio weights sum to {total_weight}, not 1.0")
            
            # Calculate portfolio concentration
            portfolio_metrics["concentration"] = sum(weight ** 2 for weight in portfolio_weights.values())
            
            # Calculate portfolio connectivity
            portfolio_nodes = set(portfolio_weights.keys())
            portfolio_subgraph = self.nx_graph.subgraph(portfolio_nodes)
            
            if len(portfolio_nodes) > 1:
                portfolio_metrics["connectivity"] = portfolio_subgraph.number_of_edges() / (len(portfolio_nodes) * (len(portfolio_nodes) - 1) / 2)
            else:
                portfolio_metrics["connectivity"] = 0.0
            
            # Calculate risk metrics
            portfolio_metrics["risk_metrics"] = self._calculate_portfolio_risk(portfolio_weights)
            
            return portfolio_metrics
            
        except Exception as e:
            logger.error(f"Error analyzing portfolio: {e}")
            return {}
    
    def _calculate_portfolio_risk(self, portfolio_weights: Dict[str, float]) -> Dict[str, float]:
        """Calculate portfolio risk metrics"""
        try:
            risk_metrics = {}
            
            # Entity type diversification
            entity_types = {}
            for node_id, weight in portfolio_weights.items():
                node = self.graph.get_node(node_id)
                if node:
                    entity_type = node.entity.type.value
                    entity_types[entity_type] = entity_types.get(entity_type, 0) + weight
            
            # Herfindahl index for entity type concentration
            risk_metrics["entity_type_concentration"] = sum(weight ** 2 for weight in entity_types.values())
            
            # Sector diversification (if available)
            sectors = {}
            for node_id, weight in portfolio_weights.items():
                node = self.graph.get_node(node_id)
                if node and hasattr(node.entity, 'sector') and node.entity.sector:
                    sectors[node.entity.sector] = sectors.get(node.entity.sector, 0) + weight
            
            if sectors:
                risk_metrics["sector_concentration"] = sum(weight ** 2 for weight in sectors.values())
            else:
                risk_metrics["sector_concentration"] = 1.0
            
            return risk_metrics
            
        except Exception as e:
            logger.error(f"Error calculating portfolio risk: {e}")
            return {}
