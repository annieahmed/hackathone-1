---
title: Sensor Data Flow from ROS 2 to AI
sidebar_position: 3
---

# Sensor Data Flow from ROS 2 to AI

## Learning Objectives

By the end of this section, you will be able to:

- Extract sensor data from ROS 2 topics for AI processing
- Preprocess sensor data to make it suitable for AI algorithms
- Handle different sensor types (IMU, cameras, joint encoders, etc.)
- Manage sensor data synchronization for AI algorithms
- Implement data buffering and windowing for AI systems

## Sensor Data Pipeline Architecture

The flow of sensor data from ROS 2 to AI algorithms typically follows this pattern:

```
Physical Sensors → ROS 2 Drivers → ROS 2 Topics → AI Data Preprocessor → AI Algorithm
```

Each stage has specific responsibilities:
- **Physical Sensors**: Generate raw measurements
- **ROS 2 Drivers**: Convert to standard ROS 2 message types
- **ROS 2 Topics**: Transport messages with appropriate QoS
- **AI Data Preprocessor**: Transform to AI-friendly formats
- **AI Algorithm**: Perform decision making using sensor data

## Processing Different Sensor Types

### IMU Data Processing

IMU (Inertial Measurement Unit) data is critical for humanoid balance. Here's how to process it for AI:

```python
# sensor_data_processor.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu, JointState
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Point
from std_msgs.msg import Float64MultiArray
import numpy as np
import quaternion  # For quaternion operations
import threading
import time
from collections import deque


class SensorDataProcessor(Node):
    """
    Processes sensor data from ROS 2 for AI algorithm consumption.
    Demonstrates proper handling of different sensor types.
    """
    def __init__(self):
        super().__init__('sensor_data_processor')
        
        # Initialize sensor data storage
        self.imu_data = {
            'orientation': np.array([0.0, 0.0, 0.0, 1.0]),  # x, y, z, w quaternion
            'angular_velocity': np.array([0.0, 0.0, 0.0]),
            'linear_acceleration': np.array([0.0, 0.0, 0.0]),
            'timestamp': 0
        }
        
        self.joint_states = {
            'position': [],
            'velocity': [],
            'effort': [],
            'name': [],
            'timestamp': 0
        }
        
        # Buffer for time-series processing
        self.imu_buffer = deque(maxlen=20)  # Keep last 20 readings
        self.joint_buffer = deque(maxlen=10)  # Keep last 10 readings
        
        # Subscribers for different sensor types
        self.imu_sub = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10
        )
        
        self.joint_state_sub = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )
        
        # Publisher for processed data ready for AI
        self.processed_data_pub = self.create_publisher(
            Float64MultiArray,
            '/ai_sensor_input',
            10
        )
        
        # Timer to periodically process and publish data for AI
        self.process_timer = self.create_timer(0.05, self.process_and_publish_data)  # 20 Hz
        
        self.get_logger().info('Sensor Data Processor initialized')

    def imu_callback(self, msg):
        """Process IMU messages and store data"""
        try:
            # Extract orientation quaternion
            self.imu_data['orientation'] = np.array([
                msg.orientation.x,
                msg.orientation.y,
                msg.orientation.z,
                msg.orientation.w
            ])
            
            # Extract angular velocity
            self.imu_data['angular_velocity'] = np.array([
                msg.angular_velocity.x,
                msg.angular_velocity.y,
                msg.angular_velocity.z
            ])
            
            # Extract linear acceleration
            self.imu_data['linear_acceleration'] = np.array([
                msg.linear_acceleration.x,
                msg.linear_acceleration.y,
                msg.linear_acceleration.z
            ])
            
            # Store timestamp
            self.imu_data['timestamp'] = msg.header.stamp.sec + msg.header.stamp.nanosec / 1e9
            
            # Add to buffer
            self.imu_buffer.append({
                'orientation': self.imu_data['orientation'].copy(),
                'angular_velocity': self.imu_data['angular_velocity'].copy(),
                'linear_acceleration': self.imu_data['linear_acceleration'].copy(),
                'timestamp': self.imu_data['timestamp']
            })
            
        except Exception as e:
            self.get_logger().error(f'Error processing IMU data: {e}')

    def joint_state_callback(self, msg):
        """Process joint state messages and store data"""
        try:
            self.joint_states['name'] = list(msg.name)
            self.joint_states['position'] = list(msg.position)
            self.joint_states['velocity'] = list(msg.velocity)
            self.joint_states['effort'] = list(msg.effort)
            self.joint_states['timestamp'] = msg.header.stamp.sec + msg.header.stamp.nanosec / 1e9
            
            # Add to buffer (only with position info)
            if len(self.joint_states['position']) > 0:
                self.joint_buffer.append({
                    'position': self.joint_states['position'][:],  # Copy the list
                    'velocity': self.joint_states['velocity'][:],
                    'effort': self.joint_states['effort'][:],
                    'timestamp': self.joint_states['timestamp'],
                    'name': self.joint_states['name'][:]
                })
                
        except Exception as e:
            self.get_logger().error(f'Error processing joint state: {e}')

    def process_and_publish_data(self):
        """Process buffered sensor data and publish for AI consumption"""
        # Extract features from IMU data
        imu_features = self.extract_imu_features()
        
        # Extract features from joint data
        joint_features = self.extract_joint_features()
        
        # Combine all features into a single array for AI
        combined_features = np.concatenate([imu_features, joint_features])
        
        # Create and publish message
        ai_input_msg = Float64MultiArray()
        ai_input_msg.data = combined_features.tolist()
        self.processed_data_pub.publish(ai_input_msg)

    def extract_imu_features(self):
        """Extract relevant features from IMU data for AI"""
        if not self.imu_buffer:
            return np.zeros(12)  # Return zero features if no data
        
        # Get the most recent IMU reading
        recent_imu = self.imu_buffer[-1]
        
        # Convert quaternion to roll, pitch, yaw
        q = recent_imu['orientation']
        # Extract roll, pitch, yaw from quaternion (simplified calculation)
        # In a real system, use proper quaternion to Euler conversion
        sinr_cosp = 2 * (q[3] * q[0] + q[1] * q[2])
        cosr_cosp = 1 - 2 * (q[0] * q[0] + q[1] * q[1])
        roll = np.arctan2(sinr_cosp, cosr_cosp)
        
        sinp = 2 * (q[3] * q[1] - q[2] * q[0])
        if np.abs(sinp) >= 1:
            pitch = np.copysign(np.pi / 2, sinp)  # Use 90 degrees if out of range
        else:
            pitch = np.arcsin(sinp)
        
        siny_cosp = 2 * (q[3] * q[2] + q[0] * q[1])
        cosy_cosp = 1 - 2 * (q[1] * q[1] + q[2] * q[2])
        yaw = np.arctan2(siny_cosp, cosy_cosp)
        
        # Calculate magnitude of linear acceleration (for detecting impacts)
        accel_magnitude = np.linalg.norm(recent_imu['linear_acceleration'])
        
        # Calculate magnitude of angular velocity (for detecting rapid movements)
        ang_vel_magnitude = np.linalg.norm(recent_imu['angular_velocity'])
        
        # If we have multiple readings, calculate trends
        if len(self.imu_buffer) > 1:
            # Calculate acceleration change between recent readings
            older_imu = self.imu_buffer[0]  # Oldest in buffer
            accel_change = np.linalg.norm(
                recent_imu['linear_acceleration'] - older_imu['linear_acceleration']
            )
            ang_vel_change = np.linalg.norm(
                recent_imu['angular_velocity'] - older_imu['angular_velocity']
            )
        else:
            accel_change = 0.0
            ang_vel_change = 0.0
        
        # Return extracted features as array
        return np.array([
            roll,              # 0: Roll angle
            pitch,             # 1: Pitch angle
            yaw,               # 2: Yaw angle
            accel_magnitude,   # 3: Acceleration magnitude
            ang_vel_magnitude, # 4: Angular velocity magnitude
            accel_change,      # 5: Change in acceleration
            ang_vel_change,    # 6: Change in angular velocity
            recent_imu['linear_acceleration'][0],  # 7: X acceleration
            recent_imu['linear_acceleration'][1],  # 8: Y acceleration
            recent_imu['linear_acceleration'][2],  # 9: Z acceleration (gravity + motion)
            recent_imu['angular_velocity'][0],     # 10: X angular velocity
            recent_imu['angular_velocity'][1],     # 11: Y angular velocity
            recent_imu['angular_velocity'][2]      # 12: Z angular velocity
        ])

    def extract_joint_features(self):
        """Extract relevant features from joint data for AI"""
        if not self.joint_buffer:
            # Return zeros if no joint data (assuming 12 joints for humanoid)
            return np.zeros(36)  # 12 joints * 3 values (pos, vel, effort) each
        
        # Get the most recent joint state
        recent_joints = self.joint_buffer[-1]
        
        # Calculate features for each joint
        positions = np.array(recent_joints['position'])
        velocities = np.array(recent_joints['velocity'])
        efforts = np.array(recent_joints['effort'])
        
        # For humanoid robots, we might want to separate different limb features
        # This example assumes a simple concatenation of all values
        if len(positions) > 0:
            # Limit to first 12 joints if more are present (for humanoid)
            n_joints = min(len(positions), 12)
            joint_features = np.concatenate([
                positions[:n_joints],
                velocities[:n_joints],
                efforts[:n_joints]
            ])
            
            # Pad with zeros if fewer than 12 joints
            if n_joints < 12:
                zeros_to_add = (12 - n_joints) * 3  # 3 values per joint
                joint_features = np.concatenate([joint_features, np.zeros(zeros_to_add)])
        else:
            joint_features = np.zeros(36)  # 12 joints * 3 values each
        
        return joint_features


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
```

## Data Synchronization

When working with multiple sensors, data synchronization is crucial for AI algorithms. Here's an approach to handle sensor synchronization:

```python
# sync_sensor_data.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu, JointState
from message_filters import ApproximateTimeSynchronizer, Subscriber
from std_msgs.msg import Float64MultiArray
import numpy as np


class SynchronizedSensorProcessor(Node):
    """
    Alternative approach using message_filters for better synchronization
    when multiple sensors need to be processed together.
    """
    def __init__(self):
        super().__init__('synchronized_sensor_processor')
        
        # Create subscribers for each sensor type
        self.imu_sub = Subscriber(self, Imu, '/imu/data')
        self.joint_sub = Subscriber(self, JointState, '/joint_states')
        
        # Synchronize the topics with a time tolerance (0.1 seconds)
        self.sync = ApproximateTimeSynchronizer(
            [self.imu_sub, self.joint_sub],
            queue_size=10,
            slop=0.1  # Time tolerance for matching messages
        )
        self.sync.registerCallback(self.sync_callback)
        
        # Publisher for synchronized data
        self.sync_data_pub = self.create_publisher(
            Float64MultiArray,
            '/sync_sensor_input',
            10
        )
        
        self.get_logger().info('Synchronized Sensor Processor initialized')
    
    def sync_callback(self, imu_msg, joint_msg):
        """
        Callback for when synchronized sensor messages are received
        """
        try:
            # Process synchronized data together
            processed_data = self.process_synchronized_data(imu_msg, joint_msg)
            
            # Publish the combined data
            output_msg = Float64MultiArray()
            output_msg.data = processed_data
            self.sync_data_pub.publish(output_msg)
            
        except Exception as e:
            self.get_logger().error(f'Error in sync callback: {e}')
    
    def process_synchronized_data(self, imu_msg, joint_msg):
        """
        Process synchronized IMU and joint data together
        """
        # Extract IMU features
        imu_features = self.extract_imu_features(imu_msg)
        
        # Extract joint features
        joint_features = self.extract_joint_features(joint_msg)
        
        # Combine into a single feature vector
        combined_features = np.concatenate([imu_features, joint_features])
        
        return combined_features.tolist()
    
    def extract_imu_features(self, msg):
        """
        Extract features from IMU message
        """
        # Similar to previous implementation but from message directly
        w, x, y, z = msg.orientation.w, msg.orientation.x, msg.orientation.y, msg.orientation.z
        
        # Calculate roll, pitch, yaw from quaternion
        sinr_cosp = 2 * (w * x + y * z)
        cosr_cosp = 1 - 2 * (x * x + y * y)
        roll = np.arctan2(sinr_cosp, cosr_cosp)
        
        sinp = 2 * (w * y - z * x)
        pitch = np.arcsin(sinp)
        
        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        yaw = np.arctan2(siny_cosp, cosy_cosp)
        
        return np.array([
            roll, pitch, yaw,
            msg.linear_acceleration.x,
            msg.linear_acceleration.y,
            msg.linear_acceleration.z,
            msg.angular_velocity.x,
            msg.angular_velocity.y,
            msg.angular_velocity.z
        ])
    
    def extract_joint_features(self, msg):
        """
        Extract features from JointState message
        """
        if not msg.position:
            return np.zeros(36)  # 12 joints * 3 values each
        
        # Limit to first 12 joints
        n_joints = min(len(msg.position), 12)
        positions = np.array(msg.position[:n_joints])
        velocities = np.array(msg.velocity[:n_joints])
        efforts = np.array(msg.effort[:n_joints])
        
        # Create feature vector
        features = np.concatenate([
            positions, velocities, efforts
        ])
        
        # Pad with zeros if needed
        if len(features) < 36:
            features = np.concatenate([features, np.zeros(36 - len(features))])
        
        return features


def main_sync(args=None):
    rclpy.init(args=args)
    
    node = SynchronizedSensorProcessor()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down Synchronized Sensor Processor')
    finally:
        node.destroy_node()
        rclpy.shutdown()
```

## Data Preprocessing for AI

For AI algorithms to work effectively, sensor data often needs preprocessing:

```python
# sensor_preprocessing.py
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler
import scipy.signal as signal


class SensorPreprocessor:
    """
    Preprocesses sensor data for AI algorithms
    """
    def __init__(self, feature_size):
        self.feature_size = feature_size
        self.scaler = StandardScaler()
        self.scaler_initialized = False
        
        # For temporal processing
        self.temporal_buffer = []
        self.buffer_size = 10  # Keep 10 time steps
    
    def preprocess(self, raw_features):
        """
        Apply preprocessing to raw sensor features
        """
        features = np.array(raw_features)
        
        # Handle the case where features contain NaN or infinite values
        features = np.nan_to_num(features, nan=0.0, posinf=1.0, neginf=-1.0)
        
        # Reshape if needed (standardize single sample)
        if features.ndim == 1:
            features = features.reshape(1, -1)
        
        # Initialize scaler if not done yet
        if not self.scaler_initialized:
            self.scaler.fit(features)
            self.scaler_initialized = True
        else:
            # Apply standardization
            features = self.scaler.transform(features)
        
        # Optional: Apply low-pass filtering to smooth sensor data
        # This is particularly useful for noisy sensor readings
        if len(self.temporal_buffer) < self.buffer_size:
            # Initialize buffer
            self.temporal_buffer.append(features.copy())
            return features.flatten()
        else:
            # Add new data
            self.temporal_buffer.append(features.copy())
            # Remove oldest
            self.temporal_buffer.pop(0)
            
            # Apply moving average
            averaged_features = np.mean(self.temporal_buffer, axis=0)
            return averaged_features.flatten()
    
    def reset(self):
        """
        Reset the preprocessor state
        """
        self.scaler_initialized = False
        self.temporal_buffer = []
```

## Humanoid-Specific Sensor Processing

Humanoid robots have specific sensor requirements:

```python
# humanoid_sensor_processing.py
import numpy as np


class HumanoidSensorProcessor:
    """
    Specialized sensor processing for humanoid robots
    """
    
    def __init__(self):
        # Define joint groups for humanoid
        self.left_leg_joints = ['left_hip_joint', 'left_knee_joint', 'left_ankle_joint']
        self.right_leg_joints = ['right_hip_joint', 'right_knee_joint', 'right_ankle_joint']
        self.left_arm_joints = ['left_shoulder_joint', 'left_elbow_joint', 'left_wrist_joint']
        self.right_arm_joints = ['right_shoulder_joint', 'right_elbow_joint', 'right_wrist_joint']
    
    def extract_balance_features(self, joint_positions, joint_velocities, imu_orientation):
        """
        Extract features relevant for humanoid balance control
        """
        # Calculate center of mass approximation (simplified)
        # In a real system, this would use full kinematic chain
        hip_pos_left = self._get_joint_position(joint_positions, self.left_leg_joints[0])
        hip_pos_right = self._get_joint_position(joint_positions, self.right_leg_joints[0])
        
        if hip_pos_left is not None and hip_pos_right is not None:
            # Approximate CoM X position
            com_x = (hip_pos_left + hip_pos_right) / 2.0
        else:
            com_x = 0.0
        
        # Extract roll and pitch from IMU for balance
        roll, pitch = self._extract_roll_pitch(imu_orientation)
        
        # Calculate joint position deviations from neutral
        neutral_positions = [0.0, 0.0, 0.0]  # Hip, knee, ankle neutral
        leg_deviation = 0.0
        
        for joint_name in self.left_leg_joints + self.right_leg_joints:
            pos = self._get_joint_position(joint_positions, joint_name)
            if pos is not None:
                leg_deviation += abs(pos)  # Sum absolute deviations
        
        return np.array([
            com_x,           # 0: Approximate CoM X
            roll,            # 1: IMU roll
            pitch,           # 2: IMU pitch
            leg_deviation    # 3: Sum of leg joint deviations
        ])
    
    def _get_joint_position(self, joint_positions, joint_name):
        """
        Helper to get joint position by name
        """
        try:
            idx = joint_positions['name'].index(joint_name)
            return joint_positions['position'][idx]
        except (ValueError, IndexError):
            return None
    
    def _extract_roll_pitch(self, orientation_quat):
        """
        Extract roll and pitch from quaternion
        """
        w, x, y, z = orientation_quat
        
        # Roll (x-axis rotation)
        sinr_cosp = 2 * (w * x + y * z)
        cosr_cosp = 1 - 2 * (x * x + y * y)
        roll = np.arctan2(sinr_cosp, cosr_cosp)
        
        # Pitch (y-axis rotation)
        sinp = 2 * (w * y - z * x)
        pitch = np.arcsin(sinp)
        
        return roll, pitch
```

## Summary

In this section, we explored how sensor data flows from ROS 2 to AI algorithms. We covered:

1. **Data Pipeline Architecture**: The systematic flow from physical sensors to AI algorithms
2. **Processing Different Sensor Types**: How to handle IMU, joint states, and other sensor data
3. **Data Synchronization**: Approaches to synchronize data from multiple sensors
4. **Preprocessing Techniques**: How to prepare sensor data for AI consumption
5. **Humanoid-Specific Processing**: Specialized techniques for humanoid robots

The examples provided show practical implementations of these concepts, including proper handling of different message types, buffering for temporal processing, and humanoid-specific feature extraction. In the next section, we'll examine how AI decisions are converted into robot control commands.