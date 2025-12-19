"""
State Management for VLA Systems in Humanoid Robotics

This module implements comprehensive state management for Vision-Language-Action
systems, managing both the robot's physical state and the system's operational state.
"""

import time
import threading
import json
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import copy
import queue


class RobotState(Enum):
    """Physical states of the humanoid robot."""
    IDLE = "idle"
    MOVING = "moving"
    MANIPULATING = "manipulating"
    SPEAKING = "speaking"
    LISTENING = "listening"
    ERROR = "error"
    SAFETY_LOCKOUT = "safety_lockout"
    CHARGING = "charging"


class SystemState(Enum):
    """Operational states of the VLA system."""
    INITIALIZING = "initializing"
    READY = "ready"
    PROCESSING_COMMAND = "processing_command"
    EXECUTING_ACTION = "executing_action"
    WAITING_FOR_INPUT = "waiting_for_input"
    SAFETY_OVERRIDE = "safety_override"
    MAINTENANCE = "maintenance"


@dataclass
class JointState:
    """Represents the state of a robot joint."""
    name: str
    position: float  # in radians
    velocity: float  # in rad/s
    effort: float    # in Nm
    timestamp: float = time.time()


@dataclass
class RobotPosition:
    """Represents the robot's position in space."""
    x: float  # meters
    y: float  # meters
    z: float  # meters
    rotation_w: float  # quaternion w
    rotation_x: float  # quaternion x
    rotation_y: float  # quaternion y
    rotation_z: float  # quaternion z
    timestamp: float = time.time()


@dataclass
class BatteryState:
    """Represents the robot's battery state."""
    level: float  # percentage (0.0 to 1.0)
    is_charging: bool = False
    time_remaining: Optional[float] = None  # seconds
    timestamp: float = time.time()


@dataclass
class ObjectState:
    """Represents the state of an object in the environment."""
    id: str
    label: str
    position_x: float  # meters
    position_y: float  # meters
    position_z: float  # meters
    is_grasped: bool = False
    is_movable: bool = True
    confidence: float = 1.0  # detection confidence
    timestamp: float = time.time()


@dataclass
class TaskState:
    """Represents the state of a current task."""
    id: str
    description: str
    status: str  # "pending", "running", "completed", "failed", "cancelled"
    progress: float  # 0.0 to 1.0
    start_time: float
    estimated_duration: Optional[float] = None
    current_step: str = ""
    dependencies: List[str] = None
    timestamp: float = time.time()
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []


@dataclass
class InteractionState:
    """Represents the state of human-robot interaction."""
    current_user: Optional[str] = None
    interaction_mode: str = "autonomous"  # "autonomous", "guided", "supervised"
    last_interaction_time: Optional[float] = None
    current_topic: Optional[str] = None
    conversation_history: List[Dict[str, str]] = None
    timestamp: float = time.time()
    
    def __post_init__(self):
        if self.conversation_history is None:
            self.conversation_history = []


class StateManager:
    """
    Manages all states in the VLA system including robot state,
    system state, environmental state, and interaction state.
    """
    
    def __init__(self, history_size: int = 100):
        """
        Initialize the state manager.
        
        Args:
            history_size: Maximum number of state history entries to keep
        """
        self.history_size = history_size
        
        # Current states
        self.robot_state = RobotState.IDLE
        self.system_state = SystemState.INITIALIZING
        self.robot_position = RobotPosition(0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0)
        self.joint_states: Dict[str, JointState] = {}
        self.battery_state = BatteryState(level=0.8, is_charging=False)
        self.object_states: Dict[str, ObjectState] = {}
        self.task_state: Optional[TaskState] = None
        self.interaction_state = InteractionState()
        
        # State history
        self.state_history = queue.deque(maxlen=history_size)
        
        # Lock for thread safety
        self._lock = threading.RLock()
        
        # State change callbacks
        self.state_change_callbacks: List[Callable] = []
        
        # Initialize joint states with default values
        self._initialize_joint_states()
        
        # Mark as ready
        self.system_state = SystemState.READY
        self._log_state_change("system_state", SystemState.INITIALIZING.value, SystemState.READY.value)
        
        print("State Manager initialized")
    
    def _initialize_joint_states(self):
        """Initialize default joint states for a humanoid robot."""
        joint_names = [
            "head_pan", "head_tilt",
            "left_shoulder_pitch", "left_shoulder_roll", "left_elbow", "left_wrist",
            "right_shoulder_pitch", "right_shoulder_roll", "right_elbow", "right_wrist",
            "left_hip_pitch", "left_hip_roll", "left_knee", "left_ankle",
            "right_hip_pitch", "right_hip_roll", "right_knee", "right_ankle"
        ]
        
        for joint_name in joint_names:
            self.joint_states[joint_name] = JointState(
                name=joint_name,
                position=0.0,
                velocity=0.0,
                effort=0.0
            )
    
    def add_state_change_callback(self, callback: Callable[[str, Any, Any], None]):
        """
        Add a callback to be called when any state changes.
        
        Args:
            callback: Function to call when state changes (state_name, old_value, new_value)
        """
        self.state_change_callbacks.append(callback)
    
    def _log_state_change(self, state_name: str, old_value: Any, new_value: Any):
        """Log a state change and notify callbacks."""
        with self._lock:
            # Notify callbacks
            for callback in self.state_change_callbacks:
                try:
                    callback(state_name, old_value, new_value)
                except Exception as e:
                    print(f"Error in state change callback: {e}")
            
            # Add to history
            history_entry = {
                "timestamp": time.time(),
                "state_name": state_name,
                "old_value": copy.deepcopy(old_value),
                "new_value": copy.deepcopy(new_value)
            }
            self.state_history.append(history_entry)
    
    def set_robot_state(self, new_state: RobotState):
        """Safely set the robot's physical state."""
        with self._lock:
            old_state = self.robot_state
            self.robot_state = new_state
            self._log_state_change("robot_state", old_state.value, new_state.value)
    
    def set_system_state(self, new_state: SystemState):
        """Safely set the system's operational state."""
        with self._lock:
            old_state = self.system_state
            self.system_state = new_state
            self._log_state_change("system_state", old_state.value, new_state.value)
    
    def update_robot_position(self, position: RobotPosition):
        """Update the robot's position."""
        with self._lock:
            old_position = copy.deepcopy(self.robot_position)
            self.robot_position = position
            self._log_state_change("robot_position", old_position, position)
    
    def update_joint_state(self, joint_name: str, joint_state: JointState):
        """Update a single joint's state."""
        with self._lock:
            old_joint_state = self.joint_states.get(joint_name)
            self.joint_states[joint_name] = joint_state
            self._log_state_change(f"joint_state_{joint_name}", old_joint_state, joint_state)
    
    def update_battery_state(self, battery_state: BatteryState):
        """Update the battery state."""
        with self._lock:
            old_battery_state = copy.deepcopy(self.battery_state)
            self.battery_state = battery_state
            self._log_state_change("battery_state", old_battery_state, battery_state)
    
    def update_object_states(self, objects: List[ObjectState]):
        """Update the states of multiple objects in the environment."""
        with self._lock:
            old_objects = copy.deepcopy(self.object_states)
            
            for obj in objects:
                self.object_states[obj.id] = obj
            
            self._log_state_change("object_states", old_objects, self.object_states)
    
    def update_task_state(self, task_state: TaskState):
        """Update the current task state."""
        with self._lock:
            old_task_state = copy.deepcopy(self.task_state)
            self.task_state = task_state
            self._log_state_change("task_state", old_task_state, task_state)
    
    def update_interaction_state(self, interaction_state: InteractionState):
        """Update the interaction state."""
        with self._lock:
            old_interaction_state = copy.deepcopy(self.interaction_state)
            self.interaction_state = interaction_state
            self._log_state_change("interaction_state", old_interaction_state, interaction_state)
    
    def get_current_state(self) -> Dict[str, Any]:
        """Get a dictionary representation of the current state."""
        with self._lock:
            return {
                "robot_state": self.robot_state.value,
                "system_state": self.system_state.value,
                "robot_position": asdict(self.robot_position),
                "joint_states": {name: asdict(state) for name, state in self.joint_states.items()},
                "battery_state": asdict(self.battery_state),
                "object_states": {id: asdict(state) for id, state in self.object_states.items()},
                "task_state": asdict(self.task_state) if self.task_state else None,
                "interaction_state": asdict(self.interaction_state),
                "timestamp": time.time()
            }
    
    def get_state_history(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get the state change history."""
        with self._lock:
            history = list(self.state_history)
            if limit:
                history = history[-limit:]
            return history
    
    def get_objects_in_range(self, max_distance: float = 2.0) -> List[ObjectState]:
        """Get objects within a specified distance from the robot."""
        with self._lock:
            objects_in_range = []
            
            for obj_id, obj_state in self.object_states.items():
                # Calculate distance from robot
                dx = obj_state.position_x - self.robot_position.x
                dy = obj_state.position_y - self.robot_position.y
                dz = obj_state.position_z - self.robot_position.z
                distance = (dx*dx + dy*dy + dz*dz) ** 0.5
                
                if distance <= max_distance:
                    objects_in_range.append(obj_state)
            
            return objects_in_range
    
    def get_object_by_label(self, label: str) -> Optional[ObjectState]:
        """Get an object by its label (with fuzzy matching)."""
        with self._lock:
            label_lower = label.lower()
            for obj_id, obj_state in self.object_states.items():
                if label_lower in obj_state.label.lower():
                    return obj_state
            return None
    
    def set_joint_positions(self, joint_positions: Dict[str, float], duration: float = 1.0):
        """
        Set target positions for multiple joints over a duration.
        
        Args:
            joint_positions: Dictionary mapping joint names to target positions
            duration: Time over which to move to target positions (seconds)
        """
        with self._lock:
            for joint_name, position in joint_positions.items():
                if joint_name in self.joint_states:
                    # Calculate velocities needed to reach position in duration
                    current_pos = self.joint_states[joint_name].position
                    velocity = (position - current_pos) / max(duration, 0.1)  # Avoid division by zero
                    
                    new_joint_state = JointState(
                        name=joint_name,
                        position=position,
                        velocity=velocity,
                        effort=0.0,  # Effort would be calculated based on load
                        timestamp=time.time()
                    )
                    self.update_joint_state(joint_name, new_joint_state)
    
    def get_reachable_joints(self, joint_type_prefix: str) -> Dict[str, JointState]:
        """Get joints that match a specific type prefix (e.g., 'right_arm' for right_arm_* joints)."""
        with self._lock:
            return {
                name: state for name, state in self.joint_states.items()
                if joint_type_prefix in name
            }
    
    def save_state_to_file(self, filepath: str):
        """Save current state to a JSON file."""
        state_dict = self.get_current_state()
        with open(filepath, 'w') as f:
            json.dump(state_dict, f, indent=2, default=str)  # str default handles non-serializable objects
    
    def load_state_from_file(self, filepath: str):
        """Load state from a JSON file."""
        with open(filepath, 'r') as f:
            state_dict = json.load(f)
        
        # Update state based on loaded data
        with self._lock:
            # Update robot state
            self.robot_state = RobotState(state_dict["robot_state"])
            self.system_state = SystemState(state_dict["system_state"])
            
            # Update robot position
            pos_data = state_dict["robot_position"]
            self.robot_position = RobotPosition(
                x=pos_data["x"], y=pos_data["y"], z=pos_data["z"],
                rotation_w=pos_data["rotation_w"], rotation_x=pos_data["rotation_x"],
                rotation_y=pos_data["rotation_y"], rotation_z=pos_data["rotation_z"],
                timestamp=pos_data["timestamp"]
            )
            
            # Update joint states
            for joint_name, joint_data in state_dict["joint_states"].items():
                self.joint_states[joint_name] = JointState(
                    name=joint_data["name"],
                    position=joint_data["position"],
                    velocity=joint_data["velocity"],
                    effort=joint_data["effort"],
                    timestamp=joint_data["timestamp"]
                )
            
            # Update battery state
            batt_data = state_dict["battery_state"]
            self.battery_state = BatteryState(
                level=batt_data["level"],
                is_charging=batt_data["is_charging"],
                time_remaining=batt_data["time_remaining"],
                timestamp=batt_data["timestamp"]
            )
    
    def check_safety_constraints(self) -> Dict[str, bool]:
        """Check various safety constraints."""
        with self._lock:
            safety_status = {
                "battery_safe": self.battery_state.level > 0.1,  # Above 10%
                "position_safe": abs(self.robot_position.x) < 10.0 and abs(self.robot_position.y) < 10.0,  # Within bounds
                "joints_safe": all(-3.0 < state.position < 3.0 for state in self.joint_states.values()),  # Joint limits
                "emergency_stop": self.robot_state != RobotState.SAFETY_LOCKOUT,
            }
            return safety_status
    
    def get_system_health(self) -> Dict[str, Any]:
        """Get an overall health status of the system."""
        safety_status = self.check_safety_constraints()
        
        return {
            "timestamp": time.time(),
            "robot_state": self.robot_state.value,
            "system_state": self.system_state.value,
            "battery_level": self.battery_state.level,
            "safety_status": safety_status,
            "total_objects": len(self.object_states),
            "active_task": self.task_state.id if self.task_state else None,
            "interaction_mode": self.interaction_state.interaction_mode
        }


class StateManagerDemo:
    """Demo class to showcase state management capabilities."""
    
    def __init__(self):
        self.state_manager = StateManager()
        
        # Add a callback to demonstrate state change notifications
        self.state_manager.add_state_change_callback(self._on_state_change)
    
    def _on_state_change(self, state_name: str, old_value: Any, new_value: Any):
        """Callback for state changes."""
        print(f"State change: {state_name} changed from {old_value} to {new_value}")
    
    def run_demo(self):
        """Run a demonstration of state management."""
        print("State Management Demo")
        print("=" * 30)
        
        # 1. Show initial state
        print("\n1. Initial State:")
        current_state = self.state_manager.get_current_state()
        print(f"   Robot State: {current_state['robot_state']}")
        print(f"   System State: {current_state['system_state']}")
        print(f"   Battery Level: {current_state['battery_state']['level']:.1%}")
        
        # 2. Update robot position
        print("\n2. Updating Robot Position:")
        new_position = RobotPosition(
            x=1.5, y=0.8, z=0.0,
            rotation_w=1.0, rotation_x=0.0, rotation_y=0.0, rotation_z=0.0
        )
        self.state_manager.update_robot_position(new_position)
        
        # 3. Add an object to the environment
        print("\n3. Adding Object to Environment:")
        test_object = ObjectState(
            id="object_001",
            label="red cup",
            position_x=2.0,
            position_y=1.0,
            position_z=0.8,
            confidence=0.9
        )
        self.state_manager.update_object_states([test_object])
        
        # 4. Check objects in range
        print("\n4. Objects in Range:")
        objects_in_range = self.state_manager.get_objects_in_range(max_distance=3.0)
        for obj in objects_in_range:
            print(f"   Found {obj.label} at ({obj.position_x}, {obj.position_y}, {obj.position_z})")
        
        # 5. Create and update a task
        print("\n5. Creating and Updating Task:")
        task = TaskState(
            id="task_001",
            description="Pick up the red cup",
            status="running",
            progress=0.3,
            start_time=time.time(),
            current_step="approach_object"
        )
        self.state_manager.update_task_state(task)
        
        # 6. Check system health
        print("\n6. System Health:")
        health = self.state_manager.get_system_health()
        for key, value in health.items():
            print(f"   {key}: {value}")
        
        # 7. Test safety constraints
        print("\n7. Safety Constraints:")
        safety_status = self.state_manager.check_safety_constraints()
        for constraint, is_safe in safety_status.items():
            print(f"   {constraint}: {'✅' if is_safe else '❌'}")
        
        print("\nState Management Demo Completed!")


def main():
    """Main function to run state management demo."""
    demo = StateManagerDemo()
    demo.run_demo()


if __name__ == "__main__":
    main()