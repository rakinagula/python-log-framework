"""Alert handling module for triggering and managing alerts."""

from typing import List, Dict, Any, Optional, Callable
from datetime import datetime
from enum import Enum


class AlertAction(Enum):
    """Alert actions to be triggered."""
    EMAIL = "email"
    RESTART_JOB = "restart_job"
    LOG_FILE = "log_file"
    WEBHOOK = "webhook"


class AlertHandler:
    """Handle alert conditions and trigger actions."""
    
    def __init__(self, config_actions: Dict[str, Any] = None):
        """Initialize alert handler with config."""
        self.config_actions = config_actions or {}
        self.alerts: List[Dict[str, Any]] = []
        self.alert_callbacks: Dict[str, Callable] = {}
    
    def check_alert_condition(self, log: Dict[str, Any]) -> Dict[str, Any]:
        """Check if log triggers an alert."""
        level = log.get('level', 'INFO').upper()
        message = log.get('message', '')
        
        # Define alert conditions
        if level in ['ERROR', 'CRITICAL']:
            return {
                'alert': True,
                'severity': 'HIGH' if level == 'CRITICAL' else 'MEDIUM',
                'message': f'{level} detected: {message}',
                'action': 'notify',
                'timestamp': datetime.now().isoformat()
            }
        
        # Check for specific keywords in message
        critical_keywords = ['exception', 'failed', 'fatal', 'panic']
        if any(keyword in message.lower() for keyword in critical_keywords):
            return {
                'alert': True,
                'severity': 'HIGH',
                'message': f'Critical keyword detected: {message}',
                'action': 'notify',
                'timestamp': datetime.now().isoformat()
            }
        
        return {'alert': False}
    
    def register_callback(self, action: str, callback: Callable) -> None:
        """Register a callback for an action."""
        self.alert_callbacks[action] = callback
    
    def trigger_alert(self, alert_info: Dict[str, Any]) -> bool:
        """Trigger an alert and execute associated action."""
        if not alert_info.get('alert'):
            return False
        
        self.alerts.append(alert_info)
        
        # Execute callback if registered
        action = alert_info.get('action')
        if action and action in self.alert_callbacks:
            self.alert_callbacks[action](alert_info)
        
        return True
    
    def get_alerts(self) -> List[Dict[str, Any]]:
        """Get all triggered alerts."""
        return self.alerts
    
    def clear_alerts(self) -> None:
        """Clear all alerts."""
        self.alerts = []