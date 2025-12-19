#!/usr/bin/env python3
# Simple decision-making AI for humanoid robot
# File: simple_decision_ai.py

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState, Imu
from std_msgs.msg import Float64MultiArray
import numpy as np
import math


class SimpleDecisionAI(Node):
    """
    A simple AI that makes decisions based on sensor inputs
    """
    def __init__(self):
        super().__init__('simple_decision_ai')
        
        # Initialize sensor data
        self.imu_data = {
            'roll': 0.0, 'pitch': 0.0, 'yaw': 0.0,
            'linear_acc': [0.0, 0.0, 0.0],
            'angular_vel': [0.0, 0.0, 0.0]
        }
        
        self.joint_positions = []
        self.joint_names = []
        
        # AI state
        self.ai_state = 'idle'  # idle, balancing, walking, etc.
        
        # Subscribers
        self.imu_sub = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10
        )
        
        self.joint_sub = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_callback,
            10
        )
        
        # Publisher for AI decisions
        self.decision_pub = self.create_publisher(
            Float64MultiArray,
            '/ai_decision_output',
            10
        )
        
        # Timer for decision making (10 Hz)
        self.decision_timer = self.create_timer(0.1, self.make_decision)
        
        self.get_logger().info('Simple Decision AI initialized')

    def imu_callback(self, msg):
        """Update IMU data"""
        # Convert quaternion to roll, pitch, yaw
        w, x, y, z = msg.orientation.w, msg.orientation.x, msg.orientation.y, msg.orientation.z
        
        # Roll
        sinr_cosp = 2 * (w * x + y * z)
        cosr_cosp = 1 - 2 * (x * x + y * y)
        roll = np.arctan2(sinr_cosp, cosr_cosp)
        
        # Pitch
        sinp = 2 * (w * y - z * x)
        if abs(sinp) >= 1:
            pitch = np.copysign(np.pi / 2, sinp)
        else:
            pitch = np.arcsin(sinp)
        
        # Yaw
        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        yaw = np.arctan2(siny_cosp, cosy_cosp)
        
        self.imu_data = {
            'roll': roll,
            'pitch': pitch,
            'yaw': yaw,
            'linear_acc': [
                msg.linear_acceleration.x,
                msg.linear_acceleration.y,
                msg.linear_acceleration.z
            ],
            'angular_vel': [
                msg.angular_velocity.x,
                msg.angular_velocity.y,
                msg.angular_velocity.z
            ]
        }

    def joint_callback(self, msg):
        """Update joint data"""
        self.joint_names = msg.name
        self.joint_positions = msg.position

    def make_decision(self):
        """
        Main decision-making function
        """
        # Determine current state based on sensor data
        self.update_ai_state()
        
        # Generate decision based on state
        decision = self.generate_decision()
        
        # Publish decision
        decision_msg = Float64MultiArray()
        decision_msg.data = decision
        self.decision_pub.publish(decision_msg)
        
        self.get_logger().debug(f'AI Decision: State={self.ai_state}, Output length={len(decision)}')

    def update_ai_state(self):
        """
        Update AI state based on sensor data
        """
        # Check balance based on IMU data
        balance_threshold = 0.3  # radians
        
        if abs(self.imu_data['roll']) > balance_threshold or abs(self.imu_data['pitch']) > balance_threshold:
            self.ai_state = 'balancing'
        else:
            # For this simple AI, either walking or standing
            # Determine based on angular velocity
            if abs(self.imu_data['angular_vel'][2]) > 0.2:  # Rotating
                self.ai_state = 'walking'
            elif abs(self.imu_data['angular_vel'][0]) > 0.2 or abs(self.imu_data['angular_vel'][1]) > 0.2:  # Tilting
                self.ai_state = 'balancing'
            else:
                self.ai_state = 'idle'

    def generate_decision(self):
        """
        Generate decision vector based on AI state
        Output format: [linear_vel_x, linear_vel_y, angular_vel_z, joint1_pos, joint2_pos, ...]
        """
        # Start with base command (mostly zeros)
        decision = [0.0, 0.0, 0.0]  # linear_x, linear_y, angular_z
        
        if self.ai_state == 'balancing':
            # Generate commands to restore balance
            roll_corr = -self.imu_data['roll'] * 0.8
            pitch_corr = -self.imu_data['pitch'] * 0.8
            
            # Adjust based on angular velocity for damping
            angular_damp = -self.imu_data['angular_vel'][2] * 0.3
            
            # Velocity commands for small corrective movement
            decision[0] = pitch_corr * 0.1  # Forward/backward to adjust pitch
            decision[2] = roll_corr * 0.5 + angular_damp  # Turn to adjust roll
            
            # Add joint position commands for balance recovery
            joint_decisions = self.calculate_balance_joints(roll_corr, pitch_corr)
            decision.extend(joint_decisions)
            
        elif self.ai_state == 'walking':
            # Continue walking forward with balance adjustments
            decision[0] = 0.1  # Continue forward motion
            
            # Adjust for any tilt
            if abs(self.imu_data['roll']) > 0.1:
                decision[2] = -self.imu_data['roll'] * 2.0  # Counteract roll with turn
            
            # Add walking pattern joint commands
            t = self.get_clock().now().nanoseconds / 1e9  # time in seconds
            joint_decisions = self.calculate_walking_joints(t)
            decision.extend(joint_decisions)
            
        else:  # idle state
            # Stay in position, maintain standing pose
            decision[0] = 0.0  # No forward motion
            decision[2] = -self.imu_data['angular_vel'][2] * 0.5  # Counteract any rotation
            
            # Add standing pose joint commands
            joint_decisions = self.calculate_standing_joints()
            decision.extend(joint_decisions)
        
        return decision

    def calculate_balance_joints(self, roll_corr, pitch_corr):
        """
        Calculate joint positions for balance recovery
        """
        # For this simple AI, return 12 joint positions
        joint_positions = [0.0] * 12
        
        # Adjust hip joints for roll correction
        joint_positions[0] = roll_corr * 0.3  # left_hip
        joint_positions[3] = -roll_corr * 0.3  # right_hip
        
        # Adjust ankle joints for pitch correction
        joint_positions[2] = pitch_corr * 0.2  # left_ankle
        joint_positions[5] = pitch_corr * 0.2  # right_ankle
        
        # Keep arms slightly raised for counterbalance
        joint_positions[6] = roll_corr * 0.1  # left_shoulder
        joint_positions[9] = -roll_corr * 0.1  # right_shoulder
        
        # Keep elbows slightly bent
        joint_positions[7] = -0.5  # left_elbow
        joint_positions[10] = -0.5  # right_elbow
        
        # Apply limits
        for i in range(len(joint_positions)):
            joint_positions[i] = max(-1.57, min(1.57, joint_positions[i]))
        
        return joint_positions

    def calculate_walking_joints(self, time):
        """
        Calculate joint positions for walking pattern
        """
        joint_positions = [0.0] * 12
        
        # Simple walking gait
        left_hip = math.sin(time * 3) * 0.2
        right_hip = math.sin(time * 3 + math.pi) * 0.2
        
        left_knee = math.sin(time * 3 + math.pi/2) * 0.2
        right_knee = math.sin(time * 3 + 3*math.pi/2) * 0.2
        
        # Balance adjustments
        roll_adjust = -self.imu_data['roll'] * 0.3
        pitch_adjust = -self.imu_data['pitch'] * 0.2
        
        joint_positions[0] = left_hip + roll_adjust * 0.2  # left_hip
        joint_positions[1] = left_knee + pitch_adjust * 0.2  # left_knee
        joint_positions[3] = right_hip - roll_adjust * 0.2  # right_hip
        joint_positions[4] = right_knee + pitch_adjust * 0.2  # right_knee
        
        # Arms for balance
        joint_positions[6] = 0.1 - roll_adjust * 0.2  # left_shoulder
        joint_positions[9] = 0.1 + roll_adjust * 0.2  # right_shoulder
        joint_positions[7] = -0.5  # left_elbow
        joint_positions[10] = -0.5  # right_elbow
        
        # Apply limits
        for i in range(len(joint_positions)):
            if i in [7, 10]:  # elbow joints
                joint_positions[i] = max(-2.0, min(0.0, joint_positions[i]))
            else:
                joint_positions[i] = max(-1.57, min(1.57, joint_positions[i]))
        
        return joint_positions

    def calculate_standing_joints(self):
        """
        Calculate joint positions for standing pose
        """
        joint_positions = [0.0] * 12
        
        # Standing pose: legs straight, arms slightly raised
        joint_positions[0] = -self.imu_data['roll'] * 0.3  # left_hip
        joint_positions[3] = self.imu_data['roll'] * 0.3  # right_hip
        joint_positions[2] = -self.imu_data['pitch'] * 0.2  # left_ankle
        joint_positions[5] = -self.imu_data['pitch'] * 0.2  # right_ankle
        
        # Arms for stability
        joint_positions[6] = 0.1  # left_shoulder
        joint_positions[9] = 0.1  # right_shoulder
        joint_positions[7] = -0.5  # left_elbow
        joint_positions[10] = -0.5  # right_elbow
        
        # Apply limits
        for i in range(len(joint_positions)):
            if i in [7, 10]:  # elbow joints
                joint_positions[i] = max(-2.0, min(0.0, joint_positions[i]))
            else:
                joint_positions[i] = max(-1.57, min(1.57, joint_positions[i]))
        
        return joint_positions


def main(args=None):
    rclpy.init(args=args)
    
    ai_node = SimpleDecisionAI()
    
    try:
        rclpy.spin(ai_node)
    except KeyboardInterrupt:
        ai_node.get_logger().info('Shutting down Simple Decision AI')
    finally:
        ai_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()