"""
System Monitoring and Logging for VLA Systems in Humanoid Robotics

This module implements comprehensive monitoring and logging for Vision-Language-Action
systems, providing detailed insights into system performance, health, and behavior.
"""

import logging
import time
import json
import threading
import os
from datetime import datetime
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import queue
import csv
from pathlib import Path


class LogLevel(Enum):
    """Log levels for VLA system monitoring."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class MetricType(Enum):
    """Types of metrics collected by the monitoring system."""
    PERFORMANCE = "performance"
    SAFETY = "safety"
    RESOURCE = "resource"
    BEHAVIOR = "behavior"
    INTERACTION = "interaction"


@dataclass
class LogEntry:
    """Represents a single log entry."""
    timestamp: float
    level: LogLevel
    component: str
    message: str
    details: Optional[Dict[str, Any]] = None
    thread_id: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert log entry to dictionary."""
        return {
            "timestamp": self.timestamp,
            "level": self.level.value,
            "component": self.component,
            "message": self.message,
            "details": self.details or {},
            "thread_id": self.thread_id,
            "timestamp_iso": datetime.fromtimestamp(self.timestamp).isoformat()
        }


@dataclass
class Metric:
    """Represents a collected metric."""
    name: str
    value: float
    type: MetricType
    component: str
    timestamp: float = time.time()
    unit: Optional[str] = None
    tags: Optional[Dict[str, str]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert metric to dictionary."""
        return {
            "name": self.name,
            "value": self.value,
            "type": self.type.value,
            "component": self.component,
            "timestamp": self.timestamp,
            "timestamp_iso": datetime.fromtimestamp(self.timestamp).isoformat(),
            "unit": self.unit,
            "tags": self.tags or {}
        }


class VLALogger:
    """
    Custom logger for VLA systems with enhanced monitoring capabilities.
    """
    
    def __init__(self, log_directory: str = "logs", max_log_size: int = 10000000):  # 10MB
        """
        Initialize the VLA logger.
        
        Args:
            log_directory: Directory to store log files
            max_log_size: Maximum size of log files before rotation
        """
        self.log_directory = Path(log_directory)
        self.log_directory.mkdir(exist_ok=True)
        
        # Set up standard Python logging
        self.logger = logging.getLogger('VLA_System')
        self.logger.setLevel(logging.DEBUG)
        
        # Create file handler with rotation
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = self.log_directory / f"vla_system_{timestamp}.log"
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        
        if not self.logger.handlers:
            self.logger.addHandler(file_handler)
        
        # Internal log queue for additional processing
        self.log_queue = queue.Queue()
        self.metrics_queue = queue.Queue()
        
        # Performance tracking
        self.start_time = time.time()
        
        print(f"VLA Logger initialized, logging to: {log_file}")
    
    def log(self, level: LogLevel, component: str, message: str, details: Optional[Dict[str, Any]] = None):
        """
        Log a message with the specified level and details.
        
        Args:
            level: Log level
            component: Component generating the log
            message: Log message
            details: Additional details to include
        """
        log_entry = LogEntry(
            timestamp=time.time(),
            level=level,
            component=component,
            message=message,
            details=details,
            thread_id=threading.get_ident()
        )
        
        # Add to internal queue
        self.log_queue.put(log_entry)
        
        # Log to file
        log_level = getattr(logging, level.value)
        self.logger.log(log_level, f"[{component}] {message}")
        
        # Print to console for important messages
        if level in [LogLevel.WARNING, LogLevel.ERROR, LogLevel.CRITICAL]:
            print(f"[{level.value}] [{component}] {message}")
    
    def debug(self, component: str, message: str, details: Optional[Dict[str, Any]] = None):
        """Log a debug message."""
        self.log(LogLevel.DEBUG, component, message, details)
    
    def info(self, component: str, message: str, details: Optional[Dict[str, Any]] = None):
        """Log an info message."""
        self.log(LogLevel.INFO, component, message, details)
    
    def warning(self, component: str, message: str, details: Optional[Dict[str, Any]] = None):
        """Log a warning message."""
        self.log(LogLevel.WARNING, component, message, details)
    
    def error(self, component: str, message: str, details: Optional[Dict[str, Any]] = None):
        """Log an error message."""
        self.log(LogLevel.ERROR, component, message, details)
    
    def critical(self, component: str, message: str, details: Optional[Dict[str, Any]] = None):
        """Log a critical message."""
        self.log(LogLevel.CRITICAL, component, message, details)
    
    def log_metric(self, name: str, value: float, metric_type: MetricType, 
                   component: str, unit: Optional[str] = None, tags: Optional[Dict[str, str]] = None):
        """
        Log a metric value.
        
        Args:
            name: Name of the metric
            value: Value of the metric
            metric_type: Type of the metric
            component: Component generating the metric
            unit: Unit of measurement
            tags: Additional tags for the metric
        """
        metric = Metric(
            name=name,
            value=value,
            type=metric_type,
            component=component,
            unit=unit,
            tags=tags
        )
        
        self.metrics_queue.put(metric)
    
    def get_recent_logs(self, count: int = 50) -> List[LogEntry]:
        """Get the most recent log entries."""
        temp_list = []
        while not self.log_queue.empty():
            temp_list.append(self.log_queue.get())
        
        # Put items back in queue
        for item in temp_list:
            self.log_queue.put(item)
        
        # Return the last 'count' items
        return temp_list[-count:] if len(temp_list) > count else temp_list
    
    def get_recent_metrics(self, count: int = 50) -> List[Metric]:
        """Get the most recent metrics."""
        temp_list = []
        while not self.metrics_queue.empty():
            temp_list.append(self.metrics_queue.get())
        
        # Put items back in queue
        for item in temp_list:
            self.metrics_queue.put(item)
        
        # Return the last 'count' items
        return temp_list[-count:] if len(temp_list) > count else temp_list
    
    def export_logs_to_csv(self, filepath: str):
        """Export logs to a CSV file."""
        logs = self.get_recent_logs(count=10000)  # Get up to 10k logs
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['timestamp', 'timestamp_iso', 'level', 'component', 'message', 'details', 'thread_id']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for log_entry in logs:
                log_dict = log_entry.to_dict()
                # Convert details to JSON string for CSV
                log_dict['details'] = json.dumps(log_dict['details'])
                writer.writerow(log_dict)
    
    def export_metrics_to_csv(self, filepath: str):
        """Export metrics to a CSV file."""
        metrics = self.get_recent_metrics(count=10000)  # Get up to 10k metrics
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['name', 'value', 'type', 'component', 'timestamp', 'timestamp_iso', 'unit', 'tags']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for metric in metrics:
                metric_dict = metric.to_dict()
                # Convert tags to JSON string for CSV
                metric_dict['tags'] = json.dumps(metric_dict['tags'])
                writer.writerow(metric_dict)
    
    def get_system_uptime(self) -> float:
        """Get system uptime in seconds."""
        return time.time() - self.start_time
    
    def get_log_stats(self) -> Dict[str, int]:
        """Get statistics about logged events."""
        temp_logs = self.get_recent_logs(count=10000)
        
        stats = {
            "total_entries": len(temp_logs),
            "debug_count": 0,
            "info_count": 0,
            "warning_count": 0,
            "error_count": 0,
            "critical_count": 0
        }
        
        for log in temp_logs:
            stats[f"{log.level.value.lower()}_count"] += 1
        
        return stats


class SystemMonitor:
    """
    Monitors the VLA system's performance, health, and behavior.
    """
    
    def __init__(self, logger: VLALogger, metrics_interval: float = 1.0):
        """
        Initialize the system monitor.
        
        Args:
            logger: Logger instance to use for monitoring output
            metrics_interval: Interval in seconds to collect metrics
        """
        self.logger = logger
        self.metrics_interval = metrics_interval
        
        self.is_monitoring = False
        self.monitoring_thread = None
        
        # Performance metrics
        self.performance_metrics = {
            "command_processing_time": [],
            "vision_processing_time": [],
            "planning_time": [],
            "execution_time": [],
            "memory_usage": [],
            "cpu_usage": [],
        }
        
        # Safety metrics
        self.safety_metrics = {
            "safety_violations": 0,
            "emergency_stops": 0,
            "safe_execution_rate": 1.0,
        }
        
        # Resource metrics
        self.resource_metrics = {
            "battery_level": 1.0,
            "joint_temperatures": {},
            "processing_load": 0.0,
        }
        
        print("System Monitor initialized")
    
    def start_monitoring(self):
        """Start the monitoring thread."""
        if self.is_monitoring:
            self.logger.warning("SystemMonitor", "Monitoring already started")
            return
        
        self.is_monitoring = True
        self.monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        
        self.logger.info("SystemMonitor", "Monitoring started")
    
    def stop_monitoring(self):
        """Stop the monitoring thread."""
        self.is_monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=2.0)
        
        self.logger.info("SystemMonitor", "Monitoring stopped")
    
    def _monitoring_loop(self):
        """Main monitoring loop running in a separate thread."""
        self.logger.info("SystemMonitor", "Monitoring loop started")
        
        while self.is_monitoring:
            try:
                # Collect system metrics
                self._collect_system_metrics()
                
                # Check for anomalies
                self._check_anomalies()
                
                # Sleep until next collection
                time.sleep(self.metrics_interval)
                
            except Exception as e:
                self.logger.error("SystemMonitor", f"Error in monitoring loop: {e}")
                time.sleep(self.metrics_interval)
        
        self.logger.info("SystemMonitor", "Monitoring loop ended")
    
    def _collect_system_metrics(self):
        """Collect various system metrics."""
        timestamp = time.time()
        
        # Simulate collecting some metrics (in real system, these would come from sensors)
        import random
        
        # Performance metrics (simulated)
        cmd_proc_time = random.uniform(0.1, 2.0)
        vision_proc_time = random.uniform(0.05, 0.5)
        planning_time = random.uniform(0.2, 1.5)
        execution_time = random.uniform(0.5, 3.0)
        
        self.performance_metrics["command_processing_time"].append(cmd_proc_time)
        self.performance_metrics["vision_processing_time"].append(vision_proc_time)
        self.performance_metrics["planning_time"].append(planning_time)
        self.performance_metrics["execution_time"].append(execution_time)
        
        # Keep only last 100 values
        for key in self.performance_metrics:
            if len(self.performance_metrics[key]) > 100:
                self.performance_metrics[key] = self.performance_metrics[key][-100:]
        
        # Log performance metrics
        self.logger.log_metric(
            name="command_processing_time",
            value=cmd_proc_time,
            metric_type=MetricType.PERFORMANCE,
            component="CommandProcessor",
            unit="seconds"
        )
        
        self.logger.log_metric(
            name="vision_processing_time",
            value=vision_proc_time,
            metric_type=MetricType.PERFORMANCE,
            component="VisionSystem",
            unit="seconds"
        )
        
        # Resource metrics
        battery_level = max(0.0, min(1.0, self.resource_metrics["battery_level"] - random.uniform(0.0001, 0.0005)))
        self.resource_metrics["battery_level"] = battery_level
        
        self.logger.log_metric(
            name="battery_level",
            value=battery_level,
            metric_type=MetricType.RESOURCE,
            component="PowerSystem",
            unit="fraction"
        )
        
        if battery_level < 0.2:
            self.logger.warning("PowerSystem", f"Low battery: {battery_level:.1%}")
    
    def _check_anomalies(self):
        """Check for potential system anomalies."""
        # Check if battery is critically low
        if self.resource_metrics["battery_level"] < 0.1:
            self.logger.critical("PowerSystem", "Critically low battery", {
                "level": self.resource_metrics["battery_level"]
            })
        
        # Check if processing times are unusually high
        if self.performance_metrics["command_processing_time"]:
            avg_time = sum(self.performance_metrics["command_processing_time"]) / len(self.performance_metrics["command_processing_time"])
            if avg_time > 2.0:  # If average processing time is over 2 seconds
                self.logger.warning("Performance", f"High average command processing time: {avg_time:.2f}s", {
                    "average_time": avg_time,
                    "sample_size": len(self.performance_metrics["command_processing_time"])
                })
    
    def log_command_processed(self, command: str, processing_time: float, success: bool):
        """Log when a command is processed."""
        self.logger.info("CommandProcessor", f"Command processed: {command[:50]}{'...' if len(command) > 50 else ''}", {
            "processing_time": processing_time,
            "success": success
        })
        
        self.logger.log_metric(
            name="command_processing_time",
            value=processing_time,
            metric_type=MetricType.PERFORMANCE,
            component="CommandProcessor",
            unit="seconds",
            tags={"success": str(success)}
        )
    
    def log_vision_event(self, event: str, objects_detected: int = 0):
        """Log vision system events."""
        self.logger.info("VisionSystem", event, {
            "objects_detected": objects_detected
        })
    
    def log_planning_event(self, event: str, plan_steps: int = 0):
        """Log planning system events."""
        self.logger.info("PlanningSystem", event, {
            "plan_steps": plan_steps
        })
    
    def log_safety_event(self, event: str, severity: str = "info"):
        """Log safety-related events."""
        if severity == "warning":
            self.logger.warning("SafetySystem", event)
        elif severity == "error":
            self.logger.error("SafetySystem", event)
        elif severity == "critical":
            self.logger.critical("SafetySystem", event)
        else:
            self.logger.info("SafetySystem", event)
        
        # Update safety metrics
        if severity in ["warning", "error", "critical"]:
            self.safety_metrics["safety_violations"] += 1
    
    def log_interaction(self, user_id: str, interaction_type: str, content: str):
        """Log human-robot interaction events."""
        self.logger.info("InteractionSystem", f"User {user_id} {interaction_type}", {
            "content": content[:100] + ("..." if len(content) > 100 else "")
        })
        
        self.logger.log_metric(
            name="interaction_count",
            value=1,
            metric_type=MetricType.INTERACTION,
            component="InteractionSystem"
        )
    
    def get_performance_summary(self) -> Dict[str, float]:
        """Get a summary of performance metrics."""
        summary = {}
        
        for metric_name, values in self.performance_metrics.items():
            if values:
                summary[metric_name] = sum(values) / len(values)  # average
                summary[f"{metric_name}_max"] = max(values)
                summary[f"{metric_name}_min"] = min(values)
        
        return summary
    
    def get_safety_summary(self) -> Dict[str, Any]:
        """Get a summary of safety metrics."""
        return self.safety_metrics.copy()
    
    def get_resource_summary(self) -> Dict[str, Any]:
        """Get a summary of resource metrics."""
        return self.resource_metrics.copy()


class SystemMonitorDemo:
    """Demo class to showcase monitoring capabilities."""
    
    def __init__(self):
        self.vla_logger = VLALogger()
        self.system_monitor = SystemMonitor(self.vla_logger)
    
    def run_demo(self):
        """Run a demonstration of system monitoring."""
        print("System Monitoring Demo")
        print("=" * 30)
        
        # Start monitoring
        self.system_monitor.start_monitoring()
        
        # Simulate some system activity
        print("\n1. Simulating system activity...")
        for i in range(10):
            # Log different types of events
            if i % 3 == 0:
                self.vla_logger.info("Demo", f"Simulated event {i}")
            elif i % 3 == 1:
                self.vla_logger.warning("Demo", f"Simulated warning {i}")
            else:
                self.vla_logger.debug("Demo", f"Simulated debug {i}")
            
            # Log some metrics
            self.vla_logger.log_metric(
                name="demo_metric",
                value=i * 1.5,
                metric_type=MetricType.PERFORMANCE,
                component="DemoComponent",
                unit="units"
            )
            
            time.sleep(0.5)
        
        # Log a safety event
        self.system_monitor.log_safety_event("Potential collision detected", "warning")
        
        # Log an interaction
        self.system_monitor.log_interaction("user_001", "spoke", "Hello robot, please wave to me")
        
        # Show performance summary
        print("\n2. Performance Summary:")
        perf_summary = self.system_monitor.get_performance_summary()
        for key, value in perf_summary.items():
            print(f"   {key}: {value:.3f}")
        
        # Show safety summary
        print("\n3. Safety Summary:")
        safety_summary = self.system_monitor.get_safety_summary()
        for key, value in safety_summary.items():
            print(f"   {key}: {value}")
        
        # Show resource summary
        print("\n4. Resource Summary:")
        resource_summary = self.system_monitor.get_resource_summary()
        for key, value in resource_summary.items():
            print(f"   {key}: {value}")
        
        # Show log statistics
        print("\n5. Log Statistics:")
        log_stats = self.vla_logger.get_log_stats()
        for key, value in log_stats.items():
            print(f"   {key}: {value}")
        
        # Export logs to CSV (optional)
        print("\n6. Exporting logs to CSV...")
        self.vla_logger.export_logs_to_csv("logs/demo_logs.csv")
        self.vla_logger.export_metrics_to_csv("logs/demo_metrics.csv")
        print("   Logs and metrics exported to logs/ directory")
        
        # Stop monitoring
        self.system_monitor.stop_monitoring()
        
        print("\nSystem Monitoring Demo Completed!")


def main():
    """Main function to run system monitoring demo."""
    demo = SystemMonitorDemo()
    demo.run_demo()


if __name__ == "__main__":
    main()