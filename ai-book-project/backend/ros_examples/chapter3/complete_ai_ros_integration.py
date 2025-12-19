#!/usr/bin/env python3
# Complete AI-ROS integration example for humanoid robot
# File: complete_ai_ros_integration.py

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState, Imu, Image
from geometry_msgs.msg import Twist
from std_msgs.msg import Float64MultiArray, Bool
from builtin_interfaces.msg import Time
import numpy as np
import math
import threading
import time
from collections import deque


class SimpleHumanoidAIAgent(Node):
    """
    Complete AI agent that integrates perception, decision-making, and action
    for a humanoid robot using ROS 2
    """
    def __init__(self):
        super().__init__('simple_humanoid_ai_agent')
        
        # Define humanoid joint structure
        self.joint_names = [
            'left_hip_joint', 'left_knee_joint', 'left_ankle_joint',
            'right_hip_joint', 'right_knee_joint', 'right_ankle_joint',
            'left_shoulder_joint', 'left_elbow_joint', 'left_wrist_joint',
            'right_shoulder_joint', 'right_elbow_joint', 'right_wrist_joint'
        ]
        
        # Initialize robot state
        self.current_joint_state = {name: 0.0 for name in self.joint_names}
        self.current_imu_data = {
            'roll': 0.0, 'pitch': 0.0, 'yaw': 0.0,
            'linear_acceleration': [0.0, 0.0, 0.0],
            'angular_velocity': [0.0, 0.0, 0.0]
        }
        
        # Safety limits
        self.safety_limits = {
            'max_roll': 0.5,  # radians
            'max_pitch': 0.5,
            'max_linear_vel': 0.3,
            'max_angular_vel': 0.3
        }
        
        # AI state and parameters
        self.ai_state = 'idle'  # idle, walking, balancing, etc.
        self.target_position = [0.0, 0.0, 0.0]  # x, y, theta
        self.current_position = [0.0, 0.0, 0.0]
        
        # Subscribers
        self.joint_state_sub = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )
        
        self.imu_sub = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10
        )
        
        # Publishers
        self.velocity_cmd_pub = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )
        
        self.joint_cmd_pub = self.create_publisher(
            JointState,
            '/joint_commands',
            10
        )
        
        # Timer for AI decision loop (10 Hz)
        self.ai_timer = self.create_timer(0.1, self.ai_decision_loop)
        
        # Timer for sending commands (50 Hz)
        self.command_timer = self.create_timer(0.02, self.send_commands)
        
        self.get_logger().info('Simple Humanoid AI Agent initialized')

    def joint_state_callback(self, msg):
        """Update current joint state"""
        for i, name in enumerate(msg.name):
            if name in self.current_joint_state:
                if i < len(msg.position):
                    self.current_joint_state[name] = msg.position[i]

    def imu_callback(self, msg):
        """Update current IMU data and extract orientation"""
        # Convert quaternion to roll, pitch, yaw
        w, x, y, z = msg.orientation.w, msg.orientation.x, msg.orientation.y, msg.orientation.z
        
        # Calculate roll (x-axis rotation)
        sinr_cosp = 2 * (w * x + y * z)
        cosr_cosp = 1 - 2 * (x * x + y * y)
        roll = np.arctan2(sinr_cosp, cosr_cosp)
        
        # Calculate pitch (y-axis rotation)
        sinp = 2 * (w * y - z * x)
        if np.abs(sinp) >= 1:
            pitch = np.copysign(np.pi / 2, sinp)
        else:
            pitch = np.arcsin(sinp)
        
        # Calculate yaw (z-axis rotation)
        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        yaw = np.arctan2(siny_cosp, cosy_cosp)
        
        # Update IMU data
        self.current_imu_data = {
            'roll': roll,
            'pitch': pitch,
            'yaw': yaw,
            'linear_acceleration': [
                msg.linear_acceleration.x,
                msg.linear_acceleration.y,
                msg.linear_acceleration.z
            ],
            'angular_velocity': [
                msg.angular_velocity.x,
                msg.angular_velocity.y,
                msg.angular_velocity.z
            ]
        }

    def ai_decision_loop(self):
        """
        Main AI decision-making loop
        This is where high-level behavior decisions are made
        """
        try:
            # Get current sensor information
            roll = self.current_imu_data['roll']
            pitch = self.current_imu_data['pitch']
            
            # Check if robot is in unsafe state
            if abs(roll) > self.safety_limits['max_roll'] or abs(pitch) > self.safety_limits['max_pitch']:
                self.get_logger().warn(f'Unsafe orientation detected: roll={roll:.3f}, pitch={pitch:.3f}')
                self.ai_state = 'balancing'
            else:
                # Normal operation - could be walking, standing, etc.
                self.ai_state = 'walking'  # For this example, always try to walk
            
            # Make AI decisions based on state
            if self.ai_state == 'balancing':
                self.perform_balancing_action()
            elif self.ai_state == 'walking':
                self.perform_walking_action()
            else:
                # Default action is to stand still
                self.perform_idle_action()
                
        except Exception as e:
            self.get_logger().error(f'Error in AI decision loop: {e}')
            # Emergency stop if there's an error
            self.emergency_stop()

    def perform_balancing_action(self):
        """
        Perform actions to recover balance
        """
        self.get_logger().info('Performing balancing action')
        
        # Calculate correction needed
        roll_correction = -self.current_imu_data['roll'] * 0.8
        pitch_correction = -self.current_imu_data['pitch'] * 0.8
        
        # Send corrective joint commands
        self.joint_targets = self.calculate_balancing_joints(roll_correction, pitch_correction)
        
        # Stop linear movement but allow slight angular adjustments
        self.velocity_cmd = Twist()
        self.velocity_cmd.angular.z = -self.current_imu_data['angular_velocity'][2] * 0.5  # Counteract rotation

    def perform_walking_action(self):
        """
        Perform walking action
        """
        # For this example, just walk forward slowly
        self.velocity_cmd = Twist()
        self.velocity_cmd.linear.x = 0.1  # Walk forward at 0.1 m/s
        
        # Adjust for balance as needed
        if abs(self.current_imu_data['roll']) > 0.1:
            self.velocity_cmd.angular.z = -self.current_imu_data['roll'] * 2.0
        
        # Calculate appropriate joint positions for walking
        t = self.get_clock().now().nanoseconds / 1e9  # time in seconds
        self.joint_targets = self.calculate_walking_joints(t)

    def perform_idle_action(self):
        """
        Perform idle action (hold position)
        """
        self.velocity_cmd = Twist()  # Stop movement
        self.joint_targets = self.calculate_standing_joints()

    def calculate_balancing_joints(self, roll_corr, pitch_corr):
        """
        Calculate joint positions to help balance the robot
        """
        joint_positions = []
        
        for i, joint_name in enumerate(self.joint_names):
            # For balancing, adjust hip and ankle joints
            if 'hip' in joint_name:
                # Adjust hip position based on roll correction
                if 'left' in joint_name:
                    correction = roll_corr * 0.5
                else:  # right hip
                    correction = -roll_corr * 0.5
                target = 0.0 + correction
            elif 'ankle' in joint_name:
                # Adjust ankle position based on pitch correction
                target = pitch_corr * 0.3
            elif 'shoulder' in joint_name:
                # Adjust shoulders slightly for counterbalance
                target = 0.2 + roll_corr * 0.2
            elif 'elbow' in joint_name:
                # Keep elbows slightly bent
                target = -0.5
            elif 'wrist' in joint_name:
                # Keep wrists neutral
                target = 0.0
            else:
                # Default position for other joints
                target = 0.0
            
            # Apply joint limits
            if joint_name == 'left_elbow_joint' or joint_name == 'right_elbow_joint':
                target = max(-2.0, min(0.0, target))
            else:
                target = max(-1.57, min(1.57, target))
                
            joint_positions.append(target)
        
        return joint_positions

    def calculate_walking_joints(self, time):
        """
        Calculate joint positions for walking gait
        """
        # Simplified walking gait pattern
        joint_positions = []
        
        for i, joint_name in enumerate(self.joint_names):
            if 'hip' in joint_name:
                # Oscillate hip joints for stepping
                if 'left' in joint_name:
                    base_pos = math.sin(time * 2) * 0.2
                else:
                    base_pos = math.sin(time * 2 + math.pi) * 0.2
                target = base_pos
            elif 'knee' in joint_name:
                # Oscillate knee joints
                if 'left' in joint_name:
                    base_pos = math.sin(time * 2 + math.pi/2) * 0.2
                else:
                    base_pos = math.sin(time * 2 + 3*math.pi/2) * 0.2
                target = base_pos
            elif 'ankle' in joint_name:
                # Ankle follows leg movement
                target = 0.0
            elif 'shoulder' in joint_name:
                # Keep shoulders stable during walking
                target = 0.1
            elif 'elbow' in joint_name:
                # Keep elbows slightly bent
                target = -0.5
            elif 'wrist' in joint_name:
                # Keep wrists neutral
                target = 0.0
            else:
                target = 0.0
            
            # Apply joint limits
            if joint_name in ['left_elbow_joint', 'right_elbow_joint']:
                target = max(-2.0, min(0.0, target))
            else:
                target = max(-1.57, min(1.57, target))
                
            joint_positions.append(target)
        
        return joint_positions

    def calculate_standing_joints(self):
        """
        Calculate joint positions for standing
        """
        joint_positions = []
        
        for joint_name in self.joint_names:
            if 'hip' in joint_name or 'knee' in joint_name or 'ankle' in joint_name:
                target = 0.0  # Legs straight for standing
            elif 'shoulder' in joint_name:
                target = 0.2  # Slightly raised arms
            elif 'elbow' in joint_name:
                target = -0.5  # Elbows bent
            elif 'wrist' in joint_name:
                target = 0.0  # Neutral wrists
            else:
                target = 0.0
            
            # Apply joint limits
            if joint_name in ['left_elbow_joint', 'right_elbow_joint']:
                target = max(-2.0, min(0.0, target))
            else:
                target = max(-1.57, min(1.57, target))
                
            joint_positions.append(target)
        
        return joint_positions

    def send_commands(self):
        """
        Send calculated commands to robot
        """
        try:
            # Publish velocity command
            if hasattr(self, 'velocity_cmd'):
                self.velocity_cmd_pub.publish(self.velocity_cmd)
            
            # Publish joint commands
            if hasattr(self, 'joint_targets'):
                joint_cmd_msg = JointState()
                joint_cmd_msg.header.stamp = self.get_clock().now().to_msg()
                joint_cmd_msg.header.frame_id = 'ai_agent_command'
                joint_cmd_msg.name = self.joint_names
                joint_cmd_msg.position = self.joint_targets
                joint_cmd_msg.velocity = [0.0] * len(self.joint_targets)
                joint_cmd_msg.effort = [0.0] * len(self.joint_targets)
                
                self.joint_cmd_pub.publish(joint_cmd_msg)
        
        except Exception as e:
            self.get_logger().error(f'Error sending commands: {e}')

    def emergency_stop(self):
        """
        Emergency stop function
        """
        self.get_logger().error('Emergency stop activated!')
        
        # Stop all movement
        stop_cmd = Twist()
        self.velocity_cmd_pub.publish(stop_cmd)
        
        # Hold current positions
        joint_cmd_msg = JointState()
        joint_cmd_msg.header.stamp = self.get_clock().now().to_msg()
        joint_cmd_msg.header.frame_id = 'emergency_stop'
        joint_cmd_msg.name = self.joint_names
        joint_cmd_msg.position = [self.current_joint_state[name] for name in self.joint_names]
        joint_cmd_msg.velocity = [0.0] * len(self.joint_names)
        joint_cmd_msg.effort = [0.0] * len(self.joint_names)
        
        self.joint_cmd_pub.publish(joint_cmd_msg)


def main(args=None):
    rclpy.init(args=args)
    
    agent = SimpleHumanoidAIAgent()
    
    try:
        rclpy.spin(agent)
    except KeyboardInterrupt:
        agent.get_logger().info('Shutting down Simple Humanoid AI Agent')
    finally:
        agent.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()