"""Unit tests for log parsing framework."""

import unittest
import tempfile
import json
from pathlib import Path

from src.parsers.log_parser import LogParser
from src.filters.log_filter import LogFilter
from src.categorizers.event_categorizer import EventCategorizer
from src.metrics.metrics_analyzer import MetricsAnalyzer
from src.alerts.alert_handler import AlertHandler


class TestLogParser(unittest.TestCase):
    """Test cases for LogParser."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.parser = LogParser()
    
    def test_parse_line_simple(self):
        """Test parsing a simple log line."""
        log_line = "2023-10-01T12:00:00 INFO Sample log message"
        result = self.parser.parse_line(log_line)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['timestamp'], '2023-10-01T12:00:00')
        self.assertEqual(result['level'], 'INFO')
        self.assertEqual(result['message'], 'Sample log message')
    
    def test_parse_line_error(self):
        """Test parsing an error log line."""
        log_line = "2023-10-01T12:00:00 ERROR Database connection failed"
        result = self.parser.parse_line(log_line)
        
        self.assertEqual(result['level'], 'ERROR')
    
    def test_parse_empty_line(self):
        """Test parsing empty line."""
        result = self.parser.parse_line("")
        self.assertIsNone(result)
    
    def test_parse_file(self):
        """Test parsing a log file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            f.write("2023-10-01T12:00:00 INFO Application started\n")
            f.write("2023-10-01T12:00:01 ERROR Connection failed\n")
            f.write("2023-10-01T12:00:02 INFO Retry attempt\n")
            temp_file = f.name
        
        try:
            logs = self.parser.parse_file(temp_file)
            self.assertEqual(len(logs), 3)
            self.assertEqual(logs[0]['level'], 'INFO')
            self.assertEqual(logs[1]['level'], 'ERROR')
        finally:
            Path(temp_file).unlink()


class TestLogFilter(unittest.TestCase):
    """Test cases for LogFilter."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.filter = LogFilter()
        self.sample_logs = [
            {'timestamp': '2023-10-01T12:00:00', 'level': 'INFO', 'message': 'User login'},
            {'timestamp': '2023-10-01T12:00:01', 'level': 'ERROR', 'message': 'Database error'},
            {'timestamp': '2023-10-01T12:00:02', 'level': 'WARNING', 'message': 'Low memory'},
        ]
    
    def test_filter_by_level(self):
        """Test filtering by log level."""
        errors = self.filter.filter_by_level(self.sample_logs, 'ERROR')
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0]['level'], 'ERROR')
    
    def test_filter_by_keyword(self):
        """Test filtering by keyword."""
        results = self.filter.filter_by_keyword(self.sample_logs, 'error')
        self.assertEqual(len(results), 1)
    
    def test_filter_by_keywords(self):
        """Test filtering by multiple keywords."""
        results = self.filter.filter_by_keywords(self.sample_logs, ['error', 'memory'])
        self.assertEqual(len(results), 2)


class TestEventCategorizer(unittest.TestCase):
    """Test cases for EventCategorizer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.categorizer = EventCategorizer()
    
    def test_categorize_error(self):
        """Test categorizing error level logs."""
        log = {'level': 'ERROR', 'message': 'Connection failed'}
        category = self.categorizer.categorize_by_level(log)
        self.assertEqual(category, 'error')
    
    def test_categorize_critical(self):
        """Test categorizing critical level logs."""
        log = {'level': 'CRITICAL', 'message': 'System crash'}
        category = self.categorizer.categorize_by_level(log)
        self.assertEqual(category, 'critical')
    
    def test_categorize_by_keywords(self):
        """Test categorizing by message keywords."""
        log = {'level': 'INFO', 'message': 'Fatal error occurred'}
        category = self.categorizer.categorize_by_keywords(log)
        self.assertEqual(category, 'critical')


class TestMetricsAnalyzer(unittest.TestCase):
    """Test cases for MetricsAnalyzer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.analyzer = MetricsAnalyzer()
        self.sample_logs = [
            {'level': 'INFO', 'message': 'Info 1'},
            {'level': 'INFO', 'message': 'Info 2'},
            {'level': 'ERROR', 'message': 'Error 1'},
            {'level': 'WARNING', 'message': 'Warning 1'},
            {'level': 'CRITICAL', 'message': 'Critical 1'},
        ]
    
    def test_calculate_metrics(self):
        """Test calculating metrics."""
        metrics = self.analyzer.calculate_metrics(self.sample_logs)
        
        self.assertEqual(metrics['total_logs'], 5)
        self.assertEqual(metrics['error_count'], 1)
        self.assertEqual(metrics['warning_count'], 1)
        self.assertEqual(metrics['critical_count'], 1)
        self.assertEqual(metrics['info_count'], 2)
    
    def test_metric_percentages(self):
        """Test metric percentages are calculated correctly."""
        metrics = self.analyzer.calculate_metrics(self.sample_logs)
        
        self.assertEqual(metrics['error_percentage'], 20.0)
        self.assertEqual(metrics['warning_percentage'], 20.0)
        self.assertEqual(metrics['critical_percentage'], 20.0)
    
    def test_empty_logs(self):
        """Test metrics with empty logs."""
        metrics = self.analyzer.calculate_metrics([])
        
        self.assertEqual(metrics['total_logs'], 0)
        self.assertEqual(metrics['error_count'], 0)


class TestAlertHandler(unittest.TestCase):
    """Test cases for AlertHandler."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.handler = AlertHandler()
    
    def test_check_alert_error_level(self):
        """Test alert condition for error level."""
        log = {'level': 'ERROR', 'message': 'Connection failed'}
        alert_info = self.handler.check_alert_condition(log)
        
        self.assertTrue(alert_info['alert'])
        self.assertEqual(alert_info['severity'], 'MEDIUM')
    
    def test_check_alert_critical_level(self):
        """Test alert condition for critical level."""
        log = {'level': 'CRITICAL', 'message': 'System crash'}
        alert_info = self.handler.check_alert_condition(log)
        
        self.assertTrue(alert_info['alert'])
        self.assertEqual(alert_info['severity'], 'HIGH')
    
    def test_check_alert_keyword(self):
        """Test alert condition for critical keywords."""
        log = {'level': 'INFO', 'message': 'Fatal error occurred'}
        alert_info = self.handler.check_alert_condition(log)
        
        self.assertTrue(alert_info['alert'])
    
    def test_trigger_alert(self):
        """Test triggering an alert."""
        log = {'level': 'ERROR', 'message': 'Database error'}
        alert_info = self.handler.check_alert_condition(log)
        result = self.handler.trigger_alert(alert_info)
        
        self.assertTrue(result)
        self.assertEqual(len(self.handler.get_alerts()), 1)


if __name__ == '__main__':
    unittest.main()