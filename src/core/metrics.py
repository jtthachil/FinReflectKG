"""
Comprehensive metrics collection and monitoring for FinReflectKG
Including memory tracking, performance monitoring, and observability
"""

import time
import psutil
import os
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from collections import defaultdict, deque
import threading
import json
from pathlib import Path
import logging
from loguru import logger

from .interfaces import MetricsCollector


@dataclass
class MetricPoint:
    """Individual metric data point."""
    timestamp: datetime
    value: float
    labels: Dict[str, str] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MetricSeries:
    """Series of metric data points."""
    name: str
    metric_type: str  # counter, gauge, histogram, summary
    points: deque = field(default_factory=lambda: deque(maxlen=10000))
    labels: Dict[str, str] = field(default_factory=dict)
    
    def add_point(self, value: float, labels: Optional[Dict[str, str]] = None, metadata: Optional[Dict[str, Any]] = None):
        """Add a new data point."""
        point = MetricPoint(
            timestamp=datetime.utcnow(),
            value=value,
            labels=labels or {},
            metadata=metadata or {}
        )
        self.points.append(point)
    
    def get_recent(self, minutes: int = 60) -> List[MetricPoint]:
        """Get recent data points within specified minutes."""
        cutoff = datetime.utcnow() - timedelta(minutes=minutes)
        return [p for p in self.points if p.timestamp >= cutoff]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistical summary of the metric series."""
        if not self.points:
            return {}
        
        values = [p.value for p in self.points]
        return {
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "mean": sum(values) / len(values),
            "latest": values[-1] if values else None,
            "first_timestamp": self.points[0].timestamp if self.points else None,
            "last_timestamp": self.points[-1].timestamp if self.points else None
        }


class PrometheusMetricsCollector(MetricsCollector):
    """Prometheus-compatible metrics collector."""
    
    def __init__(self):
        self.metrics: Dict[str, MetricSeries] = {}
        self._lock = threading.Lock()
    
    def record_counter(self, name: str, value: int = 1, labels: Optional[Dict[str, str]] = None) -> None:
        """Record a counter metric."""
        with self._lock:
            metric_key = self._get_metric_key(name, labels)
            if metric_key not in self.metrics:
                self.metrics[metric_key] = MetricSeries(name, "counter", labels=labels or {})
            
            # For counters, we track the total value
            current_value = self.metrics[metric_key].points[-1].value if self.metrics[metric_key].points else 0
            self.metrics[metric_key].add_point(current_value + value, labels, {"increment": value})
    
    def record_gauge(self, name: str, value: float, labels: Optional[Dict[str, str]] = None) -> None:
        """Record a gauge metric."""
        with self._lock:
            metric_key = self._get_metric_key(name, labels)
            if metric_key not in self.metrics:
                self.metrics[metric_key] = MetricSeries(name, "gauge", labels=labels or {})
            
            self.metrics[metric_key].add_point(value, labels)
    
    def record_histogram(self, name: str, value: float, labels: Optional[Dict[str, str]] = None) -> None:
        """Record a histogram metric."""
        with self._lock:
            metric_key = self._get_metric_key(name, labels)
            if metric_key not in self.metrics:
                self.metrics[metric_key] = MetricSeries(name, "histogram", labels=labels or {})
            
            self.metrics[metric_key].add_point(value, labels)
    
    def _get_metric_key(self, name: str, labels: Optional[Dict[str, str]]) -> str:
        """Generate metric key from name and labels."""
        if not labels:
            return name
        
        sorted_labels = sorted(labels.items())
        label_str = "_".join(f"{k}_{v}" for k, v in sorted_labels)
        return f"{name}_{label_str}"
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get all collected metrics."""
        with self._lock:
            result = {}
            for metric_key, series in self.metrics.items():
                result[metric_key] = {
                    "name": series.name,
                    "type": series.metric_type,
                    "labels": series.labels,
                    "statistics": series.get_statistics(),
                    "recent_points": len(series.get_recent(60))  # Last hour
                }
            return result
    
    def export_prometheus(self) -> str:
        """Export metrics in Prometheus format."""
        with self._lock:
            lines = []
            for metric_key, series in self.metrics.items():
                if series.points:
                    latest = series.points[-1]
                    label_str = ""
                    if series.labels:
                        label_pairs = [f'{k}="{v}"' for k, v in series.labels.items()]
                        label_str = "{" + ",".join(label_pairs) + "}"
                    
                    lines.append(f"{series.name}{label_str} {latest.value}")
            
            return "\n".join(lines)


class SystemMetricsCollector:
    """System-level metrics collector."""
    
    def __init__(self):
        self.process = psutil.Process(os.getpid())
        self.start_time = time.time()
        self.metrics_collector: Optional[PrometheusMetricsCollector] = None
    
    def set_metrics_collector(self, collector: PrometheusMetricsCollector):
        """Set the metrics collector for system metrics."""
        self.metrics_collector = collector
    
    def collect_system_metrics(self):
        """Collect current system metrics."""
        if not self.metrics_collector:
            return
        
        # CPU metrics
        cpu_percent = psutil.cpu_percent(interval=0.1)
        self.metrics_collector.record_gauge("system_cpu_percent", cpu_percent)
        
        # Memory metrics
        memory_info = self.process.memory_info()
        self.metrics_collector.record_gauge("system_memory_rss_bytes", memory_info.rss)
        self.metrics_collector.record_gauge("system_memory_vms_bytes", memory_info.vms)
        
        # Process-specific metrics
        process_cpu_percent = self.process.cpu_percent()
        self.metrics_collector.record_gauge("process_cpu_percent", process_cpu_percent)
        
        # Uptime
        uptime = time.time() - self.start_time
        self.metrics_collector.record_gauge("process_uptime_seconds", uptime)
        
        # Thread count
        thread_count = self.process.num_threads()
        self.metrics_collector.record_gauge("process_thread_count", thread_count)
        
        # File descriptor count (Unix-like systems)
        try:
            fd_count = self.process.num_fds()
            self.metrics_collector.record_gauge("process_fd_count", fd_count)
        except (AttributeError, psutil.AccessDenied):
            pass
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get comprehensive system information."""
        memory_info = self.process.memory_info()
        cpu_times = self.process.cpu_times()
        
        return {
            "process": {
                "pid": self.process.pid,
                "name": self.process.name(),
                "status": self.process.status(),
                "create_time": self.process.create_time(),
                "uptime": time.time() - self.start_time
            },
            "memory": {
                "rss_bytes": memory_info.rss,
                "vms_bytes": memory_info.vms,
                "rss_mb": memory_info.rss / 1024 / 1024,
                "vms_mb": memory_info.vms / 1024 / 1024
            },
            "cpu": {
                "percent": self.process.cpu_percent(),
                "user_time": cpu_times.user,
                "system_time": cpu_times.system,
                "children_user_time": cpu_times.children_user,
                "children_system_time": cpu_times.children_system
            },
            "threads": self.process.num_threads(),
            "connections": len(self.process.connections()) if hasattr(self.process, 'connections') else 0
        }


class PerformanceProfiler:
    """Performance profiling and benchmarking."""
    
    def __init__(self, metrics_collector: PrometheusMetricsCollector):
        self.metrics_collector = metrics_collector
        self.active_profiles: Dict[str, Dict[str, Any]] = {}
    
    def start_profile(self, name: str, labels: Optional[Dict[str, str]] = None) -> str:
        """Start a performance profile."""
        profile_id = f"{name}_{int(time.time() * 1000000)}"
        self.active_profiles[profile_id] = {
            "name": name,
            "start_time": time.time(),
            "start_memory": psutil.Process().memory_info().rss,
            "labels": labels or {}
        }
        return profile_id
    
    def end_profile(self, profile_id: str) -> Dict[str, Any]:
        """End a performance profile and record metrics."""
        if profile_id not in self.active_profiles:
            raise ValueError(f"Profile {profile_id} not found")
        
        profile = self.active_profiles.pop(profile_id)
        end_time = time.time()
        end_memory = psutil.Process().memory_info().rss
        
        duration = end_time - profile["start_time"]
        memory_delta = end_memory - profile["start_memory"]
        
        # Record metrics
        self.metrics_collector.record_histogram(
            f"{profile['name']}_duration_seconds",
            duration,
            profile["labels"]
        )
        
        self.metrics_collector.record_gauge(
            f"{profile['name']}_memory_delta_bytes",
            memory_delta,
            profile["labels"]
        )
        
        return {
            "name": profile["name"],
            "duration_seconds": duration,
            "memory_delta_bytes": memory_delta,
            "memory_delta_mb": memory_delta / 1024 / 1024,
            "labels": profile["labels"]
        }
    
    def profile_function(self, name: str, labels: Optional[Dict[str, str]] = None):
        """Decorator for profiling functions."""
        def decorator(func):
            def wrapper(*args, **kwargs):
                profile_id = self.start_profile(name, labels)
                try:
                    result = func(*args, **kwargs)
                    return result
                finally:
                    self.end_profile(profile_id)
            return wrapper
        return decorator
    
    async def profile_async_function(self, name: str, labels: Optional[Dict[str, str]] = None):
        """Decorator for profiling async functions."""
        def decorator(func):
            async def wrapper(*args, **kwargs):
                profile_id = self.start_profile(name, labels)
                try:
                    result = await func(*args, **kwargs)
                    return result
                finally:
                    self.end_profile(profile_id)
            return wrapper
        return decorator


class MemoryTracker:
    """Memory usage tracking and analysis."""
    
    def __init__(self, metrics_collector: PrometheusMetricsCollector):
        self.metrics_collector = metrics_collector
        self.memory_snapshots: List[Dict[str, Any]] = []
        self.max_snapshots = 1000
    
    def take_snapshot(self, label: str = "manual"):
        """Take a memory snapshot."""
        process = psutil.Process()
        memory_info = process.memory_info()
        
        snapshot = {
            "timestamp": datetime.utcnow(),
            "label": label,
            "rss_bytes": memory_info.rss,
            "vms_bytes": memory_info.vms,
            "rss_mb": memory_info.rss / 1024 / 1024,
            "vms_mb": memory_info.vms / 1024 / 1024,
            "percent": process.memory_percent()
        }
        
        self.memory_snapshots.append(snapshot)
        
        # Keep only recent snapshots
        if len(self.memory_snapshots) > self.max_snapshots:
            self.memory_snapshots.pop(0)
        
        # Record metrics
        self.metrics_collector.record_gauge("memory_rss_bytes", memory_info.rss, {"snapshot": label})
        self.metrics_collector.record_gauge("memory_vms_bytes", memory_info.vms, {"snapshot": label})
        self.metrics_collector.record_gauge("memory_percent", process.memory_percent(), {"snapshot": label})
        
        return snapshot
    
    def get_memory_trend(self, minutes: int = 60) -> Dict[str, Any]:
        """Get memory usage trend over time."""
        cutoff = datetime.utcnow() - timedelta(minutes=minutes)
        recent_snapshots = [s for s in self.memory_snapshots if s["timestamp"] >= cutoff]
        
        if not recent_snapshots:
            return {}
        
        rss_values = [s["rss_bytes"] for s in recent_snapshots]
        vms_values = [s["vms_bytes"] for s in recent_snapshots]
        
        return {
            "period_minutes": minutes,
            "snapshot_count": len(recent_snapshots),
            "rss": {
                "min": min(rss_values),
                "max": max(rss_values),
                "mean": sum(rss_values) / len(rss_values),
                "current": rss_values[-1] if rss_values else 0
            },
            "vms": {
                "min": min(vms_values),
                "max": max(vms_values),
                "mean": sum(vms_values) / len(vms_values),
                "current": vms_values[-1] if vms_values else 0
            },
            "trend": "increasing" if rss_values[-1] > rss_values[0] else "decreasing" if rss_values[-1] < rss_values[0] else "stable"
        }
    
    def detect_memory_leak(self, threshold_mb: float = 100, time_window_minutes: int = 30) -> Optional[Dict[str, Any]]:
        """Detect potential memory leaks."""
        trend = self.get_memory_trend(time_window_minutes)
        if not trend:
            return None
        
        rss_trend = trend["rss"]
        memory_increase_mb = (rss_trend["current"] - rss_trend["min"]) / 1024 / 1024
        
        if memory_increase_mb > threshold_mb:
            return {
                "detected": True,
                "memory_increase_mb": memory_increase_mb,
                "threshold_mb": threshold_mb,
                "time_window_minutes": time_window_minutes,
                "trend": trend["trend"],
                "severity": "high" if memory_increase_mb > threshold_mb * 2 else "medium"
            }
        
        return {"detected": False}


class MetricsExporter:
    """Export metrics to various formats."""
    
    def __init__(self, metrics_collector: PrometheusMetricsCollector):
        self.metrics_collector = metrics_collector
    
    def export_json(self, file_path: Optional[str] = None) -> str:
        """Export metrics to JSON format."""
        metrics_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "metrics": self.metrics_collector.get_metrics()
        }
        
        json_str = json.dumps(metrics_data, indent=2, default=str)
        
        if file_path:
            Path(file_path).write_text(json_str)
        
        return json_str
    
    def export_prometheus(self, file_path: Optional[str] = None) -> str:
        """Export metrics to Prometheus format."""
        prometheus_data = self.metrics_collector.export_prometheus()
        
        if file_path:
            Path(file_path).write_text(prometheus_data)
        
        return prometheus_data
    
    def export_csv(self, file_path: str):
        """Export metrics to CSV format."""
        import csv
        
        metrics = self.metrics_collector.get_metrics()
        
        with open(file_path, 'w', newline='') as csvfile:
            fieldnames = ['metric_name', 'metric_type', 'timestamp', 'value', 'labels']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            
            for metric_key, metric_data in metrics.items():
                series = self.metrics_collector.metrics[metric_key]
                for point in series.points:
                    writer.writerow({
                        'metric_name': metric_data['name'],
                        'metric_type': metric_data['type'],
                        'timestamp': point.timestamp.isoformat(),
                        'value': point.value,
                        'labels': json.dumps(point.labels)
                    })


class MetricsDashboard:
    """Real-time metrics dashboard."""
    
    def __init__(self, metrics_collector: PrometheusMetricsCollector):
        self.metrics_collector = metrics_collector
        self.dashboard_data: Dict[str, Any] = {}
    
    def generate_dashboard_data(self) -> Dict[str, Any]:
        """Generate dashboard data."""
        metrics = self.metrics_collector.get_metrics()
        
        # Group metrics by type
        counters = {k: v for k, v in metrics.items() if v["type"] == "counter"}
        gauges = {k: v for k, v in metrics.items() if v["type"] == "gauge"}
        histograms = {k: v for k, v in metrics.items() if v["type"] == "histogram"}
        
        # Calculate summary statistics
        total_metrics = len(metrics)
        total_points = sum(v["recent_points"] for v in metrics.values())
        
        self.dashboard_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "summary": {
                "total_metrics": total_metrics,
                "total_data_points": total_points,
                "metric_types": {
                    "counters": len(counters),
                    "gauges": len(gauges),
                    "histograms": len(histograms)
                }
            },
            "metrics": metrics,
            "top_metrics": self._get_top_metrics(metrics, limit=10)
        }
        
        return self.dashboard_data
    
    def _get_top_metrics(self, metrics: Dict[str, Any], limit: int = 10) -> List[Dict[str, Any]]:
        """Get top metrics by activity."""
        metric_activity = []
        
        for metric_key, metric_data in metrics.items():
            activity_score = metric_data["recent_points"]
            metric_activity.append({
                "name": metric_data["name"],
                "type": metric_data["type"],
                "activity_score": activity_score,
                "labels": metric_data["labels"],
                "statistics": metric_data["statistics"]
            })
        
        # Sort by activity score and return top ones
        metric_activity.sort(key=lambda x: x["activity_score"], reverse=True)
        return metric_activity[:limit]
    
    def get_dashboard_html(self) -> str:
        """Generate HTML dashboard."""
        self.generate_dashboard_data()
        
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>FinReflectKG Metrics Dashboard</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; }
                .metric-card { border: 1px solid #ddd; padding: 15px; margin: 10px; border-radius: 5px; }
                .metric-value { font-size: 24px; font-weight: bold; color: #007bff; }
                .metric-label { color: #666; font-size: 14px; }
                .summary-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; }
                .top-metrics { margin-top: 30px; }
                .metric-row { display: flex; justify-content: space-between; padding: 10px; border-bottom: 1px solid #eee; }
            </style>
            <script>
                function refreshDashboard() {
                    location.reload();
                }
                setInterval(refreshDashboard, 30000); // Refresh every 30 seconds
            </script>
        </head>
        <body>
            <h1>FinReflectKG Metrics Dashboard</h1>
            <p>Last updated: <span id="timestamp">{timestamp}</span></p>
            <button onclick="refreshDashboard()">Refresh Now</button>
            
            <div class="summary-grid">
                <div class="metric-card">
                    <div class="metric-value">{total_metrics}</div>
                    <div class="metric-label">Total Metrics</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{total_data_points}</div>
                    <div class="metric-label">Total Data Points</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{counters}</div>
                    <div class="metric-label">Counters</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{gauges}</div>
                    <div class="metric-label">Gauges</div>
                </div>
            </div>
            
            <div class="top-metrics">
                <h2>Top Active Metrics</h2>
                {top_metrics_html}
            </div>
        </body>
        </html>
        """
        
        # Generate top metrics HTML
        top_metrics_html = ""
        for metric in self.dashboard_data["top_metrics"]:
            top_metrics_html += f"""
            <div class="metric-row">
                <div>
                    <strong>{metric['name']}</strong> ({metric['type']})
                    <br><small>{json.dumps(metric['labels'])}</small>
                </div>
                <div>Activity: {metric['activity_score']}</div>
            </div>
            """
        
        # Format the HTML
        html = html.format(
            timestamp=self.dashboard_data["timestamp"],
            total_metrics=self.dashboard_data["summary"]["total_metrics"],
            total_data_points=self.dashboard_data["summary"]["total_data_points"],
            counters=self.dashboard_data["summary"]["metric_types"]["counters"],
            gauges=self.dashboard_data["summary"]["metric_types"]["gauges"],
            top_metrics_html=top_metrics_html
        )
        
        return html


# Global metrics instance
_global_metrics_collector = PrometheusMetricsCollector()
_global_system_collector = SystemMetricsCollector()
_global_performance_profiler = PerformanceProfiler(_global_metrics_collector)
_global_memory_tracker = MemoryTracker(_global_metrics_collector)
_global_metrics_exporter = MetricsExporter(_global_metrics_collector)
_global_dashboard = MetricsDashboard(_global_metrics_collector)

# Set up system metrics collection
_global_system_collector.set_metrics_collector(_global_metrics_collector)


def get_metrics_collector() -> PrometheusMetricsCollector:
    """Get global metrics collector instance."""
    return _global_metrics_collector


def get_system_collector() -> SystemMetricsCollector:
    """Get global system metrics collector instance."""
    return _global_system_collector


def get_performance_profiler() -> PerformanceProfiler:
    """Get global performance profiler instance."""
    return _global_performance_profiler


def get_memory_tracker() -> MemoryTracker:
    """Get global memory tracker instance."""
    return _global_memory_tracker


def get_metrics_exporter() -> MetricsExporter:
    """Get global metrics exporter instance."""
    return _global_metrics_exporter


def get_dashboard() -> MetricsDashboard:
    """Get global metrics dashboard instance."""
    return _global_dashboard


# Utility functions for easy metric recording
def record_counter(name: str, value: int = 1, labels: Optional[Dict[str, str]] = None):
    """Record a counter metric globally."""
    _global_metrics_collector.record_counter(name, value, labels)


def record_gauge(name: str, value: float, labels: Optional[Dict[str, str]] = None):
    """Record a gauge metric globally."""
    _global_metrics_collector.record_gauge(name, value, labels)


def record_histogram(name: str, value: float, labels: Optional[Dict[str, str]] = None):
    """Record a histogram metric globally."""
    _global_metrics_collector.record_histogram(name, value, labels)


def profile_function(name: str, labels: Optional[Dict[str, str]] = None):
    """Profile a function globally."""
    return _global_performance_profiler.profile_function(name, labels)


def profile_async_function(name: str, labels: Optional[Dict[str, str]] = None):
    """Profile an async function globally."""
    return _global_performance_profiler.profile_async_function(name, labels)


def take_memory_snapshot(label: str = "manual"):
    """Take a memory snapshot globally."""
    return _global_memory_tracker.take_snapshot(label)


# Background metrics collection
async def start_background_metrics_collection(interval_seconds: int = 30):
    """Start background metrics collection."""
    while True:
        try:
            _global_system_collector.collect_system_metrics()
            _global_memory_tracker.take_snapshot("background")
            await asyncio.sleep(interval_seconds)
        except Exception as e:
            logger.error(f"Error in background metrics collection: {e}")
            await asyncio.sleep(interval_seconds)


def start_background_metrics_collection_sync(interval_seconds: int = 30):
    """Start background metrics collection in a separate thread."""
    def run_collection():
        while True:
            try:
                _global_system_collector.collect_system_metrics()
                _global_memory_tracker.take_snapshot("background")
                time.sleep(interval_seconds)
            except Exception as e:
                logger.error(f"Error in background metrics collection: {e}")
                time.sleep(interval_seconds)
    
    thread = threading.Thread(target=run_collection, daemon=True)
    thread.start()
    return thread
