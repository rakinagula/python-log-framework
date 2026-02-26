"""Data models for log parsing framework."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional


class LogLevel(Enum):
    """Log severity levels."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class AlertSeverity(Enum):
    """Alert severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class LogEntry:
    """Represents a parsed log entry."""
    timestamp: datetime
    level: LogLevel
    message: str
    source: str
    raw_entry: str
    metadata: Dict[str, Any]


@dataclass
class Alert:
    """Represents an alert triggered by log analysis."""
    timestamp: datetime
    severity: AlertSeverity
    message: str
    log_entry: LogEntry
    action: Optional[str] = None


@dataclass
class Metric:
    """Represents a metric derived from logs."""
    name: str
    value: float
    timestamp: datetime
    unit: str
