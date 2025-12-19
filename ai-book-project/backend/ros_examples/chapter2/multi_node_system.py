#!/usr/bin/env python3
# Multi-node system example for humanoid robot
# File: multi_node_system.py

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState, Imu
from std_msgs.msg import Float64, String, Bool
from geometry_msgs.msg import Twist, Vector3
import time
import math
import threading


class JointStateProvider(Node):
    """Simulates providing real joint state data from a humanoid robot"""
    def __init__(self):
        super().__init__('joint_state_provider')
        
        self.joint_names = [
            'left_hip_joint', 'left_knee_joint', 'left_ankle_joint',
            'right_hip_joint', 'right_knee_joint', 'right_ankle_joint'
        ]
        
        self.joint_positions = [0.0] * len(self.joint_names)
        self.joint_velocities = [0.0] * len(self.joint_names)
        self.joint_efforts = [0.0] * len(self.joint_names)
        
        self.publisher = self.create_publisher(
            JointState,
            'joint_states',
            10
        )
        
        self.timer = self.create_timer(0.02, self.publish_joint_states)  # 50 Hz
        self.get_logger().info('Joint State Provider initialized')

    def publish_joint_states(self):
        t = self.get_clock().now().nanoseconds / 1e9  # time in seconds
        
        # Simulate changing joint positions
        for i in range(len(self.joint_names)):
            if i % 3 == 0:  # Hip joints
                self.joint_positions[i] = math.sin(t * 0.5 + i) * 0.1
            elif i % 3 == 1:  # Knee joints
                self.joint_positions[i] = math.sin(t * 0.5 + i + 1) * 0.2
            else:  # Ankle joints
                self.joint_positions[i] = math.sin(t * 0.5 + i + 2) * 0.05
        
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'humanoid_base'
        
        msg.name = self.joint_names
        msg.position = self.joint_positions
        msg.velocity = self.joint_velocities
        msg.effort = self.joint_efforts
        
        self.publisher.publish(msg)


class IMUSensorSimulator(Node):
    """Simulates providing IMU data from a humanoid robot's torso"""
    def __init__(self):
        super().__init__('imu_sensor_simulator')
        
        self.publisher = self.create_publisher(
            Imu,
            'imu_data',
            10
        )
        
        self.timer = self.create_timer(0.05, self.publish_imu_data)  # 20 Hz
        self.get_logger().info('IMU Sensor Simulator initialized')

    def publish_imu_data(self):
        msg = Imu()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'torso_imu'
        
        t = self.get_clock().now().nanoseconds / 1e9  # time in seconds
        
        # Simulate IMU data with some variations
        msg.orientation.x = 0.0
        msg.orientation.y = 0.0
        msg.orientation.z = math.sin(t * 0.2) * 0.05
        msg.orientation.w = math.sqrt(1 - msg.orientation.z**2)
        
        # Simulate slight angular velocities
        msg.angular_velocity.x = math.sin(t * 0.3) * 0.01
        msg.angular_velocity.y = math.cos(t * 0.3) * 0.01
        msg.angular_velocity.z = 0.0
        
        # Simulate linear acceleration (with gravity)
        msg.linear_acceleration.x = math.cos(t * 0.4) * 0.1
        msg.linear_acceleration.y = math.sin(t * 0.4) * 0.1
        msg.linear_acceleration.z = 9.81  # gravity
        
        self.publisher.publish(msg)


class BalanceController(Node):
    """Simple balance controller that monitors IMU data and adjusts joint commands"""
    def __init__(self):
        super().__init__('balance_controller')
        
        self.imu_subscription = self.create_subscription(
            Imu,
            'imu_data',
            self.imu_callback,
            10
        )
        
        self.joint_command_publisher = self.create_publisher(
            JointState,
            'joint_commands',
            10
        )
        
        self.joint_names = [
            'left_hip_joint', 'left_knee_joint', 'left_ankle_joint',
            'right_hip_joint', 'right_knee_joint', 'right_ankle_joint'
        ]
        
        self.get_logger().info('Balance Controller initialized')

    def imu_callback(self, msg):
        # Extract roll and pitch from quaternion
        # Simplified calculation for demonstration
        x = msg.orientation.x
        y = msg.orientation.y
        z = msg.orientation.z
        w = msg.orientation.w
        
        # Calculate approximate roll and pitch (simplified)
        sinr_cosp = 2 * (w * x + y * z)
        cosr_cosp = 1 - 2 * (x * x + y * y)
        roll = math.atan2(sinr_cosp, cosr_cosp)
        
        sinp = 2 * (w * y - z * x)
        pitch = math.asin(sinp)
        
        # Log if robot is tilting significantly
        if abs(roll) > 0.1 or abs(pitch) > 0.1:
            self.get_logger().warn(
                f'Humanoid tilt detected - Roll: {roll:.3f}, Pitch: {pitch:.3f}'
            )
        
        # Generate corrective commands based on tilt
        # This is a very simplified balance controller
        corrective_commands = JointState()
        corrective_commands.name = self.joint_names
        corrective_commands.position = [0.0] * len(self.joint_names)
        
        # Apply minimal corrections based on tilt
        corrective_commands.position[0] = -roll * 0.5  # Left hip
        corrective_commands.position[3] = -roll * 0.5  # Right hip
        corrective_commands.position[2] = pitch * 0.3  # Left ankle
        corrective_commands.position[5] = pitch * 0.3  # Right ankle
        
        # Publish corrective commands
        corrective_commands.header.stamp = self.get_clock().now().to_msg()
        corrective_commands.header.frame_id = 'balance_controller'
        self.joint_command_publisher.publish(corrective_commands)


class WalkController(Node):
    """Simple controller to generate walking pattern commands"""
    def __init__(self):
        super().__init__('walk_controller')
        
        self.joint_command_publisher = self.create_publisher(
            JointState,
            'joint_commands',
            10
        )
        
        self.joint_names = [
            'left_hip_joint', 'left_knee_joint', 'left_ankle_joint',
            'right_hip_joint', 'right_knee_joint', 'right_ankle_joint'
        ]
        
        self.timer = self.create_timer(0.1, self.publish_walk_commands)
        
        self.walk_phase = 0.0
        self.walk_enabled = True
        
        self.get_logger().info('Walk Controller initialized')

    def publish_walk_commands(self):
        if not self.walk_enabled:
            return
            
        # Generate walking pattern
        self.walk_phase += 0.1  # Adjust this to change walk speed
        
        walk_commands = JointState()
        walk_commands.name = self.joint_names
        walk_commands.position = [0.0] * len(self.joint_names)
        
        # Simple walking gait for demonstration
        left_hip = math.sin(self.walk_phase) * 0.2
        right_hip = math.sin(self.walk_phase + math.pi) * 0.2
        
        left_knee = math.sin(self.walk_phase * 2) * 0.1
        right_knee = math.sin(self.walk_phase * 2 + math.pi) * 0.1
        
        walk_commands.position[0] = left_hip    # left_hip_joint
        walk_commands.position[1] = left_knee   # left_knee_joint
        walk_commands.position[3] = right_hip   # right_hip_joint
        walk_commands.position[4] = right_knee  # right_knee_joint
        
        walk_commands.header.stamp = self.get_clock().now().to_msg()
        walk_commands.header.frame_id = 'walk_controller'
        self.joint_command_publisher.publish(walk_commands)


def main(args=None):
    rclpy.init(args=args)
    
    # Create all nodes
    joint_provider = JointStateProvider()
    imu_simulator = IMUSensorSimulator()
    balance_controller = BalanceController()
    walk_controller = WalkController()
    
    # Use MultiThreadedExecutor to run all nodes together
    executor = rclpy.executors.MultiThreadedExecutor(num_threads=4)
    executor.add_node(joint_provider)
    executor.add_node(imu_simulator)
    executor.add_node(balance_controller)
    executor.add_node(walk_controller)
    
    try:
        executor.spin()
    except KeyboardInterrupt:
        joint_provider.get_logger().info('Shutting down multi-node system')
    finally:
        joint_provider.destroy_node()
        imu_simulator.destroy_node()
        balance_controller.destroy_node()
        walk_controller.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()