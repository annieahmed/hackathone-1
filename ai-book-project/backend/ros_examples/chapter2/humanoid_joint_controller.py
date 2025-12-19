#!/usr/bin/env python3
# Humanoid joint controller example
# File: humanoid_joint_controller.py

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray, Header
from builtin_interfaces.msg import Time
import time
import math


class HumanoidJointController(Node):
    def __init__(self):
        super().__init__('humanoid_joint_controller')
        
        # Define humanoid joint structure
        self.joint_names = [
            'left_hip_joint', 'left_knee_joint', 'left_ankle_joint',
            'right_hip_joint', 'right_knee_joint', 'right_ankle_joint',
            'left_shoulder_joint', 'left_elbow_joint', 'left_wrist_joint',
            'right_shoulder_joint', 'right_elbow_joint', 'right_wrist_joint'
        ]
        
        # Current joint state
        self.current_positions = [0.0] * len(self.joint_names)
        self.current_velocities = [0.0] * len(self.joint_names)
        self.current_efforts = [0.0] * len(self.joint_names)
        
        # Target positions (initially same as current)
        self.target_positions = [0.0] * len(self.joint_names)
        
        # Joint limits (in radians)
        self.joint_limits = {
            'left_hip_joint': (-1.57, 1.57),
            'left_knee_joint': (0.0, 2.35),
            'left_ankle_joint': (-0.78, 0.78),
            'right_hip_joint': (-1.57, 1.57),
            'right_knee_joint': (0.0, 2.35),
            'right_ankle_joint': (-0.78, 0.78),
            'left_shoulder_joint': (-1.57, 1.57),
            'left_elbow_joint': (-2.0, 0.0),
            'left_wrist_joint': (-1.0, 1.0),
            'right_shoulder_joint': (-1.57, 1.57),
            'right_elbow_joint': (-2.0, 0.0),
            'right_wrist_joint': (-1.0, 1.0)
        }
        
        # PID controller parameters
        self.kp = 10.0  # Proportional gain
        self.ki = 0.1   # Integral gain
        self.kd = 0.5   # Derivative gain
        
        # PID state variables
        self.integrated_errors = [0.0] * len(self.joint_names)
        self.previous_errors = [0.0] * len(self.joint_names)
        
        # Publishers and subscribers
        self.joint_state_pub = self.create_publisher(
            JointState,
            'joint_states',
            10
        )
        
        self.command_sub = self.create_subscription(
            JointState,
            'joint_commands',
            self.command_callback,
            10
        )
        
        # Control timer (100 Hz)
        self.control_timer = self.create_timer(
            0.01,  # 10ms = 100Hz
            self.control_loop
        )
        
        self.get_logger().info(
            f'Humanoid Joint Controller initialized for {len(self.joint_names)} joints'
        )

    def command_callback(self, msg):
        """Handle incoming joint commands"""
        # Update target positions from command message
        for i, joint_name in enumerate(msg.name):
            if joint_name in self.joint_names:
                idx = self.joint_names.index(joint_name)
                if i < len(msg.position):
                    # Apply joint limits
                    min_pos, max_pos = self.joint_limits[joint_name]
                    target_pos = max(min_pos, min(max_pos, msg.position[i]))
                    self.target_positions[idx] = target_pos
                    self.get_logger().debug(
                        f'Set {joint_name} target to {target_pos:.3f}'
                    )

    def control_loop(self):
        """Main control loop implementing PID control for each joint"""
        dt = 0.01  # Time step (from timer interval)
        
        for i in range(len(self.joint_names)):
            # Calculate error
            error = self.target_positions[i] - self.current_positions[i]
            
            # Integrate error (with anti-windup)
            self.integrated_errors[i] += error * dt
            # Limit integral term to prevent windup
            max_integral = 10.0
            self.integrated_errors[i] = max(
                -max_integral, 
                min(max_integral, self.integrated_errors[i])
            )
            
            # Calculate derivative
            derivative = (error - self.previous_errors[i]) / dt
            self.previous_errors[i] = error
            
            # Calculate control effort (PID)
            effort = (
                self.kp * error + 
                self.ki * self.integrated_errors[i] + 
                self.kd * derivative
            )
            
            # Limit control effort
            max_effort = 50.0  # N*m or whatever units
            effort = max(-max_effort, min(max_effort, effort))
            
            # Update simulated joint state
            # This is a simplified first-order model
            self.current_velocities[i] = effort * dt  # Simplified dynamics
            self.current_positions[i] += self.current_velocities[i] * dt
            
            # Update efforts
            self.current_efforts[i] = effort
        
        # Publish current joint states
        self.publish_joint_states()

    def publish_joint_states(self):
        """Publish the current joint state"""
        joint_state_msg = JointState()
        joint_state_msg.header.stamp = self.get_clock().now().to_msg()
        joint_state_msg.header.frame_id = 'humanoid_base'
        
        joint_state_msg.name = self.joint_names
        joint_state_msg.position = self.current_positions
        joint_state_msg.velocity = self.current_velocities
        joint_state_msg.effort = self.current_efforts
        
        self.joint_state_pub.publish(joint_state_msg)

    def set_trajectory(self, joint_targets, duration=2.0):
        """Helper method to set a trajectory over time"""
        # This would implement smooth transitions between joint positions
        # For this example, we'll just set the targets directly
        for i, target in enumerate(joint_targets):
            if i < len(self.target_positions):
                joint_name = self.joint_names[i]
                min_pos, max_pos = self.joint_limits[joint_name]
                self.target_positions[i] = max(min_pos, min(max_pos, target))


def main(args=None):
    rclpy.init(args=args)
    
    node = HumanoidJointController()
    
    # Create a timer to periodically send example commands
    def send_demo_commands():
        t = node.get_clock().now().nanoseconds / 1e9  # time in seconds
        
        # Create oscillating commands for demonstration
        targets = []
        for i, joint_name in enumerate(node.joint_names):
            # Different joints oscillate with different patterns
            if 'hip' in joint_name:
                target = math.sin(t * 0.5) * 0.2
            elif 'knee' in joint_name:
                target = math.sin(t * 0.5 + 1.0) * 0.3
            elif 'ankle' in joint_name:
                target = math.sin(t * 0.5 + 2.0) * 0.1
            elif 'shoulder' in joint_name:
                target = math.sin(t * 0.3) * 0.3
            elif 'elbow' in joint_name:
                target = math.sin(t * 0.3 + 1.0) * 0.4
            elif 'wrist' in joint_name:
                target = math.sin(t * 0.3 + 2.0) * 0.2
            else:
                target = 0.0
            
            targets.append(target)
        
        # Send commands through the normal command interface
        cmd_msg = JointState()
        cmd_msg.name = node.joint_names
        cmd_msg.position = targets
        node.command_callback(cmd_msg)  # Process as if it came from topic
        
        node.get_logger().debug(f'Sent demo commands at t={t:.1f}')
    
    # Create timer for demo commands (2 Hz)
    cmd_timer = node.create_timer(0.5, send_demo_commands)
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down Humanoid Joint Controller')
    finally:
        cmd_timer.destroy()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()