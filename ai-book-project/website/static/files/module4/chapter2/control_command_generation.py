"""
Humanoid Control Command Generation for VLA Systems

This module generates low-level control commands for humanoid robots
based on high-level action specifications from the planning system.
"""

import math
from typing import Dict, List, Tuple, Any, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np


class JointType(Enum):
    """Types of joints in a humanoid robot."""
    ARM_SHOULDER = "arm_shoulder"
    ARM_ELBOW = "arm_elbow"
    ARM_WRIST = "arm_wrist"
    LEG_HIP = "leg_hip"
    LEG_KNEE = "leg_knee"
    LEG_ANKLE = "leg_ankle"
    HEAD = "head"


@dataclass
class JointCommand:
    """Represents a command for a single joint."""
    joint_name: str
    position: float  # in radians
    velocity: float  # in rad/s
    effort: float    # in Nm
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        return {
            "joint_name": self.joint_name,
            "position": self.position,
            "velocity": self.velocity,
            "effort": self.effort
        }


@dataclass
class RobotPose:
    """Represents a full robot pose."""
    position: Tuple[float, float, float]  # x, y, z in meters
    orientation: Tuple[float, float, float, float]  # quaternion (x, y, z, w)
    joint_positions: Dict[str, float]  # joint_name -> angle in radians
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        return {
            "position": self.position,
            "orientation": self.orientation,
            "joint_positions": self.joint_positions
        }


class ControlCommandGenerator:
    """
    Generates low-level control commands for humanoid robots based on
    high-level action specifications.
    """
    
    def __init__(self, robot_config: Optional[Dict[str, Any]] = None):
        """
        Initialize the command generator.
        
        Args:
            robot_config: Configuration defining robot kinematics and constraints
        """
        self.robot_config = robot_config or self._get_default_config()
        self.joint_limits = self.robot_config.get("joint_limits", {})
        self.kinematic_chain = self.robot_config.get("kinematic_chain", {})
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default robot configuration."""
        return {
            "joint_limits": {
                "left_shoulder_pitch": (-1.57, 1.57),
                "left_shoulder_roll": (-0.78, 1.48),
                "left_elbow": (0.0, 2.356),
                "right_shoulder_pitch": (-1.57, 1.57),
                "right_shoulder_roll": (-1.48, 0.78),
                "right_elbow": (0.0, 2.356),
                "head_pan": (-1.57, 1.57),
                "head_tilt": (-0.78, 0.78),
                "hip_pitch": (-0.78, 0.78),
                "hip_roll": (-0.78, 0.78),
                "knee": (0.0, 2.356),
            },
            "kinematic_chain": {
                "left_arm": ["left_shoulder_pitch", "left_shoulder_roll", "left_elbow"],
                "right_arm": ["right_shoulder_pitch", "right_shoulder_roll", "right_elbow"],
                "head": ["head_pan", "head_tilt"],
            },
            "robot_dimensions": {
                "height": 1.5,  # meters
                "arm_length": 0.7,  # meters
                "leg_length": 0.9,  # meters
            }
        }
    
    def generate_speak_command(self, text: str) -> List[Dict[str, Any]]:
        """
        Generate commands for speaking action.
        
        Args:
            text: Text to speak
            
        Returns:
            List of control commands
        """
        # For speaking, we might animate the mouth or change facial expressions
        # In a simulated environment, this might just be a placeholder
        commands = [
            {
                "command_type": "speak",
                "text": text,
                "duration": len(text.split()) * 0.3  # Approximate based on word count
            }
        ]
        return commands
    
    def generate_wave_command(self, arm: str = "right", duration: float = 2.0) -> List[Dict[str, Any]]:
        """
        Generate commands for waving with specified arm.
        
        Args:
            arm: Which arm to use ("left" or "right")
            duration: Duration of the wave in seconds
            
        Returns:
            List of control commands
        """
        commands = []
        
        # Determine the joints to use based on the arm
        if arm == "right":
            shoulder_pitch = "right_shoulder_pitch"
            shoulder_roll = "right_shoulder_roll"
            elbow = "right_elbow"
        elif arm == "left":
            shoulder_pitch = "left_shoulder_pitch"
            shoulder_roll = "left_shoulder_roll"
            elbow = "left_elbow"
        else:
            raise ValueError(f"Invalid arm: {arm}")
        
        # Wave sequence: raise arm, wave, return to position
        wave_sequence = [
            # Raise arm to starting position
            {
                "command_type": "joint_trajectory",
                "joints": {
                    shoulder_pitch: 0.5,
                    shoulder_roll: 0.3,
                    elbow: 0.8
                },
                "duration": 1.0
            },
            # Wave motion (repeat 3 times)
            {
                "command_type": "joint_trajectory",
                "joints": {
                    elbow: 1.2  # Extend elbow
                },
                "duration": 0.3
            },
            {
                "command_type": "joint_trajectory",
                "joints": {
                    elbow: 0.5  # Bend elbow
                },
                "duration": 0.3
            },
            {
                "command_type": "joint_trajectory",
                "joints": {
                    elbow: 1.2  # Extend elbow again
                },
                "duration": 0.3
            },
            # Return to resting position
            {
                "command_type": "joint_trajectory",
                "joints": {
                    shoulder_pitch: 0.0,
                    shoulder_roll: 0.0,
                    elbow: 0.0
                },
                "duration": 1.0
            }
        ]
        
        commands.extend(wave_sequence)
        return commands
    
    def generate_grasp_command(self, object_position: Tuple[float, float, float], 
                             hand: str = "right") -> List[Dict[str, Any]]:
        """
        Generate commands for grasping an object at the specified position.
        
        Args:
            object_position: (x, y, z) position of the object in robot coordinates
            hand: Which hand to use ("left" or "right")
            
        Returns:
            List of control commands
        """
        commands = []
        
        # Calculate required joint angles to reach the object
        joint_angles = self._calculate_reach_joints(object_position, hand)
        
        # Approach the object
        commands.append({
            "command_type": "joint_trajectory",
            "joints": joint_angles,
            "duration": 2.0,
            "description": f"Approaching object with {hand} hand"
        })
        
        # Grasp the object
        commands.append({
            "command_type": "gripper_command",
            "hand": hand,
            "action": "close",
            "force": 10.0,  # N
            "description": f"Grasping object with {hand} hand"
        })
        
        # Lift the object slightly
        adjust_angles = dict(joint_angles)
        if hand == "right":
            adjust_angles["right_shoulder_pitch"] += 0.1  # Lift slightly
        else:
            adjust_angles["left_shoulder_pitch"] += 0.1  # Lift slightly
            
        commands.append({
            "command_type": "joint_trajectory",
            "joints": adjust_angles,
            "duration": 0.5,
            "description": f"Lifting object with {hand} hand"
        })
        
        return commands
    
    def generate_navigation_command(self, target_position: Tuple[float, float, float],
                                  current_position: Tuple[float, float, float] = (0, 0, 0)) -> List[Dict[str, Any]]:
        """
        Generate commands for navigating to a target position.
        
        Args:
            target_position: (x, y, z) target position in world coordinates
            current_position: (x, y, z) current robot position
            
        Returns:
            List of control commands
        """
        commands = []
        
        # Calculate the displacement
        dx = target_position[0] - current_position[0]
        dy = target_position[1] - current_position[1]
        dz = target_position[2] - current_position[2]  # Usually 0 for ground navigation
        
        # Calculate distance and angle
        distance = math.sqrt(dx*dx + dy*dy)
        angle = math.atan2(dy, dx)
        
        # Convert to robot-relative coordinates if needed
        # (In a real implementation, would account for robot's current orientation)
        
        if distance < 0.1:  # Already at destination
            return []
        
        # Generate navigation commands
        commands.append({
            "command_type": "move_base",
            "linear_x": 0.3,  # m/s
            "angular_z": 0.0,  # rad/s for rotation if needed
            "duration": distance / 0.3,  # time to reach target at 0.3 m/s
            "description": f"Moving {distance:.2f}m at {math.degrees(angle):.1f}°"
        })
        
        # If rotation is needed
        if abs(angle) > 0.1:
            commands.append({
                "command_type": "rotate_base",
                "angle": angle,
                "angular_speed": 0.3,  # rad/s
                "description": f"Rotating {math.degrees(angle):.1f}°"
            })
        
        return commands
    
    def generate_look_at_command(self, target_position: Tuple[float, float, float]) -> List[Dict[str, Any]]:
        """
        Generate commands for looking at a target position.
        
        Args:
            target_position: (x, y, z) position to look at in robot coordinates
            
        Returns:
            List of control commands
        """
        commands = []
        
        # Calculate required head movements to look at target
        x, y, z = target_position
        
        # Calculate pan (horizontal) and tilt (vertical) angles
        pan_angle = math.atan2(y, x)
        tilt_angle = math.atan2(z - 1.5, math.sqrt(x*x + y*y))  # Assuming eye height of 1.5m
        
        # Limit angles to safe ranges
        pan_angle = max(min(pan_angle, 1.57), -1.57)  # ±90 degrees
        tilt_angle = max(min(tilt_angle, 0.78), -0.78)  # ±45 degrees
        
        commands.append({
            "command_type": "joint_trajectory",
            "joints": {
                "head_pan": pan_angle,
                "head_tilt": tilt_angle
            },
            "duration": 0.5,
            "description": f"Looking at ({x:.2f}, {y:.2f}, {z:.2f})"
        })
        
        return commands
    
    def generate_move_command(self, direction: str, distance: float = 1.0) -> List[Dict[str, Any]]:
        """
        Generate commands for moving in a specific direction.
        
        Args:
            direction: "forward", "backward", "left", "right", "up", "down"
            distance: Distance to move in meters (or radians for rotation)
            
        Returns:
            List of control commands
        """
        commands = []
        
        if direction == "forward":
            commands.append({
                "command_type": "move_base",
                "linear_x": 0.3,  # m/s
                "duration": distance / 0.3,
                "description": f"Moving forward {distance}m"
            })
        elif direction == "backward":
            commands.append({
                "command_type": "move_base",
                "linear_x": -0.3,  # m/s
                "duration": distance / 0.3,
                "description": f"Moving backward {distance}m"
            })
        elif direction == "left":
            commands.append({
                "command_type": "move_base",
                "linear_y": 0.3,  # m/s
                "duration": distance / 0.3,
                "description": f"Moving left {distance}m"
            })
        elif direction == "right":
            commands.append({
                "command_type": "move_base",
                "linear_y": -0.3,  # m/s
                "duration": distance / 0.3,
                "description": f"Moving right {distance}m"
            })
        elif direction == "up" or direction == "down":
            # For humanoid robots, up/down movement might involve complex balancing
            # For simulation, we might just change the pose
            commands.append({
                "command_type": "adjust_height",
                "direction": direction,
                "amount": distance,
                "description": f"Adjusting height {direction} by {distance}m"
            })
        else:
            raise ValueError(f"Unknown direction: {direction}")
        
        return commands
    
    def _calculate_reach_joints(self, target_position: Tuple[float, float, float], 
                               arm: str) -> Dict[str, float]:
        """
        Calculate joint angles needed for the arm to reach a target position.
        This is a simplified inverse kinematics calculation.
        
        Args:
            target_position: (x, y, z) position to reach in robot coordinates
            arm: "left" or "right"
            
        Returns:
            Dictionary mapping joint names to angles
        """
        # Simplified inverse kinematics for a 3-DOF arm
        x, y, z = target_position
        
        # For right arm, coordinates might be mirrored
        if arm == "left":
            y = -y  # Mirror for left arm
        
        # Simplified calculation - in reality, this would use full IK solver
        # Calculate distance from body
        dist_from_body = math.sqrt(x*x + y*y)
        
        # Determine shoulder angles based on position
        shoulder_pitch = math.atan2(z - 1.0, dist_from_body)  # Assuming shoulder height
        shoulder_roll = math.atan2(y, x)
        
        # Determine elbow angle based on distance
        arm_length = self.robot_config["robot_dimensions"]["arm_length"]
        # Limit extension based on arm length
        if dist_from_body > arm_length:
            dist_from_body = arm_length
        
        # Simple approximation for elbow angle
        elbow_angle = math.pi/2 - math.acos(dist_from_body / arm_length) if arm_length > 0 else 0
        
        # Create joint dictionary
        if arm == "right":
            joints = {
                "right_shoulder_pitch": shoulder_pitch,
                "right_shoulder_roll": shoulder_roll,
                "right_elbow": elbow_angle
            }
        else:  # left
            joints = {
                "left_shoulder_pitch": shoulder_pitch,
                "left_shoulder_roll": shoulder_roll,
                "left_elbow": elbow_angle
            }
        
        # Apply joint limits
        for joint_name, angle in joints.items():
            if joint_name in self.joint_limits:
                min_limit, max_limit = self.joint_limits[joint_name]
                joints[joint_name] = max(min_limit, min(max_limit, angle))
        
        return joints


# Example usage and testing function
def test_control_command_generator():
    """Test the control command generator with sample commands."""
    print("Testing Control Command Generator...")
    
    generator = ControlCommandGenerator()
    
    # Test wave command
    print("\n1. Generating wave command:")
    wave_commands = generator.generate_wave_command(arm="right", duration=2.0)
    for i, cmd in enumerate(wave_commands):
        print(f"  {i+1}. {cmd['command_type']}: {cmd.get('joints', cmd.get('action', 'N/A'))}")
    
    # Test grasp command
    print("\n2. Generating grasp command:")
    grasp_commands = generator.generate_grasp_command(object_position=(1.0, 0.5, 0.8), hand="right")
    for i, cmd in enumerate(grasp_commands):
        print(f"  {i+1}. {cmd['command_type']}: {cmd.get('joints', cmd.get('action', 'N/A'))}")
    
    # Test navigation command
    print("\n3. Generating navigation command:")
    nav_commands = generator.generate_navigation_command(
        target_position=(3.0, 2.0, 0.0),
        current_position=(0.0, 0.0, 0.0)
    )
    for i, cmd in enumerate(nav_commands):
        print(f"  {i+1}. {cmd['command_type']}: {cmd.get('description', 'N/A')}")
    
    # Test look-at command
    print("\n4. Generating look-at command:")
    look_commands = generator.generate_look_at_command(target_position=(2.0, 1.0, 1.5))
    for i, cmd in enumerate(look_commands):
        print(f"  {i+1}. {cmd['command_type']}: {cmd.get('description', 'N/A')}")
    
    # Test move command
    print("\n5. Generating move command:")
    move_commands = generator.generate_move_command(direction="forward", distance=1.5)
    for i, cmd in enumerate(move_commands):
        print(f"  {i+1}. {cmd['command_type']}: {cmd.get('description', 'N/A')}")
    
    print("\nControl command generation tests completed!")


if __name__ == "__main__":
    test_control_command_generator()