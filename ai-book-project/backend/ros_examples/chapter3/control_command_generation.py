#!/usr/bin/env python3
# Control command generation for AI integration
# File: control_command_generation.py

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState, Imu
from geometry_msgs.msg import Twist
from std_msgs.msg import Float64MultiArray
import numpy as np
import math
from collections import deque


class ControlCommandGenerator(Node):
    """
    Generates control commands from AI decisions with safety validation
    """
    def __init__(self):
        super().__init__('control_command_generator')
        
        # Define humanoid joints
        self.joint_names = [
            'left_hip_joint', 'left_knee_joint', 'left_ankle_joint',
            'right_hip_joint', 'right_knee_joint', 'right_ankle_joint',
            'left_shoulder_joint', 'left_elbow_joint', 'left_wrist_joint',
            'right_shoulder_joint', 'right_elbow_joint', 'right_wrist_joint'
        ]
        
        # Initialize robot state
        self.current_joint_positions = [0.0] * len(self.joint_names)
        self.current_joint_velocities = [0.0] * len(self.joint_names)
        self.current_imu_orientation = [0.0, 0.0, 0.0, 1.0]  # x, y, z, w
        
        # Safety parameters
        self.safety_limits = {
            'max_joint_velocity': 2.0,     # rad/s
            'max_joint_acceleration': 5.0, # rad/s^2
            'max_linear_velocity': 0.5,    # m/s
            'max_angular_velocity': 0.5,   # rad/s
            'max_roll_pitch': 0.5,         # rad
            'max_effort': 50.0            # N*m for joints
        }
        
        # Command buffers for smoothing and velocity calculation
        self.joint_command_buffer = deque(maxlen=5)
        self.velocity_command_buffer = deque(maxlen=3)
        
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
        
        # Subscribe to AI decisions
        self.ai_decision_sub = self.create_subscription(
            Float64MultiArray,
            '/ai_decision_output',
            self.ai_decision_callback,
            10
        )
        
        # Publishers
        self.joint_cmd_pub = self.create_publisher(
            JointState,
            '/joint_commands',
            10
        )
        
        self.velocity_cmd_pub = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )
        
        # Timer for command smoothing and safety checks (100 Hz)
        self.command_timer = self.create_timer(0.01, self.process_and_publish_commands)
        
        # Store the latest AI decisions
        self.latest_ai_decision = np.zeros(20)  # Adjust size based on AI output
        
        self.get_logger().info('Control Command Generator initialized')

    def joint_state_callback(self, msg):
        """Update current joint state for safety monitoring"""
        for i, name in enumerate(msg.name):
            if name in self.joint_names:
                idx = self.joint_names.index(name)
                if i < len(msg.position):
                    self.current_joint_positions[idx] = msg.position[i]
                if i < len(msg.velocity):
                    self.current_joint_velocities[idx] = msg.velocity[i]

    def imu_callback(self, msg):
        """Update IMU data for safety monitoring"""
        self.current_imu_orientation = [
            msg.orientation.x,
            msg.orientation.y,
            msg.orientation.z,
            msg.orientation.w
        ]

    def ai_decision_callback(self, msg):
        """Receive AI algorithm output and store for processing"""
        try:
            # Store the decision vector from AI
            self.latest_ai_decision = np.array(msg.data)
            self.get_logger().debug(f'Received AI decision with {len(msg.data)} elements')
        except Exception as e:
            self.get_logger().error(f'Error processing AI decision: {e}')

    def process_and_publish_commands(self):
        """
        Process AI decisions and generate safe robot commands
        """
        try:
            # Generate commands from AI decisions
            velocity_cmd, joint_cmd = self.generate_commands_from_ai()
            
            # Validate commands for safety
            if self.validate_commands(velocity_cmd, joint_cmd):
                # Apply smoothing to commands
                smoothed_velocity = self.smooth_velocity_command(velocity_cmd)
                smoothed_joints = self.smooth_joint_command(joint_cmd)
                
                # Publish safe, smoothed commands
                self.publish_commands(smoothed_velocity, smoothed_joints)
            else:
                # Publish safe fallback commands if validation fails
                self.publish_safe_fallback()
                
        except Exception as e:
            self.get_logger().error(f'Error in command processing: {e}')
            self.publish_safe_fallback()

    def generate_commands_from_ai(self):
        """
        Generate velocity and joint commands from AI decisions
        """
        # Parse AI output (example format: [vel_x, vel_y, vel_theta, joint0, joint1, ...])
        ai_output = self.latest_ai_decision
        
        # Create velocity command
        velocity_cmd = Twist()
        
        if len(ai_output) >= 3:
            velocity_cmd.linear.x = float(ai_output[0])
            velocity_cmd.linear.y = float(ai_output[1]) if len(ai_output) > 1 else 0.0
            velocity_cmd.angular.z = float(ai_output[2]) if len(ai_output) > 2 else 0.0
        else:
            # Default to stop if insufficient data
            velocity_cmd.linear.x = 0.0
            velocity_cmd.angular.z = 0.0
        
        # Create joint command
        joint_cmd = JointState()
        joint_cmd.name = self.joint_names
        
        joint_cmd.position = []
        joint_cmd.velocity = [0.0] * len(self.joint_names)  # Default to zero velocities
        joint_cmd.effort = [0.0] * len(self.joint_names)    # Default to zero efforts
        
        # Extract joint commands from AI output (starting after the first 3 elements)
        start_idx = 3
        for i in range(len(self.joint_names)):
            if start_idx + i < len(ai_output):
                # Apply general joint limits
                cmd = float(ai_output[start_idx + i])
                # Clamp to reasonable joint limits
                cmd = max(-2.0, min(2.0, cmd))  # General joint limit
                joint_cmd.position.append(cmd)
            else:
                # If AI didn't provide enough commands, maintain current position
                joint_cmd.position.append(self.current_joint_positions[i])
        
        return velocity_cmd, joint_cmd

    def validate_commands(self, velocity_cmd, joint_cmd):
        """
        Validate commands for safety before execution
        """
        # Check if robot is in a stable orientation
        roll, pitch = self.get_orientation_angles()
        if abs(roll) > self.safety_limits['max_roll_pitch'] or abs(pitch) > self.safety_limits['max_roll_pitch']:
            self.get_logger().warn(f'Robot unstable: roll={roll:.3f}, pitch={pitch:.3f}')
            return False
        
        # Check velocity limits
        if (abs(velocity_cmd.linear.x) > self.safety_limits['max_linear_velocity'] or
            abs(velocity_cmd.angular.z) > self.safety_limits['max_angular_velocity']):
            self.get_logger().warn('Velocity limits exceeded')
            return False
        
        # Check joint limits and velocities
        for i, target_pos in enumerate(joint_cmd.position):
            # Check position limits (use reasonable defaults)
            if abs(target_pos) > 2.0:  # General limit for humanoid joints
                self.get_logger().warn(f'Joint {i} position limit exceeded: {target_pos}')
                return False
        
        return True

    def get_orientation_angles(self):
        """
        Extract roll and pitch from current IMU orientation
        """
        q = self.current_imu_orientation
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
        
        return roll, pitch

    def smooth_velocity_command(self, velocity_cmd):
        """
        Apply smoothing to velocity commands
        """
        # Add to buffer
        self.velocity_command_buffer.append({
            'linear_x': velocity_cmd.linear.x,
            'angular_z': velocity_cmd.angular.z
        })
        
        if len(self.velocity_command_buffer) < 2:
            return velocity_cmd
        
        # Apply simple smoothing (weighted average)
        latest = self.velocity_command_buffer[-1]
        prev = self.velocity_command_buffer[-2]
        
        smoothed_cmd = Twist()
        # Weighted average: 80% current, 20% previous
        smoothed_cmd.linear.x = 0.8 * latest['linear_x'] + 0.2 * prev['linear_x']
        smoothed_cmd.angular.z = 0.8 * latest['angular_z'] + 0.2 * prev['angular_z']
        
        # Apply limits again after smoothing
        smoothed_cmd.linear.x = max(-self.safety_limits['max_linear_velocity'], 
                                   min(self.safety_limits['max_linear_velocity'], 
                                       smoothed_cmd.linear.x))
        smoothed_cmd.angular.z = max(-self.safety_limits['max_angular_velocity'], 
                                    min(self.safety_limits['max_angular_velocity'], 
                                        smoothed_cmd.angular.z))
        
        return smoothed_cmd

    def smooth_joint_command(self, joint_cmd):
        """
        Apply smoothing to joint commands
        """
        # Add to buffer
        self.joint_command_buffer.append({
            'positions': np.array(joint_cmd.position),
            'timestamp': self.get_clock().now().nanoseconds / 1e9
        })
        
        if len(self.joint_command_buffer) < 2:
            return joint_cmd
        
        # Apply smoothing based on velocity limits
        latest = self.joint_command_buffer[-1]
        prev = self.joint_command_buffer[-2]
        
        # Calculate time delta
        dt = latest['timestamp'] - prev['timestamp']
        if dt <= 0:
            return joint_cmd
        
        # Calculate desired velocities
        desired_velocities = (latest['positions'] - prev['positions']) / dt
        
        # Limit velocities
        limited_velocities = np.clip(
            desired_velocities, 
            -self.safety_limits['max_joint_velocity'], 
            self.safety_limits['max_joint_velocity']
        )
        
        # Calculate new positions based on limited velocities
        new_positions = prev['positions'] + limited_velocities * dt
        
        # Create new joint command with smoothed positions
        smoothed_cmd = JointState()
        smoothed_cmd.header.stamp = self.get_clock().now().to_msg()
        smoothed_cmd.header.frame_id = 'smoothed_command'
        smoothed_cmd.name = joint_cmd.name
        smoothed_cmd.position = new_positions.tolist()
        smoothed_cmd.velocity = [0.0] * len(new_positions)
        smoothed_cmd.effort = [0.0] * len(new_positions)
        
        return smoothed_cmd

    def publish_commands(self, velocity_cmd, joint_cmd):
        """
        Publish validated and smoothed commands
        """
        # Publish velocity command
        self.velocity_cmd_pub.publish(velocity_cmd)
        
        # Update header of joint command
        joint_cmd.header.stamp = self.get_clock().now().to_msg()
        joint_cmd.header.frame_id = 'ai_command'
        
        # Publish joint command
        self.joint_cmd_pub.publish(joint_cmd)

    def publish_safe_fallback(self):
        """
        Publish safe fallback commands (stop motion)
        """
        # Stop all motion
        stop_velocity = Twist()
        self.velocity_cmd_pub.publish(stop_velocity)
        
        # Hold current positions
        hold_joints = JointState()
        hold_joints.header.stamp = self.get_clock().now().to_msg()
        hold_joints.header.frame_id = 'safety_fallback'
        hold_joints.name = self.joint_names
        hold_joints.position = self.current_joint_positions[:]
        hold_joints.velocity = [0.0] * len(self.current_joint_positions)
        hold_joints.effort = [0.0] * len(self.current_joint_positions)
        
        self.joint_cmd_pub.publish(hold_joints)
        
        self.get_logger().warn('Published safe fallback commands')


def main(args=None):
    rclpy.init(args=args)
    
    node = ControlCommandGenerator()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down Control Command Generator')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()