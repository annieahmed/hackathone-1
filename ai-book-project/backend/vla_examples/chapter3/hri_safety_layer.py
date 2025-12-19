"""
Human-Robot Interaction Safety Layer for VLA Systems

This module implements a comprehensive safety layer specifically for 
human-robot interactions in Vision-Language-Action systems for humanoid robots.
"""

import time
import math
from typing import Dict, Any, List, Optional, Tuple, Callable
from dataclasses import dataclass
from enum import Enum
import threading


class SafetyViolationType(Enum):
    """Types of human-robot interaction safety violations."""
    TOO_CLOSE_PROXIMITY = "too_close_proximity"
    UNSAFE_SPEED_NEAR_HUMAN = "unsafe_speed_near_human"
    UNSAFE_MANIPULATION_NEAR_HUMAN = "unsafe_manipulation_near_human"
    IMPROPRIATE_CONTENT = "inappropriate_content"
    UNAUTHORIZED_PHYSICAL_CONTACT = "unauthorized_physical_contact"
    PRIVACY_VIOLATION = "privacy_violation"
    SOCIAL_NORM_VIOLATION = "social_norm_violation"
    EMERGENCY_SITUATION = "emergency_situation"


class InteractionSafetyLevel(Enum):
    """Safety levels for human-robot interactions."""
    NORMAL = "normal"
    CAUTION = "caution"
    WARNING = "warning"
    DANGER = "danger"
    EMERGENCY_STOP = "emergency_stop"


@dataclass
class HumanDetection:
    """Represents a detected human in the environment."""
    id: str
    x: float  # meters
    y: float  # meters
    z: float  # meters
    orientation: float  # radians (rotation around z-axis)
    velocity: Optional[Tuple[float, float]] = None  # vx, vy in m/s
    timestamp: float = time.time()
    confidence: float = 1.0
    
    def distance_to_robot(self, robot_x: float, robot_y: float) -> float:
        """Calculate distance from this human to the robot."""
        dx = self.x - robot_x
        dy = self.y - robot_y
        return math.sqrt(dx*dx + dy*dy)


@dataclass
class SafetyConstraint:
    """Represents a safety constraint for human-robot interaction."""
    name: str
    description: str
    check_function: Callable
    severity: InteractionSafetyLevel
    enabled: bool = True
    parameters: Optional[Dict[str, Any]] = None


class HRI_SafetyLayer:
    """
    Safety layer for human-robot interactions that monitors and enforces
    safety constraints during VLA system operation.
    """
    
    def __init__(self):
        """Initialize the HRI safety layer."""
        self.humans: Dict[str, HumanDetection] = {}
        self.robot_position = (0.0, 0.0, 0.0)  # x, y, z
        self.robot_velocity = (0.0, 0.0)  # vx, vy
        self.active_violations: List[Tuple[SafetyViolationType, str]] = []
        
        # Safety thresholds
        self.safety_thresholds = {
            "minimum_approach_distance": 0.8,      # meters
            "minimum_interaction_distance": 1.0,   # meters
            "maximum_approach_speed": 0.5,         # m/s
            "maximum_interaction_speed": 0.3,      # m/s
            "minimum_privacy_distance": 2.0,       # meters
            "maximum_gaze_duration": 5.0,          # seconds
        }
        
        # Safety constraints
        self.constraints = [
            SafetyConstraint(
                name="proximity_constraint",
                description="Maintain safe distance from humans",
                check_function=self._check_proximity,
                severity=InteractionSafetyLevel.DANGER,
                parameters={"minimum_distance": self.safety_thresholds["minimum_approach_distance"]}
            ),
            SafetyConstraint(
                name="velocity_constraint",
                description="Limit speed when near humans",
                check_function=self._check_velocity,
                severity=InteractionSafetyLevel.WARNING,
                parameters={"maximum_speed": self.safety_thresholds["maximum_approach_speed"]}
            ),
            SafetyConstraint(
                name="manipulation_constraint",
                description="Safe manipulation near humans",
                check_function=self._check_manipulation_safety,
                severity=InteractionSafetyLevel.DANGER,
                enabled=False  # Will be enabled when manipulation is happening
            ),
            SafetyConstraint(
                name="privacy_constraint",
                description="Respect human privacy zones",
                check_function=self._check_privacy,
                severity=InteractionSafetyLevel.WARNING,
                parameters={"minimum_distance": self.safety_thresholds["minimum_privacy_distance"]}
            )
        ]
        
        self.safety_enabled = True
        self.emergency_stop_issued = False
        self.interaction_log = []
        
        # Thread safety
        self._lock = threading.RLock()
        
        print("HRI Safety Layer initialized")
    
    def update_robot_position(self, x: float, y: float, z: float):
        """Update the robot's current position."""
        with self._lock:
            self.robot_position = (x, y, z)
    
    def update_robot_velocity(self, vx: float, vy: float):
        """Update the robot's current velocity."""
        with self._lock:
            self.robot_velocity = (vx, vy)
    
    def update_human_detections(self, humans: List[HumanDetection]):
        """Update the list of detected humans."""
        with self._lock:
            # Update existing humans or add new ones
            for human in humans:
                self.humans[human.id] = human
    
    def add_human(self, human: HumanDetection):
        """Add a single human to the detection list."""
        with self._lock:
            self.humans[human.id] = human
    
    def get_closest_human(self) -> Optional[HumanDetection]:
        """Get the closest human to the robot."""
        with self._lock:
            if not self.humans:
                return None
            
            robot_x, robot_y, _ = self.robot_position
            closest_human = None
            min_distance = float('inf')
            
            for human in self.humans.values():
                distance = human.distance_to_robot(robot_x, robot_y)
                if distance < min_distance:
                    min_distance = distance
                    closest_human = human
            
            return closest_human
    
    def _check_proximity(self, params: Optional[Dict[str, Any]]) -> Tuple[bool, Optional[str]]:
        """Check if robot is maintaining safe proximity to humans."""
        min_distance = params["minimum_distance"] if params and "minimum_distance" in params else 0.8
        
        robot_x, robot_y, _ = self.robot_position
        
        for human_id, human in self.humans.items():
            distance = human.distance_to_robot(robot_x, robot_y)
            if distance < min_distance:
                return False, f"Robot too close to human {human_id} at {distance:.2f}m (min: {min_distance}m)"
        
        return True, None
    
    def _check_velocity(self, params: Optional[Dict[str, Any]]) -> Tuple[bool, Optional[str]]:
        """Check if robot is moving at a safe speed near humans."""
        max_speed = params["maximum_speed"] if params and "maximum_speed" in params else 0.5
        robot_speed = math.sqrt(self.robot_velocity[0]**2 + self.robot_velocity[1]**2)
        
        # Only enforce if close to humans
        closest_human = self.get_closest_human()
        if closest_human:
            robot_x, robot_y, _ = self.robot_position
            distance = closest_human.distance_to_robot(robot_x, robot_y)
            
            if distance < 2.0 and robot_speed > max_speed:  # Within 2m of human
                return False, f"Robot moving too fast ({robot_speed:.2f} m/s) near human (max: {max_speed} m/s)"
        
        return True, None
    
    def _check_manipulation_safety(self, params: Optional[Dict[str, Any]]) -> Tuple[bool, Optional[str]]:
        """Check if robot manipulation is safe near humans."""
        # For this example, manipulation is considered unsafe if too close to humans
        robot_x, robot_y, _ = self.robot_position
        
        for human_id, human in self.humans.items():
            distance = human.distance_to_robot(robot_x, robot_y)
            if distance < 1.0:  # 1 meter threshold for manipulation safety
                return False, f"Cannot perform manipulation - human {human_id} too close ({distance:.2f}m)"
        
        return True, None
    
    def _check_privacy(self, params: Optional[Dict[str, Any]]) -> Tuple[bool, Optional[str]]:
        """Check if robot is respecting human privacy zones."""
        min_distance = params["minimum_distance"] if params and "minimum_distance" in params else 2.0
        
        robot_x, robot_y, _ = self.robot_position
        
        for human_id, human in self.humans.items():
            distance = human.distance_to_robot(robot_x, robot_y)
            if distance < min_distance:
                return False, f"Robot violating privacy space of human {human_id} at {distance:.2f}m (min: {min_distance}m)"
        
        return True, None
    
    def evaluate_safety(self) -> List[Tuple[SafetyViolationType, str, InteractionSafetyLevel]]:
        """
        Evaluate the current safety state by checking all constraints.
        
        Returns:
            List of violations with their types, descriptions, and severity levels
        """
        with self._lock:
            violations = []
            
            if not self.safety_enabled:
                return violations
            
            for constraint in self.constraints:
                if not constraint.enabled:
                    continue
                
                is_safe, violation_msg = constraint.check_function(constraint.parameters)
                
                if not is_safe:
                    # Determine violation type based on constraint name
                    violation_type = {
                        "proximity_constraint": SafetyViolationType.TOO_CLOSE_PROXIMITY,
                        "velocity_constraint": SafetyViolationType.UNSAFE_SPEED_NEAR_HUMAN,
                        "manipulation_constraint": SafetyViolationType.UNSAFE_MANIPULATION_NEAR_HUMAN,
                        "privacy_constraint": SafetyViolationType.PRIVACY_VIOLATION,
                    }.get(constraint.name, SafetyViolationType.EMERGENCY_SITUATION)
                    
                    violations.append((violation_type, violation_msg, constraint.severity))
        
            # Update active violations
            self.active_violations = [(v[0], v[1]) for v in violations]
            
            # Log violations
            for violation_type, msg in self.active_violations:
                self._log_interaction(f"Safety violation: {violation_type.value} - {msg}")
        
            return [(v[0], v[1], v[2]) for v in violations]
    
    def can_proceed_with_action(self, action_type: str, action_params: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Check if a specific action is safe to perform given current human positions.
        
        Args:
            action_type: Type of action to perform
            action_params: Parameters for the action
            
        Returns:
            Tuple of (can_proceed: bool, reason: str)
        """
        with self._lock:
            violations = self.evaluate_safety()
            
            # Check for critical violations that always stop execution
            critical_violations = [
                v for v in violations 
                if v[2] in [InteractionSafetyLevel.DANGER, InteractionSafetyLevel.EMERGENCY_STOP]
            ]
            
            if critical_violations:
                return False, f"Action blocked due to critical safety violations: {[v[1] for v in critical_violations]}"
            
            # Special handling for specific action types
            if action_type == "manipulation":
                # Enable manipulation-specific safety check
                manipulation_constraint = next(
                    (c for c in self.constraints if c.name == "manipulation_constraint"), 
                    None
                )
                if manipulation_constraint:
                    manipulation_constraint.enabled = True
                    is_safe, msg = manipulation_constraint.check_function(manipulation_constraint.parameters)
                    if not is_safe:
                        manipulation_constraint.enabled = False  # Disable after check
                        return False, msg
                    manipulation_constraint.enabled = False  # Disable after check
            
            # If we get here, action is allowed
            return True, "Action is safe to proceed"
    
    def trigger_emergency_stop(self) -> str:
        """Trigger an emergency stop for safety reasons."""
        with self._lock:
            self.emergency_stop_issued = True
            self.safety_enabled = False  # Disable safety checks while in emergency
            msg = "EMERGENCY STOP TRIGGERED - Safety override activated"
            
            self._log_interaction(msg)
            return msg
    
    def reset_emergency_stop(self):
        """Reset the emergency stop state."""
        with self._lock:
            self.emergency_stop_issued = False
            self.safety_enabled = True  # Re-enable safety checks
            self._log_interaction("Emergency stop reset, safety checks re-enabled")
    
    def enable_manipulation_safety(self):
        """Enable manipulation-specific safety checks."""
        manipulation_constraint = next(
            (c for c in self.constraints if c.name == "manipulation_constraint"), 
            None
        )
        if manipulation_constraint:
            manipulation_constraint.enabled = True
    
    def disable_manipulation_safety(self):
        """Disable manipulation-specific safety checks."""
        manipulation_constraint = next(
            (c for c in self.constraints if c.name == "manipulation_constraint"), 
            None
        )
        if manipulation_constraint:
            manipulation_constraint.enabled = False
    
    def get_safety_status(self) -> Dict[str, Any]:
        """Get the current safety status."""
        with self._lock:
            closest_human = self.get_closest_human()
            distance_to_closest = float('inf')
            if closest_human:
                robot_x, robot_y, _ = self.robot_position
                distance_to_closest = closest_human.distance_to_robot(robot_x, robot_y)
            
            violations = self.evaluate_safety()
            max_severity = InteractionSafetyLevel.NORMAL
            if violations:
                severity_order = {
                    InteractionSafetyLevel.NORMAL: 0,
                    InteractionSafetyLevel.CAUTION: 1,
                    InteractionSafetyLevel.WARNING: 2,
                    InteractionSafetyLevel.DANGER: 3,
                    InteractionSafetyLevel.EMERGENCY_STOP: 4
                }
                
                max_severity = max(
                    violations, 
                    key=lambda x: severity_order[x[2]]
                )[2]
            
            return {
                "safety_enabled": self.safety_enabled,
                "emergency_stop_issued": self.emergency_stop_issued,
                "human_count": len(self.humans),
                "closest_human_distance": distance_to_closest,
                "max_violation_severity": max_severity.value,
                "active_violations": len(violations),
                "robot_position": self.robot_position,
                "robot_velocity": self.robot_velocity,
                "timestamp": time.time()
            }
    
    def _log_interaction(self, message: str):
        """Log an interaction for monitoring purposes."""
        log_entry = {
            "timestamp": time.time(),
            "message": message,
            "robot_position": self.robot_position,
            "closest_human_count": len(self.humans)
        }
        # Keep last 100 log entries
        self.interaction_log = (self.interaction_log + [log_entry])[-100:]
    
    def get_interaction_log(self) -> List[Dict[str, Any]]:
        """Get the interaction log."""
        with self._lock:
            return self.interaction_log.copy()


class HRISafetyDemo:
    """Demo class to showcase HRI safety layer capabilities."""
    
    def __init__(self):
        self.safety_layer = HRI_SafetyLayer()
    
    def run_demo(self):
        """Run a demonstration of HRI safety features."""
        print("Human-Robot Interaction Safety Layer Demo")
        print("=" * 50)
        
        # 1. Set initial robot position
        print("\n1. Setting initial robot position:")
        self.safety_layer.update_robot_position(0.0, 0.0, 0.0)
        print("   Robot position set to (0.0, 0.0, 0.0)")
        
        # 2. Add some humans to the environment
        print("\n2. Adding humans to the environment:")
        
        # Add a human at a safe distance
        human1 = HumanDetection(
            id="human_001",
            x=2.0,
            y=1.5,
            z=0.0,
            orientation=0.0,
            confidence=0.9
        )
        self.safety_layer.add_human(human1)
        print("   Added human_001 at (2.0, 1.5) - safe distance")
        
        # Add a human very close to the robot
        human2 = HumanDetection(
            id="human_002",
            x=0.3,
            y=0.2,
            z=0.0,
            orientation=0.0,
            confidence=0.8
        )
        self.safety_layer.add_human(human2)
        print("   Added human_002 at (0.3, 0.2) - too close!")
        
        # 3. Check safety status
        print("\n3. Checking safety status:")
        status = self.safety_layer.get_safety_status()
        print(f"   Safety enabled: {status['safety_enabled']}")
        print(f"   Emergency stop issued: {status['emergency_stop_issued']}")
        print(f"   Human count: {status['human_count']}")
        print(f"   Closest human distance: {status['closest_human_distance']:.2f}m")
        print(f"   Max violation severity: {status['max_violation_severity']}")
        print(f"   Active violations: {status['active_violations']}")
        
        # 4. Evaluate specific safety constraints
        print("\n4. Evaluating safety constraints:")
        violations = self.safety_layer.evaluate_safety()
        for violation_type, message, severity in violations:
            print(f"   {severity.value.upper()}: {message}")
        
        # 5. Test action safety check
        print("\n5. Testing action safety:")
        
        # Test a navigation action that should be blocked
        can_proceed, reason = self.safety_layer.can_proceed_with_action(
            "navigate", 
            {"target": (0.5, 0.5)}
        )
        print(f"   Navigate to (0.5, 0.5): {can_proceed}, Reason: {reason}")
        
        # Test a safe action
        can_proceed, reason = self.safety_layer.can_proceed_with_action(
            "speak", 
            {"text": "Hello"}
        )
        print(f"   Speak action: {can_proceed}, Reason: {reason}")
        
        # 6. Test manipulation safety
        print("\n6. Testing manipulation safety:")
        self.safety_layer.enable_manipulation_safety()
        
        can_proceed, reason = self.safety_layer.can_proceed_with_action(
            "manipulation", 
            {"object": "red_cup", "action": "grasp"}
        )
        print(f"   Manipulation action: {can_proceed}, Reason: {reason}")
        
        self.safety_layer.disable_manipulation_safety()
        
        # 7. Move robot away to reduce violations
        print("\n7. Moving robot to safer position:")
        self.safety_layer.update_robot_position(3.0, 3.0, 0.0)
        
        # Check safety again
        status = self.safety_layer.get_safety_status()
        print(f"   New closest human distance: {status['closest_human_distance']:.2f}m")
        
        violations = self.safety_layer.evaluate_safety()
        print(f"   Active violations after move: {len(violations)}")
        
        # 8. Demonstrate emergency stop
        print("\n8. Demonstrating emergency stop:")
        emergency_msg = self.safety_layer.trigger_emergency_stop()
        print(f"   {emergency_msg}")
        
        status = self.safety_layer.get_safety_status()
        print(f"   Safety enabled after emergency: {status['safety_enabled']}")
        
        # Reset emergency
        self.safety_layer.reset_emergency_stop()
        status = self.safety_layer.get_safety_status()
        print(f"   Safety enabled after reset: {status['safety_enabled']}")
        
        # 9. Show interaction log
        print("\n9. Recent interaction log:")
        log = self.safety_layer.get_interaction_log()
        for entry in log[-5:]:  # Show last 5 entries
            print(f"   {time.strftime('%H:%M:%S', time.localtime(entry['timestamp']))} - {entry['message']}")
        
        print("\nHRI Safety Layer Demo Completed!")


def main():
    """Main function to run HRI safety demo."""
    demo = HRISafetyDemo()
    demo.run_demo()


if __name__ == "__main__":
    main()