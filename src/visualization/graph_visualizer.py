"""
Graph visualizer for financial knowledge graphs
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import networkx as nx
import pandas as pd
from typing import Dict, List, Any, Optional
import json
from loguru import logger

from src.models.graph import FinancialKnowledgeGraph
from src.models.entities import EntityType


class GraphVisualizer:
    """Visualizer for financial knowledge graphs"""
    
    def __init__(self, graph: FinancialKnowledgeGraph):
        self.graph = graph
        self.nx_graph = graph.to_networkx()
    
    def create_network_visualization(self, layout: str = "spring") -> go.Figure:
        """Create an interactive network visualization"""
        try:
            # Get node positions
            if layout == "spring":
                pos = nx.spring_layout(self.nx_graph)
            elif layout == "circular":
                pos = nx.circular_layout(self.nx_graph)
            elif layout == "kamada_kawai":
                pos = nx.kamada_kawai_layout(self.nx_graph)
            else:
                pos = nx.spring_layout(self.nx_graph)
            
            # Prepare node data
            node_x = []
            node_y = []
            node_text = []
            node_colors = []
            node_sizes = []
            
            for node_id in self.nx_graph.nodes():
                x, y = pos[node_id]
                node_x.append(x)
                node_y.append(y)
                
                # Get node info
                node = self.graph.get_node(node_id)
                if node:
                    node_text.append(f"{node.entity.name}<br>Type: {node.entity.type.value}<br>ID: {node_id}")
                    node_colors.append(self._get_entity_color(node.entity.type))
                    node_sizes.append(self._get_node_size(node_id))
                else:
                    node_text.append(f"Unknown Node<br>ID: {node_id}")
                    node_colors.append("gray")
                    node_sizes.append(10)
            
            # Prepare edge data
            edge_x = []
            edge_y = []
            edge_text = []
            
            for edge in self.graph.edges:
                if edge.source_id in pos and edge.target_id in pos:
                    x0, y0 = pos[edge.source_id]
                    x1, y1 = pos[edge.target_id]
                    edge_x.extend([x0, x1, None])
                    edge_y.extend([y0, y1, None])
                    edge_text.append(f"Type: {edge.relationship.relationship_type.value}")
            
            # Create the figure
            fig = go.Figure()
            
            # Add edges
            fig.add_trace(go.Scatter(
                x=edge_x, y=edge_y,
                line=dict(width=0.5, color='gray'),
                hoverinfo='none',
                mode='lines',
                showlegend=False
            ))
            
            # Add nodes
            fig.add_trace(go.Scatter(
                x=node_x, y=node_y,
                mode='markers+text',
                hoverinfo='text',
                text=node_text,
                textposition="top center",
                marker=dict(
                    size=node_sizes,
                    color=node_colors,
                    line=dict(width=2, color='white'),
                    opacity=0.8
                ),
                showlegend=False
            ))
            
            # Update layout
            fig.update_layout(
                title=f"Financial Knowledge Graph: {self.graph.name}",
                showlegend=False,
                hovermode='closest',
                margin=dict(b=20, l=5, r=5, t=40),
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                plot_bgcolor='white'
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating network visualization: {e}")
            return go.Figure()
    
    def create_centrality_plot(self, centrality_scores: Dict[str, float]) -> go.Figure:
        """Create a centrality distribution plot"""
        try:
            # Prepare data
            nodes = list(centrality_scores.keys())
            scores = list(centrality_scores.values())
            
            # Get node names
            node_names = []
            for node_id in nodes:
                node = self.graph.get_node(node_id)
                if node:
                    node_names.append(node.entity.name)
                else:
                    node_names.append(node_id)
            
            # Create bar plot
            fig = go.Figure(data=[
                go.Bar(
                    x=node_names,
                    y=scores,
                    marker_color='lightblue',
                    text=[f'{score:.3f}' for score in scores],
                    textposition='auto'
                )
            ])
            
            fig.update_layout(
                title="Centrality Scores",
                xaxis_title="Nodes",
                yaxis_title="Centrality Score",
                xaxis_tickangle=-45,
                height=500
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating centrality plot: {e}")
            return go.Figure()
    
    def create_entity_type_distribution(self) -> go.Figure:
        """Create entity type distribution pie chart"""
        try:
            # Count entity types
            entity_counts = {}
            for node in self.graph.nodes:
                entity_type = node.entity.type.value
                entity_counts[entity_type] = entity_counts.get(entity_type, 0) + 1
            
            # Create pie chart
            fig = go.Figure(data=[
                go.Pie(
                    labels=list(entity_counts.keys()),
                    values=list(entity_counts.values()),
                    hole=0.3
                )
            ])
            
            fig.update_layout(
                title="Entity Type Distribution",
                height=500
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating entity type distribution: {e}")
            return go.Figure()
    
    def create_relationship_type_distribution(self) -> go.Figure:
        """Create relationship type distribution bar chart"""
        try:
            # Count relationship types
            rel_counts = {}
            for edge in self.graph.edges:
                rel_type = edge.relationship.relationship_type.value
                rel_counts[rel_type] = rel_counts.get(rel_type, 0) + 1
            
            # Create bar chart
            fig = go.Figure(data=[
                go.Bar(
                    x=list(rel_counts.keys()),
                    y=list(rel_counts.values()),
                    marker_color='lightgreen'
                )
            ])
            
            fig.update_layout(
                title="Relationship Type Distribution",
                xaxis_title="Relationship Type",
                yaxis_title="Count",
                height=500
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating relationship type distribution: {e}")
            return go.Figure()
    
    def create_degree_distribution(self) -> go.Figure:
        """Create degree distribution histogram"""
        try:
            # Calculate degrees
            degrees = dict(self.nx_graph.degree())
            degree_values = list(degrees.values())
            
            # Create histogram
            fig = go.Figure(data=[
                go.Histogram(
                    x=degree_values,
                    nbinsx=20,
                    marker_color='lightcoral'
                )
            ])
            
            fig.update_layout(
                title="Degree Distribution",
                xaxis_title="Degree",
                yaxis_title="Frequency",
                height=500
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating degree distribution: {e}")
            return go.Figure()
    
    def create_dashboard(self) -> go.Figure:
        """Create a comprehensive dashboard"""
        try:
            # Create subplots
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=(
                    "Network Visualization",
                    "Entity Type Distribution",
                    "Relationship Type Distribution",
                    "Degree Distribution"
                ),
                specs=[
                    [{"type": "scatter"}, {"type": "pie"}],
                    [{"type": "bar"}, {"type": "histogram"}]
                ]
            )
            
            # Add network visualization
            network_fig = self.create_network_visualization()
            for trace in network_fig.data:
                fig.add_trace(trace, row=1, col=1)
            
            # Add entity type distribution
            entity_fig = self.create_entity_type_distribution()
            for trace in entity_fig.data:
                fig.add_trace(trace, row=1, col=2)
            
            # Add relationship type distribution
            rel_fig = self.create_relationship_type_distribution()
            for trace in rel_fig.data:
                fig.add_trace(trace, row=2, col=1)
            
            # Add degree distribution
            degree_fig = self.create_degree_distribution()
            for trace in degree_fig.data:
                fig.add_trace(trace, row=2, col=2)
            
            # Update layout
            fig.update_layout(
                title=f"FinReflectKG Dashboard - {self.graph.name}",
                height=1000,
                showlegend=False
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating dashboard: {e}")
            return go.Figure()
    
    def export_to_html(self, filename: str = "graph_visualization.html"):
        """Export visualization to HTML file"""
        try:
            fig = self.create_dashboard()
            fig.write_html(filename)
            logger.info(f"Visualization exported to {filename}")
        except Exception as e:
            logger.error(f"Error exporting to HTML: {e}")
    
    def export_to_json(self, filename: str = "graph_data.json"):
        """Export graph data to JSON for external visualization tools"""
        try:
            # Prepare data for export
            export_data = {
                "graph_info": {
                    "id": self.graph.id,
                    "name": self.graph.name,
                    "description": self.graph.description,
                    "node_count": len(self.graph.nodes),
                    "edge_count": len(self.graph.edges)
                },
                "nodes": [],
                "edges": []
            }
            
            # Add nodes
            for node in self.graph.nodes:
                export_data["nodes"].append({
                    "id": node.id,
                    "name": node.entity.name,
                    "type": node.entity.type.value,
                    "symbol": node.entity.symbol,
                    "properties": node.properties
                })
            
            # Add edges
            for edge in self.graph.edges:
                export_data["edges"].append({
                    "id": edge.id,
                    "source": edge.source_id,
                    "target": edge.target_id,
                    "type": edge.relationship.relationship_type.value,
                    "properties": edge.relationship.properties
                })
            
            # Write to file
            with open(filename, 'w') as f:
                json.dump(export_data, f, indent=2, default=str)
            
            logger.info(f"Graph data exported to {filename}")
            
        except Exception as e:
            logger.error(f"Error exporting to JSON: {e}")
    
    def _get_entity_color(self, entity_type: EntityType) -> str:
        """Get color for entity type"""
        color_map = {
            EntityType.COMPANY: "#1f77b4",
            EntityType.STOCK: "#ff7f0e",
            EntityType.PERSON: "#2ca02c",
            EntityType.INSTITUTION: "#d62728",
            EntityType.CURRENCY: "#9467bd",
            EntityType.COMMODITY: "#8c564b",
            EntityType.INDEX: "#e377c2",
            EntityType.ETF: "#7f7f7f",
            EntityType.BOND: "#bcbd22",
            EntityType.CRYPTO: "#17becf"
        }
        return color_map.get(entity_type, "#cccccc")
    
    def _get_node_size(self, node_id: str) -> int:
        """Get node size based on degree"""
        try:
            degree = self.nx_graph.degree(node_id)
            # Scale degree to reasonable size (10-50)
            return min(max(degree * 2 + 10, 10), 50)
        except:
            return 15
