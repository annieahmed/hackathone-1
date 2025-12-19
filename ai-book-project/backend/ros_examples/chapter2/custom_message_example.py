#!/usr/bin/env python3
# Custom message example for humanoid robot
# File: custom_message_example.py

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray, Bool, Header
from builtin_interfaces.msg import Time
import time
import numpy as np


class HumanoidCustomMessageDemo(Node):
    def __init__(self):
        super().__init__('humanoid_custom_message_demo')
        
        # Joint names for our humanoid
        self.joint_names = [
            'right_hip_joint', 'right_knee_joint', 'right_ankle_joint',
            'left_hip_joint', 'left_knee_joint', 'left_ankle_joint'
        ]
        
        # Initialize joint data
        self.joint_positions = [0.0] * len(self.joint_names)
        self.joint_temperatures = [25.0] * len(self.joint_names)  # Default temp
        self.joint_limits_active = [False] * len(self.joint_names)
        self.joint_fault_status = [False] * len(self.joint_names)
        
        # Publisher for joint states
        self.joint_state_pub = self.create_publisher(
            JointState, 
            'joint_states', 
            10
        )
        
        # Publisher for extended joint data using standard message as container
        self.extended_data_pub = self.create_publisher(
            Float64MultiArray,
            'humanoid_extended_data',
            10
        )
        
        # Timer for publishing data
        self.pub_timer = self.create_timer(0.1, self.publish_data)
        
        # Simulate changing joint temperatures
        self.temp_timer = self.create_timer(2.0, self.update_temperatures)
        
        self.get_logger().info('Humanoid Custom Message Demo initialized')

    def publish_data(self):
        """Publish joint state and extended data"""
        # Publish standard JointState
        joint_state_msg = JointState()
        joint_state_msg.header.stamp = self.get_clock().now().to_msg()
        joint_state_msg.header.frame_id = 'humanoid_base'
        joint_state_msg.name = self.joint_names
        joint_state_msg.position = self.joint_positions
        joint_state_msg.velocity = [0.0] * len(self.joint_names)  # For simplicity
        joint_state_msg.effort = [0.0] * len(self.joint_names)   # For simplicity
        
        self.joint_state_pub.publish(joint_state_msg)
        
        # Publish extended data as Float64MultiArray
        # Format: [temperatures..., limits_active_as_floats..., fault_status_as_floats...]
        extended_msg = Float64MultiArray()
        n_joints = len(self.joint_names)
        
        # Encode boolean values as floats for transport
        limits_as_floats = [float(status) for status in self.joint_limits_active]
        faults_as_floats = [float(status) for status in self.joint_fault_status]
        
        # Concatenate all data
        extended_msg.data = (
            self.joint_temperatures + 
            limits_as_floats + 
            faults_as_floats
        )
        
        self.extended_data_pub.publish(extended_msg)
        
        # Log temperature if any joint is getting hot
        for i, temp in enumerate(self.joint_temperatures):
            if temp > 50.0:
                self.get_logger().warn(
                    f'Joint {self.joint_names[i]} temperature high: {temp:.1f}°C'
                )

    def update_temperatures(self):
        """Simulate changing joint temperatures"""
        for i in range(len(self.joint_temperatures)):
            # Simulate temperature changes based on simulated activity
            self.joint_temperatures[i] += np.random.normal(0, 0.5)
            # Keep temperatures reasonable
            self.joint_temperatures[i] = max(20.0, min(80.0, self.joint_temperatures[i]))
        
        self.get_logger().debug(
            f'Updated joint temperatures: {self.joint_temperatures}'
        )


def main(args=None):
    rclpy.init(args=args)
    
    node = HumanoidCustomMessageDemo()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down Humanoid Custom Message Demo')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()