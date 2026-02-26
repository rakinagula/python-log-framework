"""Log parsing module for extracting structured data from log files."""

import re
from datetime import datetime
from typing import Dict, Optional, Any, List
from pathlib import Path


class LogParser:
    """Parse log files and extract structured data."""
    
    def __init__(self):
        """Initialize the log parser."""
        self.parsed_logs: List[Dict[str, Any]] = []
    
    def parse_line(self, log_line: str) -> Optional[Dict[str, Any]]:
        """Parse a single log line."""
        if not log_line.strip():
            return None
        
        structured_data = {}
        
        # Example parsing logic - supports common log format
        # Format: TIMESTAMP LEVEL MESSAGE
        parts = log_line.split(" ", 2)
        
        if len(parts) >= 2:
            structured_data['timestamp'] = parts[0]
            structured_data['level'] = parts[1].upper()
            structured_data['message'] = parts[2] if len(parts) > 2 else ""
            structured_data['raw_entry'] = log_line
            return structured_data
        
        return None
    
    def parse_file(self, file_path: str) -> List[Dict[str, Any]]:
        """Parse an entire log file."""
        self.parsed_logs = []
        
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Log file not found: {file_path}")
        
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            for line_num, line in enumerate(f, 1):
                parsed = self.parse_line(line.strip())
                if parsed:
                    parsed['line_number'] = line_num
                    self.parsed_logs.append(parsed)
        
        return self.parsed_logs
    
    def get_logs(self) -> List[Dict[str, Any]]:
        """Return parsed logs."""
        return self.parsed_logs