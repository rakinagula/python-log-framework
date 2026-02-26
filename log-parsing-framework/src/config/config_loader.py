"""Configuration loader for the log parsing framework."""

import yaml
from pathlib import Path
from typing import Any, Dict, Optional


class ConfigLoader:
    """Load and manage configuration from YAML files."""
    
    def __init__(self, config_path: str):
        """Initialize config loader with path to YAML config file."""
        self.config_path = Path(config_path)
        self.config: Dict[str, Any] = {}
        self.load()
    
    def load(self) -> None:
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")
        
        with open(self.config_path, 'r') as f:
            self.config = yaml.safe_load(f) or {}
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key with dot notation support."""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k, default)
            else:
                return default
        
        return value
    
    def get_log_formats(self) -> Dict[str, str]:
        """Get configured log formats."""
        return self.get('log_formats', {})
    
    def get_categories(self) -> Dict[str, Any]:
        """Get event categories configuration."""
        return self.get('categories', {})
    
    def get_actions(self) -> Dict[str, Any]:
        """Get alert actions configuration."""
        return self.get('actions', {})