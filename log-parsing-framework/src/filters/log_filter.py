"""Log filtering module for filtering parsed logs based on criteria."""

from typing import List, Dict, Any, Optional
from datetime import datetime


class LogFilter:
    """Filter logs based on various criteria."""
    
    def filter_by_level(self, logs: List[Dict[str, Any]], level: str) -> List[Dict[str, Any]]:
        """Filter logs by level."""
        return [log for log in logs if log.get('level', '').upper() == level.upper()]
    
    def filter_by_keyword(self, logs: List[Dict[str, Any]], keyword: str) -> List[Dict[str, Any]]:
        """Filter logs containing a specific keyword."""
        keyword_lower = keyword.lower()
        return [log for log in logs if keyword_lower in log.get('message', '').lower()]
    
    def filter_by_keywords(self, logs: List[Dict[str, Any]], keywords: List[str]) -> List[Dict[str, Any]]:
        """Filter logs containing any of the keywords."""
        keywords_lower = [k.lower() for k in keywords]
        result = []
        for log in logs:
            msg = log.get('message', '').lower()
            if any(k in msg for k in keywords_lower):
                result.append(log)
        return result
    
    def filter_by_timestamp_range(self, logs: List[Dict[str, Any]], 
                                 start_time: str, end_time: str) -> List[Dict[str, Any]]:
        """Filter logs by timestamp range."""
        return [log for log in logs 
                if start_time <= log.get('timestamp', '') <= end_time]
    
    def filter_exclude_level(self, logs: List[Dict[str, Any]], level: str) -> List[Dict[str, Any]]:
        """Exclude logs of a specific level."""
        return [log for log in logs if log.get('level', '').upper() != level.upper()]