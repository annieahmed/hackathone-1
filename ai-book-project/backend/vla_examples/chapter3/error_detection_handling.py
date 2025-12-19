"""
Comprehensive Error Detection and Handling for VLA Systems in Humanoid Robotics

This module implements comprehensive error detection and handling mechanisms
for Vision-Language-Action systems, ensuring robust operation in real-world scenarios.
"""

import time
import threading
import traceback
from typing import Dict, Any, List, Optional, Callable, Tuple, Union
from dataclasses import dataclass
from enum import Enum
import logging
import json
import queue
from datetime import datetime


class ErrorSeverity(Enum):
    """Severity levels for errors."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ErrorType(Enum):
    """Types of errors that can be detected."""
    # Perception errors
    AUDIO_PROCESSING_ERROR = "audio_processing_error"
    VISUAL_PROCESSING_ERROR = "visual_processing_error"
    SENSOR_FAILURE = "sensor_failure"
    
    # Language understanding errors
    COMMAND_UNDERSTANDING_ERROR = "command_understanding_error"
    AMBIGUOUS_COMMAND = "ambiguous_command"
    UNSUPPORTED_COMMAND = "unsupported_command"
    
    # Planning errors
    PLAN_GENERATION_ERROR = "plan_generation_error"
    INFEASIBLE_PLAN = "infeasible_plan"
    UNSAFE_PLAN = "unsafe_plan"
    
    # Execution errors
    ACTION_EXECUTION_ERROR = "action_execution_error"
    ROBOT_Hardware_ERROR = "robot_hardware_error"
    NAVIGATION_ERROR = "navigation_error"
    MANIPULATION_ERROR = "manipulation_error"
    
    # System errors
    COMMUNICATION_ERROR = "communication_error"
    RESOURCE_LIMIT_ERROR = "resource_limit_error"
    TIMEOUT_ERROR = "timeout_error"
    
    # Safety errors
    SAFETY_VIOLATION = "safety_violation"
    EMERGENCY_STOP = "emergency_stop"


@dataclass
class ErrorReport:
    """Represents a detected error."""
    error_type: ErrorType
    severity: ErrorSeverity
    component: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: float = time.time()
    error_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert error report to dictionary."""
        return {
            "error_id": self.error_id,
            "error_type": self.error_type.value,
            "severity": self.severity.value,
            "component": self.component,
            "message": self.message,
            "details": self.details or {},
            "context": self.context or {},
            "timestamp": self.timestamp,
            "timestamp_iso": datetime.fromtimestamp(self.timestamp).isoformat()
        }


class ErrorHandler:
    """
    Handles error responses and recovery actions based on error types and severity.
    """
    
    def __init__(self):
        """Initialize the error handler."""
        self.recovery_strategies = self._initialize_recovery_strategies()
        self.error_callbacks = {}
        self.default_error_callback = self._default_error_callback
    
    def _initialize_recovery_strategies(self) -> Dict[Tuple[ErrorType, ErrorSeverity], Callable]:
        """Initialize default recovery strategies for different error types and severities."""
        strategies = {
            # Low severity errors - often just logging
            (ErrorType.AUDIO_PROCESSING_ERROR, ErrorSeverity.LOW): self._handle_low_audio_error,
            (ErrorType.VISUAL_PROCESSING_ERROR, ErrorSeverity.LOW): self._handle_low_visual_error,
            
            # Medium severity - retries or alternatives
            (ErrorType.AUDIO_PROCESSING_ERROR, ErrorSeverity.MEDIUM): self._handle_medium_audio_error,
            (ErrorType.COMMAND_UNDERSTANDING_ERROR, ErrorSeverity.MEDIUM): self._handle_command_error,
            (ErrorType.NAVIGATION_ERROR, ErrorSeverity.MEDIUM): self._handle_navigation_error,
            
            # High severity - significant intervention needed
            (ErrorType.ROBOT_Hardware_ERROR, ErrorSeverity.HIGH): self._handle_hardware_error,
            (ErrorType.INFEASIBLE_PLAN, ErrorSeverity.HIGH): self._handle_infeasible_plan,
            (ErrorType.SAFETY_VIOLATION, ErrorSeverity.HIGH): self._handle_safety_violation,
            
            # Critical severity - emergency responses
            (ErrorType.EMERGENCY_STOP, ErrorSeverity.CRITICAL): self._handle_emergency_stop,
            (ErrorType.SAFETY_VIOLATION, ErrorSeverity.CRITICAL): self._handle_critical_safety,
        }
        
        return strategies
    
    def _default_error_callback(self, error_report: ErrorReport):
        """Default callback for unhandled errors."""
        print(f"Unhandled {error_report.severity.value} error in {error_report.component}: {error_report.message}")
    
    def _handle_low_audio_error(self, error_report: ErrorReport) -> bool:
        """Handle low severity audio processing errors."""
        print(f"Low severity audio error: {error_report.message}")
        # For low severity, just log and continue
        return True  # Indicate recovery was successful
    
    def _handle_low_visual_error(self, error_report: ErrorReport) -> bool:
        """Handle low severity visual processing errors."""
        print(f"Low severity visual error: {error_report.message}")
        # For low severity, just log and continue
        return True
    
    def _handle_medium_audio_error(self, error_report: ErrorReport) -> bool:
        """Handle medium severity audio processing errors."""
        print(f"Medium severity audio error: {error_report.message}")
        # Try to reinitialize audio processing
        # In a real implementation, this might involve reconfiguring audio devices
        return True
    
    def _handle_command_error(self, error_report: ErrorReport) -> bool:
        """Handle command understanding errors."""
        print(f"Command understanding error: {error_report.message}")
        # Ask for clarification or provide suggestions
        return True
    
    def _handle_navigation_error(self, error_report: ErrorReport) -> bool:
        """Handle navigation errors."""
        print(f"Navigation error: {error_report.message}")
        # Stop robot, replan, or use alternative path
        return True
    
    def _handle_hardware_error(self, error_report: ErrorReport) -> bool:
        """Handle robot hardware errors."""
        print(f"Hardware error: {error_report.message}")
        # Stop robot movement, alert operator, possibly switch to safe mode
        return True
    
    def _handle_infeasible_plan(self, error_report: ErrorReport) -> bool:
        """Handle infeasible plan errors."""
        print(f"Infeasible plan error: {error_report.message}")
        # Request new plan with different constraints
        return True
    
    def _handle_safety_violation(self, error_report: ErrorReport) -> bool:
        """Handle safety violation errors."""
        print(f"SAFETY VIOLATION: {error_report.message}")
        # Stop all robot motion, alert operator, possibly enter safety mode
        return True
    
    def _handle_emergency_stop(self, error_report: ErrorReport) -> bool:
        """Handle emergency stop errors."""
        print(f"EMERGENCY STOP: {error_report.message}")
        # Immediately halt all robot systems
        return True
    
    def _handle_critical_safety(self, error_report: ErrorReport) -> bool:
        """Handle critical safety violations."""
        print(f"CRITICAL SAFETY VIOLATION: {error_report.message}")
        # Activate all safety measures
        return True
    
    def handle_error(self, error_report: ErrorReport) -> bool:
        """
        Handle an error using appropriate recovery strategy.
        
        Args:
            error_report: The error to handle
            
        Returns:
            True if recovery was successful, False otherwise
        """
        # Look for specific strategy based on error type and severity
        strategy_key = (error_report.error_type, error_report.severity)
        strategy = self.recovery_strategies.get(strategy_key)
        
        if strategy is None:
            # Use default strategy
            strategy = self.default_error_callback
        
        try:
            return strategy(error_report)
        except Exception as e:
            print(f"Error in error handling for {error_report.error_type.value}: {e}")
            return False
    
    def add_error_callback(self, error_type: ErrorType, callback: Callable[[ErrorReport], bool]):
        """Add a callback for a specific error type."""
        self.error_callbacks[error_type] = callback


class ErrorDetector:
    """
    Detects various types of errors in the VLA system.
    """
    
    def __init__(self, error_callback: Optional[Callable[[ErrorReport], None]] = None):
        """
        Initialize the error detector.
        
        Args:
            error_callback: Optional callback to call when errors are detected
        """
        self.error_callback = error_callback
        self.detected_errors: List[ErrorReport] = []
        self.error_history = queue.Queue(maxsize=1000)  # Only keep last 1000 errors
        
        # Thresholds for different types of errors
        self.thresholds = {
            "audio_snr_min": 10,  # minimum signal-to-noise ratio
            "vision_detection_confidence_min": 0.5,  # minimum detection confidence
            "command_understanding_confidence_min": 0.7,  # minimum understanding confidence
            "plan_safety_threshold": 0.5,  # minimum plan safety score
            "execution_timeout": 30.0,  # maximum execution time in seconds
            "cpu_usage_threshold": 0.9,  # maximum CPU usage before resource error
        }
        
        print("Error Detector initialized")
    
    def detect_audio_processing_error(self, audio_data: Any, context: Optional[Dict[str, Any]] = None) -> Optional[ErrorReport]:
        """
        Detect errors in audio processing.
        
        Args:
            audio_data: The audio data being processed
            context: Additional context for error detection
            
        Returns:
            Error report if error detected, None otherwise
        """
        # Check if audio data is empty or invalid
        if audio_data is None or (hasattr(audio_data, '__len__') and len(audio_data) == 0):
            error_report = ErrorReport(
                error_type=ErrorType.AUDIO_PROCESSING_ERROR,
                severity=ErrorSeverity.HIGH,
                component="AudioProcessing",
                message="No audio data received",
                context=context
            )
            return self._report_detected_error(error_report)
        
        # Check for low signal-to-noise ratio (simulated)
        if context and context.get("audio_snr", 20) < self.thresholds["audio_snr_min"]:
            error_report = ErrorReport(
                error_type=ErrorType.AUDIO_PROCESSING_ERROR,
                severity=ErrorSeverity.MEDIUM,
                component="AudioProcessing",
                message=f"Low audio signal-to-noise ratio: {context['audio_snr']:.2f}",
                details={"current_snr": context["audio_snr"], "threshold": self.thresholds["audio_snr_min"]},
                context=context
            )
            return self._report_detected_error(error_report)
        
        return None
    
    def detect_visual_processing_error(self, detection_results: List, context: Optional[Dict[str, Any]] = None) -> Optional[ErrorReport]:
        """
        Detect errors in visual processing.
        
        Args:
            detection_results: Results from visual processing
            context: Additional context for error detection
            
        Returns:
            Error report if error detected, None otherwise
        """
        # Check for low confidence detections
        for detection in detection_results:
            confidence = getattr(detection, 'confidence', 1.0)  # assuming detection has confidence attribute
            if confidence < self.thresholds["vision_detection_confidence_min"]:
                error_report = ErrorReport(
                    error_type=ErrorType.VISUAL_PROCESSING_ERROR,
                    severity=ErrorSeverity.MEDIUM,
                    component="VisionProcessing",
                    message=f"Low confidence detection: {confidence:.2f}",
                    details={
                        "confidence": confidence,
                        "threshold": self.thresholds["vision_detection_confidence_min"]
                    },
                    context=context
                )
                return self._report_detected_error(error_report)
        
        # Check if no objects were detected when some were expected
        if len(detection_results) == 0 and context and context.get("expected_objects", 0) > 0:
            error_report = ErrorReport(
                error_type=ErrorType.VISUAL_PROCESSING_ERROR,
                severity=ErrorSeverity.MEDIUM,
                component="VisionProcessing",
                message="No objects detected when objects were expected",
                details={
                    "objects_detected": len(detection_results),
                    "expected_objects": context.get("expected_objects", 0)
                },
                context=context
            )
            return self._report_detected_error(error_report)
        
        return None
    
    def detect_command_understanding_error(self, command: str, understanding_confidence: float, 
                                         context: Optional[Dict[str, Any]] = None) -> Optional[ErrorReport]:
        """
        Detect errors in command understanding.
        
        Args:
            command: The command being understood
            understanding_confidence: Confidence in the understanding
            context: Additional context for error detection
            
        Returns:
            Error report if error detected, None otherwise
        """
        if understanding_confidence < self.thresholds["command_understanding_confidence_min"]:
            error_report = ErrorReport(
                error_type=ErrorType.COMMAND_UNDERSTANDING_ERROR,
                severity=ErrorSeverity.MEDIUM,
                component="LanguageUnderstanding",
                message=f"Low command understanding confidence: {understanding_confidence:.2f}",
                details={
                    "command": command[:100] + ("..." if len(command) > 100 else ""),  # Truncate long commands
                    "confidence": understanding_confidence,
                    "threshold": self.thresholds["command_understanding_confidence_min"]
                },
                context=context
            )
            return self._report_detected_error(error_report)
        
        # Check for ambiguous commands
        if command.lower().strip() in ["it", "that", "there", "the thing"] and context and len(context.get("available_objects", [])) > 1:
            error_report = ErrorReport(
                error_type=ErrorType.AMBIGUOUS_COMMAND,
                severity=ErrorSeverity.MEDIUM,
                component="LanguageUnderstanding",
                message="Ambiguous command that could refer to multiple objects",
                details={
                    "command": command,
                    "available_objects_count": len(context.get("available_objects", []))
                },
                context=context
            )
            return self._report_detected_error(error_report)
        
        return None
    
    def detect_plan_error(self, plan, context: Optional[Dict[str, Any]] = None) -> Optional[ErrorReport]:
        """
        Detect errors in plan generation.
        
        Args:
            plan: The generated plan
            context: Additional context for error detection
            
        Returns:
            Error report if error detected, None otherwise
        """
        # This is a simplified check - in real implementation, this would check multiple plan aspects
        if plan is None:
            error_report = ErrorReport(
                error_type=ErrorType.PLAN_GENERATION_ERROR,
                severity=ErrorSeverity.HIGH,
                component="PlanningSystem",
                message="Plan generation failed - no plan generated",
                context=context
            )
            return self._report_detected_error(error_report)
        
        # Check plan safety score if available
        if hasattr(plan, 'safety_score') and plan.safety_score < self.thresholds["plan_safety_threshold"]:
            error_report = ErrorReport(
                error_type=ErrorType.UNSAFE_PLAN,
                severity=ErrorSeverity.HIGH,
                component="PlanningSystem",
                message=f"Plan safety score too low: {plan.safety_score:.2f}",
                details={
                    "safety_score": plan.safety_score,
                    "threshold": self.thresholds["plan_safety_threshold"]
                },
                context=context
            )
            return self._report_detected_error(error_report)
        
        # Check plan feasibility if available
        if hasattr(plan, 'steps') and len(plan.steps) == 0:
            error_report = ErrorReport(
                error_type=ErrorType.INFEASIBLE_PLAN,
                severity=ErrorSeverity.HIGH,
                component="PlanningSystem",
                message="Plan is empty - no steps to execute",
                context=context
            )
            return self._report_detected_error(error_report)
        
        return None
    
    def detect_execution_error(self, action_result: Any, expected_result: Any, 
                             execution_time: float, context: Optional[Dict[str, Any]] = None) -> Optional[ErrorReport]:
        """
        Detect errors in action execution.
        
        Args:
            action_result: Result of the action execution
            expected_result: Expected result of the action
            execution_time: Time taken for execution
            context: Additional context for error detection
            
        Returns:
            Error report if error detected, None otherwise
        """
        # Check for timeout
        if execution_time > self.thresholds["execution_timeout"]:
            error_report = ErrorReport(
                error_type=ErrorType.TIMEOUT_ERROR,
                severity=ErrorSeverity.HIGH,
                component="ExecutionSystem",
                message=f"Action execution timeout: {execution_time:.2f}s",
                details={
                    "execution_time": execution_time,
                    "timeout_threshold": self.thresholds["execution_timeout"]
                },
                context=context
            )
            return self._report_detected_error(error_report)
        
        # Check for failed action execution (simplified check)
        success = getattr(action_result, 'success', False) if action_result else False
        if not success:
            error_report = ErrorReport(
                error_type=ErrorType.ACTION_EXECUTION_ERROR,
                severity=ErrorSeverity.HIGH,
                component="ExecutionSystem",
                message="Action execution failed",
                details={
                    "action_result": str(action_result)[:100] if action_result else "None",
                    "execution_time": execution_time
                },
                context=context
            )
            return self._report_detected_error(error_report)
        
        return None
    
    def detect_safety_violations(self, current_state: Dict[str, Any], 
                               context: Optional[Dict[str, Any]] = None) -> List[ErrorReport]:
        """
        Detect safety violations in the current system state.
        
        Args:
            current_state: Current state of the system
            context: Additional context for error detection
            
        Returns:
            List of error reports for detected safety violations
        """
        violations = []
        
        # Check if robot is in collision course with humans
        robot_pos = current_state.get("robot_position", {})
        humans = current_state.get("detected_humans", [])
        
        for human in humans:
            dx = robot_pos.get("x", 0) - human.get("x", 0)
            dy = robot_pos.get("y", 0) - human.get("y", 0)
            distance = (dx*dx + dy*dy) ** 0.5
            
            # If too close to human (less than 0.5m), consider it a safety violation
            if distance < 0.5:
                error_report = ErrorReport(
                    error_type=ErrorType.SAFETY_VIOLATION,
                    severity=ErrorSeverity.HIGH,
                    component="SafetySystem",
                    message=f"Robot too close to human: {distance:.2f}m",
                    details={
                        "distance": distance,
                        "safe_distance": 0.5,
                        "human_position": human,
                        "robot_position": robot_pos
                    },
                    context=context
                )
                violations.append(self._report_detected_error(error_report))
        
        # Check battery level
        battery_level = current_state.get("battery_level", 1.0)
        if battery_level < 0.05:  # Less than 5%
            error_report = ErrorReport(
                error_type=ErrorType.RESOURCE_LIMIT_ERROR,
                severity=ErrorSeverity.MEDIUM,
                component="PowerSystem",
                message=f"Critical battery level: {battery_level:.1%}",
                details={"battery_level": battery_level},
                context=context
            )
            violations.append(self._report_detected_error(error_report))
        
        return violations
    
    def _report_detected_error(self, error_report: ErrorReport) -> ErrorReport:
        """
        Report a detected error to the error handler.
        
        Args:
            error_report: The error that was detected
            
        Returns:
            The same error report that was passed in
        """
        # Add timestamp if not already set
        if not error_report.timestamp:
            error_report.timestamp = time.time()
        
        # Add a unique ID if not already set
        if not error_report.error_id:
            error_report.error_id = f"error_{int(error_report.timestamp * 1000000)}"
        
        # Add to detected errors and history
        self.detected_errors.append(error_report)
        try:
            self.error_history.put_nowait(error_report)
        except:
            # If the queue is full, just continue (oldest item is automatically discarded)
            pass
        
        # Call the error callback if provided
        if self.error_callback:
            self.error_callback(error_report)
        
        return error_report
    
    def get_error_history(self) -> List[ErrorReport]:
        """Get the history of detected errors."""
        temp_list = []
        while not self.error_history.empty():
            temp_list.append(self.error_history.get())
        
        # Put items back in queue
        for item in temp_list:
            try:
                self.error_history.put_nowait(item)
            except:
                # If the queue is full, just continue
                pass
        
        return temp_list


class ErrorManager:
    """
    Manages the entire error detection and handling pipeline.
    """
    
    def __init__(self):
        """Initialize the error manager."""
        self.error_detector = ErrorDetector(self._handle_detected_error)
        self.error_handler = ErrorHandler()
        self.active_errors: List[ErrorReport] = []
        
        # Thread safety
        self.lock = threading.RLock()
        
        print("Error Manager initialized")
    
    def _handle_detected_error(self, error_report: ErrorReport):
        """Internal callback for handling detected errors."""
        # Add to active errors list
        with self.lock:
            self.active_errors.append(error_report)
        
        # Handle the error
        success = self.error_handler.handle_error(error_report)
        
        if not success:
            print(f"Error handling failed for {error_report.error_type.value}")
        
        return success
    
    def monitor_system_state(self, state: Dict[str, Any]) -> List[ErrorReport]:
        """
        Monitor a system state for safety violations.
        
        Args:
            state: Current system state to monitor
            
        Returns:
            List of detected errors
        """
        violations = self.error_detector.detect_safety_violations(state)
        return violations
    
    def check_command_understanding(self, command: str, confidence: float, context: Optional[Dict] = None) -> Optional[ErrorReport]:
        """
        Check if there are errors in command understanding.
        
        Args:
            command: The command to check
            confidence: Understanding confidence level
            context: Additional context
            
        Returns:
            Error report if error detected, None otherwise
        """
        return self.error_detector.detect_command_understanding_error(command, confidence, context)
    
    def check_plan_validity(self, plan, context: Optional[Dict] = None) -> Optional[ErrorReport]:
        """
        Check if a plan is valid and safe.
        
        Args:
            plan: The plan to check
            context: Additional context
            
        Returns:
            Error report if error detected, None otherwise
        """
        return self.error_detector.detect_plan_error(plan, context)
    
    def check_execution_result(self, result: Any, expected: Any, execution_time: float, 
                             context: Optional[Dict] = None) -> Optional[ErrorReport]:
        """
        Check if an execution result is as expected.
        
        Args:
            result: Actual execution result
            expected: Expected execution result
            execution_time: Time taken for execution
            context: Additional context
            
        Returns:
            Error report if error detected, None otherwise
        """
        return self.error_detector.detect_execution_error(result, expected, execution_time, context)
    
    def get_active_errors(self) -> List[ErrorReport]:
        """Get currently active errors."""
        with self.lock:
            return self.active_errors.copy()
    
    def clear_error(self, error_id: str):
        """Clear a specific error by ID."""
        with self.lock:
            self.active_errors = [e for e in self.active_errors if e.error_id != error_id]
    
    def clear_all_errors(self):
        """Clear all active errors."""
        with self.lock:
            self.active_errors = []


class ErrorHandlingDemo:
    """Demo class to showcase error detection and handling capabilities."""
    
    def __init__(self):
        self.error_manager = ErrorManager()
    
    def run_demo(self):
        """Run a demonstration of error detection and handling."""
        print("Error Detection and Handling Demo")
        print("=" * 40)
        
        # 1. Simulate command understanding with low confidence
        print("\n1. Testing low confidence command understanding:")
        error = self.error_manager.check_command_understanding(
            "Pick up that thing over there", 
            0.3,  # Low confidence
            {"available_objects": ["red cup", "blue book"]}
        )
        if error:
            print(f"   Detected: {error.message}")
        
        # 2. Simulate plan with low safety score
        print("\n2. Testing unsafe plan:")
        class MockPlan:
            def __init__(self, safety_score, steps):
                self.safety_score = safety_score
                self.steps = steps
        
        unsafe_plan = MockPlan(safety_score=0.2, steps=[])
        error = self.error_manager.check_plan_validity(unsafe_plan)
        if error:
            print(f"   Detected: {error.message}")
        
        # 3. Simulate execution timeout
        print("\n3. Testing execution timeout:")
        error = self.error_manager.check_execution_result(
            result=None, 
            expected="some result", 
            execution_time=45.0  # Exceeds timeout threshold
        )
        if error:
            print(f"   Detected: {error.message}")
        
        # 4. Simulate safety violations in system state
        print("\n4. Testing safety violations:")
        state_with_violations = {
            "robot_position": {"x": 1.0, "y": 1.0, "z": 0.0},
            "detected_humans": [
                {"x": 1.2, "y": 1.1, "z": 0.0},  # Very close to robot
                {"x": 5.0, "y": 5.0, "z": 0.0}
            ],
            "battery_level": 0.02  # Very low battery
        }
        
        violations = self.error_manager.monitor_system_state(state_with_violations)
        for violation in violations:
            print(f"   Detected: {violation.message}")
        
        # 5. Show active errors
        print("\n5. Active errors:")
        active_errors = self.error_manager.get_active_errors()
        for error in active_errors:
            print(f"   {error.severity.value.upper()} - {error.component}: {error.message}")
        
        # 6. Simulate normal operation (no errors)
        print("\n6. Testing normal operation (should detect no errors):")
        normal_error = self.error_manager.check_command_understanding(
            "Move forward slowly",
            0.9,  # High confidence
        )
        if not normal_error:
            print("   No errors detected (as expected)")
        
        print("\nError Detection and Handling Demo Completed!")


def main():
    """Main function to run error handling demo."""
    demo = ErrorHandlingDemo()
    demo.run_demo()


if __name__ == "__main__":
    main()