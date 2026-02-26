"""Main entry point for the log parsing framework."""

import sys
import argparse
from pathlib import Path

# Ensure src is in the path
sys.path.insert(0, str(Path(__file__).parent))

from config.config_loader import ConfigLoader
from parsers.log_parser import LogParser
from filters.log_filter import LogFilter
from categorizers.event_categorizer import EventCategorizer
from metrics.metrics_analyzer import MetricsAnalyzer
from alerts.alert_handler import AlertHandler


def main():
    """Main function to orchestrate log parsing workflow."""
    parser = argparse.ArgumentParser(description='Log Parsing Framework')
    parser.add_argument('--log-file', required=True, help='Path to log file')
    parser.add_argument('--config', default='config/logging_config.yaml', 
                       help='Path to configuration file')
    parser.add_argument('--output', help='Path to output file for results')
    parser.add_argument('--level', help='Filter by log level')
    parser.add_argument('--keyword', help='Filter by keyword')
    
    args = parser.parse_args()
    
    try:
        # Load configuration
        print(f"Loading configuration from {args.config}...")
        config = ConfigLoader(args.config)
        
        # Parse logs
        print(f"Parsing log file: {args.log_file}...")
        log_parser = LogParser()
        logs = log_parser.parse_file(args.log_file)
        print(f"Parsed {len(logs)} log entries")
        
        if not logs:
            print("No logs found to process")
            return
        
        # Apply filters
        if args.level or args.keyword:
            print("Applying filters...")
            log_filter = LogFilter()
            
            if args.level:
                logs = log_filter.filter_by_level(logs, args.level)
                print(f"After level filter: {len(logs)} entries")
            
            if args.keyword:
                logs = log_filter.filter_by_keyword(logs, args.keyword)
                print(f"After keyword filter: {len(logs)} entries")
        
        # Categorize events
        print("Categorizing events...")
        categorizer = EventCategorizer(config.get_categories())
        for log in logs:
            log['category'] = categorizer.categorize(log)
        
        # Calculate metrics
        print("Calculating metrics...")
        metrics_analyzer = MetricsAnalyzer()
        metrics = metrics_analyzer.calculate_metrics(logs)
        
        print("\n=== Metrics ===")
        print(f"Total logs: {metrics['total_logs']}")
        print(f"Critical: {metrics['critical_count']} ({metrics['critical_percentage']:.2f}%)")
        print(f"Errors: {metrics['error_count']} ({metrics['error_percentage']:.2f}%)")
        print(f"Warnings: {metrics['warning_count']} ({metrics['warning_percentage']:.2f}%)")
        
        # Check for alerts
        print("\nChecking for alerts...")
        alert_handler = AlertHandler(config.get_actions())
        alert_count = 0
        
        for log in logs:
            alert_info = alert_handler.check_alert_condition(log)
            if alert_handler.trigger_alert(alert_info):
                alert_count += 1
        
        alerts = alert_handler.get_alerts()
        print(f"Triggered {len(alerts)} alerts")
        
        if alerts:
            print("\n=== Alerts ===")
            for alert in alerts[:5]:  # Show first 5 alerts
                print(f"[{alert.get('severity')}] {alert.get('message')}")
            
            if len(alerts) > 5:
                print(f"... and {len(alerts) - 5} more alerts")
        
        # Save results if output specified
        if args.output:
            import json
            results = {
                'summary': {
                    'total_logs': metrics['total_logs'],
                    'alert_count': len(alerts),
                    'error_count': metrics['error_count'],
                    'warning_count': metrics['warning_count'],
                },
                'metrics': metrics,
                'alerts': alerts[:10]  # Save first 10 alerts
            }
            
            with open(args.output, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"\nResults saved to {args.output}")
        
        print("\nLog parsing completed successfully!")
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()