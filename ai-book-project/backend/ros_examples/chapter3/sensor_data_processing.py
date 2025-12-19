#!/usr/bin/env python3
# Sensor data processing example for AI integration
# File: sensor_data_processing.py

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState, Imu, Image
from std_msgs.msg import Float64MultiArray
import numpy as np
import math
from collections import deque
import threading


class SensorDataProcessor(Node):
    """
    Processes sensor data from multiple sources for AI consumption
    """
    def __init__(self):
        super().__init__('sensor_data_processor')
        
        # Define humanoid joints
        self.joint_names = [
            'left_hip_joint', 'left_knee_joint', 'left_ankle_joint',
            'right_hip_joint', 'right_knee_joint', 'right_ankle_joint'
        ]
        
        # Initialize sensor data storage
        self.joint_state_data = {
            'position': [0.0] * len(self.joint_names),
            'velocity': [0.0] * len(self.joint_names),
            'effort': [0.0] * len(self.joint_names)
        }
        
        self.imu_data = {
            'orientation': [0.0, 0.0, 0.0, 1.0],  # x, y, z, w
            'angular_velocity': [0.0, 0.0, 0.0],
            'linear_acceleration': [0.0, 0.0, 0.0]
        }
        
        # Data buffers for temporal processing
        self.joint_buffer = deque(maxlen=10)
        self.imu_buffer = deque(maxlen=10)
        
        # Subscribers for sensor data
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
        
        # Publisher for processed sensor data
        self.ai_sensor_pub = self.create_publisher(
            Float64MultiArray,
            '/ai_sensor_input',
            10
        )
        
        # Timer to periodically process and publish data
        self.process_timer = self.create_timer(0.05, self.process_and_publish_data)  # 20 Hz
        
        self.get_logger().info('Sensor Data Processor initialized')

    def joint_state_callback(self, msg):
        """Process incoming joint state messages"""
        try:
            # Update current joint state
            for i, name in enumerate(msg.name):
                if name in self.joint_names:
                    idx = self.joint_names.index(name)
                    if i < len(msg.position):
                        self.joint_state_data['position'][idx] = msg.position[i]
                    if i < len(msg.velocity):
                        self.joint_state_data['velocity'][idx] = msg.velocity[i]
                    if i < len(msg.effort):
                        self.joint_state_data['effort'][idx] = msg.effort[i]
            
            # Add to buffer for temporal processing
            self.joint_buffer.append({
                'position': self.joint_state_data['position'][:],
                'velocity': self.joint_state_data['velocity'][:],
                'effort': self.joint_state_data['effort'][:]
            })
        
        except Exception as e:
            self.get_logger().error(f'Error in joint state callback: {e}')

    def imu_callback(self, msg):
        """Process incoming IMU messages"""
        try:
            # Update current IMU data
            self.imu_data['orientation'] = [
                msg.orientation.x,
                msg.orientation.y,
                msg.orientation.z,
                msg.orientation.w
            ]
            
            self.imu_data['angular_velocity'] = [
                msg.angular_velocity.x,
                msg.angular_velocity.y,
                msg.angular_velocity.z
            ]
            
            self.imu_data['linear_acceleration'] = [
                msg.linear_acceleration.x,
                msg.linear_acceleration.y,
                msg.linear_acceleration.z
            ]
            
            # Add to buffer for temporal processing
            self.imu_buffer.append({
                'orientation': self.imu_data['orientation'][:],
                'angular_velocity': self.imu_data['angular_velocity'][:],
                'linear_acceleration': self.imu_data['linear_acceleration'][:]
            })
        
        except Exception as e:
            self.get_logger().error(f'Error in IMU callback: {e}')

    def process_and_publish_data(self):
        """
        Process buffered sensor data and publish for AI consumption
        """
        try:
            # Extract features from sensor data
            features = self.extract_sensor_features()
            
            # Publish the features
            feature_msg = Float64MultiArray()
            feature_msg.data = features.tolist()
            self.ai_sensor_pub.publish(feature_msg)
            
        except Exception as e:
            self.get_logger().error(f'Error processing sensor data: {e}')

    def extract_sensor_features(self):
        """
        Extract meaningful features from buffered sensor data
        """
        # Start with zeros in case we don't have data
        features = np.zeros(30)  # 30 feature values
        
        # Extract IMU features
        if self.imu_buffer:
            latest_imu = self.imu_buffer[-1]
            
            # Convert quaternion to roll, pitch, yaw
            q = latest_imu['orientation']
            w, x, y, z = q[3], q[0], q[1], q[2]
            
            # Roll (x-axis rotation)
            sinr_cosp = 2 * (w * x + y * z)
            cosr_cosp = 1 - 2 * (x * x + y * y)
            roll = np.arctan2(sinr_cosp, cosr_cosp)
            
            # Pitch (y-axis rotation)
            sinp = 2 * (w * y - z * x)
            if abs(sinp) >= 1:
                pitch = np.copysign(np.pi / 2, sinp)
            else:
                pitch = np.arcsin(sinp)
            
            # Yaw (z-axis rotation)
            siny_cosp = 2 * (w * z + x * y)
            cosy_cosp = 1 - 2 * (y * y + z * z)
            yaw = np.arctan2(siny_cosp, cosy_cosp)
            
            # Calculate acceleration magnitude
            acc_mag = np.linalg.norm(latest_imu['linear_acceleration'])
            
            # Calculate angular velocity magnitude
            ang_vel_mag = np.linalg.norm(latest_imu['angular_velocity'])
            
            # Store IMU features (6 values)
            features[0] = roll
            features[1] = pitch
            features[2] = yaw
            features[3] = acc_mag
            features[4] = ang_vel_mag
            features[5] = latest_imu['linear_acceleration'][2]  # Z acceleration (gravity)
        
        # Extract joint features
        if self.joint_buffer:
            latest_joints = self.joint_buffer[-1]
            
            # Store joint positions (first 6 values, one for each joint)
            for i in range(min(len(latest_joints['position']), 6)):
                features[6 + i] = latest_joints['position'][i]
            
            # Store joint velocities (next 6 values)
            for i in range(min(len(latest_joints['velocity']), 6)):
                features[12 + i] = latest_joints['velocity'][i]
            
            # Store joint efforts (next 6 values)
            for i in range(min(len(latest_joints['effort']), 6)):
                features[18 + i] = latest_joints['effort'][i]
        
        # Calculate temporal features from buffers if we have multiple readings
        if len(self.imu_buffer) > 1:
            # Calculate change in orientation
            oldest_imu = self.imu_buffer[0]
            newest_imu = self.imu_buffer[-1]
            
            # Change in Z acceleration
            acc_change = newest_imu['linear_acceleration'][2] - oldest_imu['linear_acceleration'][2]
            features[24] = acc_change
            
            # Change in angular velocity magnitude
            old_ang_vel_mag = np.linalg.norm(oldest_imu['angular_velocity'])
            new_ang_vel_mag = np.linalg.norm(newest_imu['angular_velocity'])
            ang_vel_change = new_ang_vel_mag - old_ang_vel_mag
            features[25] = ang_vel_change
        
        if len(self.joint_buffer) > 1:
            # Calculate average joint velocity change
            oldest_joints = self.joint_buffer[0]
            newest_joints = self.joint_buffer[-1]
            
            vel_change_sum = 0
            for i in range(len(newest_joints['velocity'])):
                vel_change_sum += abs(newest_joints['velocity'][i] - oldest_joints['velocity'][i])
            
            features[26] = vel_change_sum / len(newest_joints['velocity'])
        
        # Add some derived features
        # Average joint position
        avg_pos = 0
        pos_count = 0
        if self.joint_buffer:
            latest = self.joint_buffer[-1]
            for pos in latest['position']:
                avg_pos += abs(pos)
                pos_count += 1
        
        if pos_count > 0:
            features[27] = avg_pos / pos_count
        else:
            features[27] = 0

        # Balance indicator (roll + pitch magnitude)
        features[28] = abs(features[0]) + abs(features[1])  # |roll| + |pitch|
        
        # Activity indicator (sum of abs angular velocities)
        if self.imu_buffer:
            latest = self.imu_buffer[-1]
            activity = sum(abs(v) for v in latest['angular_velocity'])
            features[29] = activity
        
        return features


def main(args=None):
    rclpy.init(args=args)
    
    node = SensorDataProcessor()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down Sensor Data Processor')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()