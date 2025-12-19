#!/usr/bin/env python3
# rclpy node implementation for humanoid control
# File: rclpy_node_implementation.py

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray
from builtin_interfaces.msg import Time
import time
import math


class HumanoidControlNode(Node):
    def __init__(self):
        super().__init__('humanoid_control_node')
        
        # Declare parameters for robot configuration
        self.declare_parameter('robot_name', 'simple_humanoid')
        self.declare_parameter('control_freq', 100)  # Hz
        
        self.robot_name = self.get_parameter('robot_name').value
        self.control_freq = self.get_parameter('control_freq').value
        
        # Joint names for our simple humanoid
        self.joint_names = [
            'right_hip_joint', 'right_knee_joint', 'right_ankle_joint',
            'left_hip_joint', 'left_knee_joint', 'left_ankle_joint'
        ]
        
        # Initialize joint positions to zero
        self.joint_positions = [0.0] * len(self.joint_names)
        self.joint_velocities = [0.0] * len(self.joint_names)
        self.joint_efforts = [0.0] * len(self.joint_names)
        
        # Create publishers
        self.joint_state_pub = self.create_publisher(
            JointState, 
            'joint_states', 
            10
        )
        
        # Create subscribers
        self.command_sub = self.create_subscription(
            Float64MultiArray,
            'joint_commands',
            self.command_callback,
            10
        )
        
        # Create a timer for the control loop
        self.control_timer = self.create_timer(
            1.0 / self.control_freq, 
            self.control_loop
        )
        
        self.get_logger().info(
            f'Humanoid Control Node for {self.robot_name} initialized'
        )

    def command_callback(self, msg):
        """Handle incoming joint commands"""
        if len(msg.data) == len(self.joint_names):
            # Simple position control: set target position
            for i, cmd in enumerate(msg.data):
                # For this example, we'll just update position directly
                # In a real system, this would interface with a controller
                self.joint_positions[i] = cmd
            self.get_logger().debug(f'Updated joint commands: {msg.data}')
        else:
            self.get_logger().error(
                f'Command length mismatch: got {len(msg.data)}, '
                f'expected {len(self.joint_names)}'
            )

    def control_loop(self):
        """Main control loop that publishes joint states"""
        # Create and populate joint state message
        joint_state_msg = JointState()
        
        # Set timestamp
        joint_state_msg.header.stamp = self.get_clock().now().to_msg()
        joint_state_msg.header.frame_id = 'base_link'
        
        # Set joint names and state values
        joint_state_msg.name = self.joint_names
        joint_state_msg.position = self.joint_positions
        joint_state_msg.velocity = self.joint_velocities
        joint_state_msg.effort = self.joint_efforts
        
        # Publish the joint state
        self.joint_state_pub.publish(joint_state_msg)


def main(args=None):
    rclpy.init(args=args)
    
    node = HumanoidControlNode()
    
    # Create a test command publisher to send example commands
    cmd_publisher = node.create_publisher(
        Float64MultiArray, 
        'joint_commands', 
        10
    )
    
    # Send example commands in a timer
    def send_test_commands():
        # Create example commands for a simple movement
        cmd_msg = Float64MultiArray()
        t = node.get_clock().now().nanoseconds / 1e9  # time in seconds
        
        # Generate oscillating commands for demonstration
        cmd_msg.data = [
            math.sin(t * 0.5),           # right_hip_joint
            math.sin(t * 0.5 + 1.0),     # right_knee_joint
            math.sin(t * 0.5 + 2.0),     # right_ankle_joint
            math.sin(t * 0.5 + 0.5),     # left_hip_joint
            math.sin(t * 0.5 + 1.5),     # left_knee_joint
            math.sin(t * 0.5 + 2.5),     # left_ankle_joint
        ]
        
        cmd_publisher.publish(cmd_msg)
    
    # Create a timer to send test commands
    cmd_timer = node.create_timer(0.5, send_test_commands)
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down Humanoid Control Node')
    finally:
        cmd_timer.destroy()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()