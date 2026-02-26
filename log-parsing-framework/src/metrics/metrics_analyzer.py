"""Metrics analysis module for deriving insights from logs."""

from typing import List, Dict, Any
from collections import Counter
from datetime import datetime


class MetricsAnalyzer:
    """Analyze logs to generate metrics and statistics."""
    
    def calculate_metrics(self, logs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate basic metrics from logs."""
        if not logs:
            return self._empty_metrics()
        
        total_logs = len(logs)
        
        # Count by level
        levels = [log.get('level', 'INFO').upper() for log in logs]
        level_counts = Counter(levels)
        
        metrics = {
            'total_logs': total_logs,
            'error_count': level_counts.get('ERROR', 0),
            'warning_count': level_counts.get('WARNING', 0),
            'critical_count': level_counts.get('CRITICAL', 0),
            'info_count': level_counts.get('INFO', 0),
            'debug_count': level_counts.get('DEBUG', 0),
        }
        
        # Calculate percentages
        metrics['error_percentage'] = (metrics['error_count'] / total_logs * 100) if total_logs > 0 else 0
        metrics['warning_percentage'] = (metrics['warning_count'] / total_logs * 100) if total_logs > 0 else 0
        metrics['critical_percentage'] = (metrics['critical_count'] / total_logs * 100) if total_logs > 0 else 0
        
        return metrics
    
    def get_level_distribution(self, logs: List[Dict[str, Any]]) -> Dict[str, int]:
        """Get distribution of log levels."""
        levels = [log.get('level', 'INFO').upper() for log in logs]
        return dict(Counter(levels))
    
    def get_top_messages(self, logs: List[Dict[str, Any]], top_n: int = 10) -> List[tuple]:
        """Get most frequent log messages."""
        messages = [log.get('message', '') for log in logs]
        counter = Counter(messages)
        return counter.most_common(top_n)
    
    def _empty_metrics(self) -> Dict[str, Any]:
        """Return empty metrics structure."""
        return {
            'total_logs': 0,
            'error_count': 0,
            'warning_count': 0,
            'critical_count': 0,
            'info_count': 0,
            'debug_count': 0,
            'error_percentage': 0,
            'warning_percentage': 0,
            'critical_percentage': 0,
        }