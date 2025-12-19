"""
Basic Humanoid Robot Model for VLA Testing

This module provides a basic representation of a humanoid robot
for testing VLA (Vision-Language-Action) systems.
"""

import math
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class JointState:
    """Represents the state of a robot joint."""
    name: str
    position: float  # in radians
    velocity: float  # in rad/s
    effort: float    # in Nm


@dataclass
class RobotState:
    """Represents the overall state of the robot."""
    position: Tuple[float, float, float]  # x, y, z in meters
    orientation: Tuple[float, float, float, float]  # quaternion (x, y, z, w)
    joints: List[JointState]
    battery_level: float  # percentage (0.0 to 1.0)


class HumanoidRobotModel:
    """
    A basic model of a humanoid robot for VLA system testing.
    This is a simplified representation that simulates the key aspects
    of a humanoid robot that would be relevant for VLA integration.
    """
    
    def __init__(self, name: str = "GenericHumanoid"):
        """
        Initialize the humanoid robot model.
        
        Args:
            name: Name of the robot model
        """
        self.name = name
        self.state = self._initialize_robot_state()
        self.is_active = False
        self.speech_output = ""
        self.current_task = ""
        
        print(f"Initialized {self.name} humanoid robot model")
    
    def _initialize_robot_state(self) -> RobotState:
        """Initialize the robot's default state."""
        # Default position: (0, 0, 0) - origin
        position = (0.0, 0.0, 0.0)
        
        # Default orientation: (0, 0, 0, 1) - no rotation (quaternion)
        orientation = (0.0, 0.0, 0.0, 1.0)
        
        # Define basic joints for a humanoid robot
        joints = [
            JointState("head_pan", 0.0, 0.0, 0.0),
            JointState("head_tilt", 0.0, 0.0, 0.0),
            JointState("left_shoulder_pitch", 0.0, 0.0, 0.0),
            JointState("left_shoulder_roll", 0.0, 0.0, 0.0),
            JointState("left_elbow", 0.0, 0.0, 0.0),
            JointState("right_shoulder_pitch", 0.0, 0.0, 0.0),
            JointState("right_shoulder_roll", 0.0, 0.0, 0.0),
            JointState("right_elbow", 0.0, 0.0, 0.0),
            JointState("left_hip_pitch", 0.0, 0.0, 0.0),
            JointState("left_hip_roll", 0.0, 0.0, 0.0),
            JointState("left_knee", 0.0, 0.0, 0.0),
            JointState("right_hip_pitch", 0.0, 0.0, 0.0),
            JointState("right_hip_roll", 0.0, 0.0, 0.0),
            JointState("right_knee", 0.0, 0.0, 0.0),
        ]
        
        # Battery at 80% initially
        battery_level = 0.8
        
        return RobotState(position, orientation, joints, battery_level)
    
    def activate(self) -> bool:
        """Activate the robot and prepare it for operation."""
        if self.battery_level < 0.1:  # Need at least 10% battery
            print(f"{self.name} cannot activate: battery too low ({self.battery_level * 100:.1f}%)")
            return False
        
        self.is_active = True
        print(f"{self.name} activated")
        return True
    
    def deactivate(self) -> bool:
        """Deactivate the robot safely."""
        if not self.is_active:
            print(f"{self.name} is already deactivated")
            return True
        
        # Execute safe shutdown sequence
        self._safe_shutdown_sequence()
        self.is_active = False
        print(f"{self.name} deactivated")
        return True
    
    def _safe_shutdown_sequence(self):
        """Execute a safe shutdown sequence for the robot."""
        # Move joints to safe positions
        for joint in self.state.joints:
            if "elbow" in joint.name or "knee" in joint.name:
                joint.position = 0.0  # Straighten limbs
            elif "shoulder" in joint.name:
                joint.position = 0.0  # Center shoulders
            elif "hip" in joint.name:
                joint.position = 0.0  # Center hips
            elif "head" in joint.name:
                joint.position = 0.0  # Center head
        
        print(f"Safe shutdown sequence completed for {self.name}")
    
    def execute_command(self, command: str, params: Optional[Dict] = None) -> bool:
        """
        Execute a command on the humanoid robot.
        
        Args:
            command: The command to execute (e.g., "move_forward", "wave_hand", "speak")
            params: Optional parameters for the command
            
        Returns:
            True if command executed successfully, False otherwise
        """
        if not self.is_active:
            print(f"{self.name} is not active. Cannot execute command: {command}")
            return False
        
        if params is None:
            params = {}
        
        success = False
        self.current_task = command
        
        try:
            if command == "move_forward":
                distance = params.get("distance", 1.0)
                success = self._move_forward(distance)
            elif command == "turn_left":
                angle = params.get("angle", 90.0)
                success = self._turn_left(angle)
            elif command == "turn_right":
                angle = params.get("angle", 90.0)
                success = self._turn_right(angle)
            elif command == "wave_hand":
                arm = params.get("arm", "right")
                success = self._wave_hand(arm)
            elif command == "speak":
                text = params.get("text", "Hello")
                success = self._speak(text)
            elif command == "move_arm":
                arm = params.get("arm", "right")
                joint_angles = params.get("joint_angles", [])
                success = self._move_arm(arm, joint_angles)
            elif command == "look_at":
                x = params.get("x", 0.0)
                y = params.get("y", 0.0)
                z = params.get("z", 1.5)  # Default to eye level
                success = self._look_at(x, y, z)
            else:
                print(f"Unknown command: {command}")
                return False
            
            if success:
                print(f"{self.name} executed command: {command}")
            else:
                print(f"{self.name} failed to execute command: {command}")
        
        except Exception as e:
            print(f"Error executing command {command}: {e}")
            success = False
        
        self.current_task = ""
        return success
    
    def _move_forward(self, distance: float) -> bool:
        """Move the robot forward by the specified distance."""
        # Update position (simplified 2D movement)
        current_x, current_y, current_z = self.state.position
        new_x = current_x + distance  # Moving along x-axis
        
        self.state.position = (new_x, current_y, current_z)
        print(f"{self.name} moved forward {distance}m to position: ({new_x:.2f}, {current_y:.2f}, {current_z:.2f})")
        
        # Consume some battery
        self._consume_battery(0.01 * abs(distance))
        return True
    
    def _turn_left(self, angle: float) -> bool:
        """Turn the robot left by the specified angle in degrees."""
        angle_rad = math.radians(angle)
        
        # Update orientation (simplified - only yaw rotation)
        x, y, z, w = self.state.orientation
        # Convert quaternion to Euler, modify yaw, convert back
        # Simplified: add to yaw component
        new_w = w * math.cos(angle_rad/2) - z * math.sin(angle_rad/2)
        new_z = z * math.cos(angle_rad/2) + w * math.sin(angle_rad/2)
        
        # Normalize quaternion
        norm = math.sqrt(x*x + y*y + new_z*new_z + new_w*new_w)
        self.state.orientation = (x/norm, y/norm, new_z/norm, new_w/norm)
        
        print(f"{self.name} turned left by {angle} degrees")
        
        # Consume some battery
        self._consume_battery(0.005 * abs(angle) / 90.0)
        return True
    
    def _turn_right(self, angle: float) -> bool:
        """Turn the robot right by the specified angle in degrees."""
        # Turning right is negative left turn
        return self._turn_left(-angle)
    
    def _wave_hand(self, arm: str = "right") -> bool:
        """Make the robot wave with the specified arm."""
        if arm not in ["left", "right"]:
            print(f"Invalid arm specified: {arm}")
            return False
        
        # Simulate waving motion by moving the elbow joint
        for joint in self.state.joints:
            if arm in joint.name and "elbow" in joint.name:
                # Wave motion: bend and straighten elbow
                for target_angle in [1.0, -1.0, 0.0]:  # Wave motion
                    joint.position = target_angle
                    joint.velocity = 1.0  # Move at 1 rad/s
                    
        print(f"{self.name} waved with {arm} hand")
        
        # Consume some battery
        self._consume_battery(0.02)
        return True
    
    def _speak(self, text: str) -> bool:
        """Make the robot speak the specified text."""
        self.speech_output = text
        print(f"{self.name} spoke: '{text}'")
        return True
    
    def _move_arm(self, arm: str, joint_angles: List[float]) -> bool:
        """Move the specified arm to the given joint angles."""
        if arm not in ["left", "right"]:
            print(f"Invalid arm specified: {arm}")
            return False
        
        # Update the appropriate arm joints
        joint_indices = []
        for i, joint in enumerate(self.state.joints):
            if arm in joint.name and ("shoulder" in joint.name or "elbow" in joint.name):
                joint_indices.append(i)
        
        if len(joint_indices) != len(joint_angles):
            print(f"Number of joint angles doesn't match for {arm} arm")
            return False
        
        for i, angle_idx in enumerate(joint_indices):
            self.state.joints[angle_idx].position = joint_angles[i]
        
        print(f"{self.name} moved {arm} arm to joint angles: {joint_angles}")
        
        # Consume some battery
        self._consume_battery(0.01 * len(joint_angles))
        return True
    
    def _look_at(self, x: float, y: float, z: float) -> bool:
        """Make the robot look at the specified point in 3D space."""
        # Calculate required head movements to look at point
        current_x, current_y, current_z = self.state.position
        
        # Calculate angles needed to look at target
        dx = x - current_x
        dy = y - current_y
        dz = z - current_z
        
        # Calculate pan (horizontal) and tilt (vertical) angles
        pan_angle = math.atan2(dy, dx)
        tilt_angle = math.atan2(dz, math.sqrt(dx*dx + dy*dy))
        
        # Update head joints
        for joint in self.state.joints:
            if "head_pan" in joint.name:
                joint.position = pan_angle
            elif "head_tilt" in joint.name:
                joint.position = tilt_angle
        
        print(f"{self.name} looking at point ({x:.2f}, {y:.2f}, {z:.2f})")
        
        # Consume some battery
        self._consume_battery(0.01)
        return True
    
    def _consume_battery(self, amount: float):
        """Consume battery by the specified amount."""
        self.state.battery_level = max(0.0, self.state.battery_level - amount)
        
        if self.state.battery_level < 0.1:  # Below 10%
            print(f"Warning: {self.name} battery low ({self.state.battery_level * 100:.1f}%)")
    
    def get_robot_state(self) -> RobotState:
        """Get the current state of the robot."""
        return self.state
    
    def get_battery_level(self) -> float:
        """Get the current battery level as a percentage (0.0 to 1.0)."""
        return self.state.battery_level


# Example usage
if __name__ == "__main__":
    # Initialize the humanoid robot model
    robot = HumanoidRobotModel("TestHumanoid")
    
    # Activate the robot
    if robot.activate():
        # Test some commands
        robot.execute_command("speak", {"text": "Hello, I am a humanoid robot."})
        robot.execute_command("move_forward", {"distance": 0.5})
        robot.execute_command("wave_hand", {"arm": "right"})
        robot.execute_command("look_at", {"x": 1.0, "y": 1.0, "z": 1.5})
        
        # Check the robot's state
        state = robot.get_robot_state()
        print(f"Robot position: {state.position}")
        print(f"Robot battery: {state.battery_level * 100:.1f}%")
        
        # Deactivate the robot
        robot.deactivate()