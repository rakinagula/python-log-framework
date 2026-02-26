"""Event categorization module for categorizing logs by type and severity."""

from typing import List, Dict, Any
from enum import Enum


class EventCategory(Enum):
    """Event categories."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"
    CRITICAL = "critical"
    DEBUG = "debug"


class EventCategorizer:
    """Categorize logs into different event types."""
    
    def __init__(self, config_categories: Dict[str, Any] = None):
        """Initialize categorizer with optional config."""
        self.config_categories = config_categories or {}
    
    def categorize_by_level(self, log: Dict[str, Any]) -> str:
        """Categorize log based on level."""
        level = log.get('level', 'info').lower()
        
        if level in ['critical', 'fatal', 'emergency']:
            return EventCategory.CRITICAL.value
        elif level in ['error', 'err']:
            return EventCategory.ERROR.value
        elif level in ['warning', 'warn']:
            return EventCategory.WARNING.value
        elif level == 'debug':
            return EventCategory.DEBUG.value
        else:
            return EventCategory.INFO.value
    
    def categorize_by_keywords(self, log: Dict[str, Any]) -> str:
        """Categorize log based on message keywords."""
        message = log.get('message', '').lower()
        
        critical_keywords = ['critical', 'fatal', 'emergency', 'panic']
        error_keywords = ['error', 'exception', 'failed', 'failure']
        warning_keywords = ['warning', 'warn', 'deprecated']
        
        if any(k in message for k in critical_keywords):
            return EventCategory.CRITICAL.value
        elif any(k in message for k in error_keywords):
            return EventCategory.ERROR.value
        elif any(k in message for k in warning_keywords):
            return EventCategory.WARNING.value
        else:
            return EventCategory.INFO.value
    
    def categorize(self, log: Dict[str, Any]) -> str:
        """Categorize a log entry using both level and keywords."""
        return self.categorize_by_keywords(log)