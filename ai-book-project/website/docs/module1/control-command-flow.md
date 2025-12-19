---
title: Control Command Flow from AI to Robot
sidebar_position: 4
---

# Control Command Flow from AI to Robot

## Learning Objectives

By the end of this section, you will be able to:

- Convert AI decisions into appropriate ROS 2 control commands
- Implement safety validation for AI-generated commands
- Design command smoothing and filtering for robot safety
- Handle command failures and implement fallback behaviors
- Apply control command patterns specifically for humanoid robots

## Command Flow Architecture

The flow of control commands from AI algorithms back to the robot typically follows this pattern:

```
AI Algorithm → Command Validation → Command Smoothing → ROS 2 Publishers → Robot Hardware
```

Each stage has specific responsibilities:
- **AI Algorithm**: Generates high-level control decisions
- **Command Validation**: Ensures commands are safe and valid
- **Command Smoothing**: Filters commands to prevent jerky movements  
- **ROS 2 Publishers**: Send commands to robot controllers
- **Robot Hardware**: Executes the physical movements

## Converting AI Decisions to Robot Commands

AI algorithms typically output decisions in abstract forms that need to be translated to specific robot commands. Here's an example implementation:

```python
# ai_command_converter.py
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray
from geometry_msgs.msg import Twist, Pose, Vector3
from sensor_msgs.msg import JointState
from builtin_interfaces.msg import Duration
import numpy as np
import time


class AICommandConverter(Node):
    """
    Converts AI algorithm outputs into ROS 2 control commands
    """
    def __init__(self):
        super().__init__('ai_command_converter')
        
        # Define humanoid joint structure
        self.joint_names = [
            'left_hip_joint', 'left_knee_joint', 'left_ankle_joint',
            'right_hip_joint', 'right_knee_joint', 'right_ankle_joint',
            'left_shoulder_joint', 'left_elbow_joint', 'left_wrist_joint',
            'right_shoulder_joint', 'right_elbow_joint', 'right_wrist_joint'
        ]
        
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
        
        # Current command state
        self.current_joint_targets = [0.0] * len(self.joint_names)
        self.current_velocity_cmd = Twist()
        
        # Subscribers for AI decisions
        self.ai_decision_sub = self.create_subscription(
            Float64MultiArray,
            '/ai_decision_output',
            self.ai_decision_callback,
            10
        )
        
        # Publishers for robot commands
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
        
        # Timer to send commands at appropriate rate
        self.command_timer = self.create_timer(0.02, self.publish_commands)  # 50 Hz
        
        self.get_logger().info('AI Command Converter initialized')

    def ai_decision_callback(self, msg):
        """
        Process AI algorithm output and convert to robot commands
        """
        try:
            # Parse AI output - in this example, we expect:
            # [movement_x, movement_y, rotation, joint_pos_0, joint_pos_1, ...]
            ai_output = np.array(msg.data)
            
            # Extract navigation commands (first 3 elements)
            if len(ai_output) >= 3:
                linear_x = float(ai_output[0])
                linear_y = float(ai_output[1]) if len(ai_output) > 1 else 0.0
                angular_z = float(ai_output[2]) if len(ai_output) > 2 else 0.0
                
                # Create velocity command
                self.current_velocity_cmd.linear.x = self._limit_velocity(linear_x, 'linear')
                self.current_velocity_cmd.linear.y = self._limit_velocity(linear_y, 'linear')
                self.current_velocity_cmd.angular.z = self._limit_velocity(angular_z, 'angular')
            
            # Extract joint commands (remaining elements)
            joint_cmd_start_idx = 3
            if len(ai_output) > joint_cmd_start_idx:
                ai_joint_cmds = ai_output[joint_cmd_start_idx:]
                
                # Update joint targets from AI output
                for i in range(min(len(ai_joint_cmds), len(self.joint_names))):
                    # Apply joint limits
                    joint_name = self.joint_names[i]
                    min_pos, max_pos = self.joint_limits.get(joint_name, (-np.pi, np.pi))
                    
                    target_pos = float(ai_joint_cmds[i])
                    target_pos = max(min_pos, min(max_pos, target_pos))
                    
                    self.current_joint_targets[i] = target_pos
        
        except Exception as e:
            self.get_logger().error(f'Error processing AI decision: {e}')

    def _limit_velocity(self, value, velocity_type):
        """
        Apply safety limits to velocity commands
        """
        if velocity_type == 'linear':
            max_linear_vel = 0.5  # m/s
            return max(-max_linear_vel, min(max_linear_vel, value))
        elif velocity_type == 'angular':
            max_angular_vel = 0.5  # rad/s
            return max(-max_angular_vel, min(max_angular_vel, value))
        else:
            return value

    def publish_commands(self):
        """
        Publish queued commands to robot
        """
        # Publish velocity command
        self.velocity_cmd_pub.publish(self.current_velocity_cmd)
        
        # Publish joint commands
        joint_cmd_msg = JointState()
        joint_cmd_msg.header.stamp = self.get_clock().now().to_msg()
        joint_cmd_msg.header.frame_id = 'command_origin'
        joint_cmd_msg.name = self.joint_names
        joint_cmd_msg.position = self.current_joint_targets
        
        # For position control, velocity and effort are typically set to zero
        # though some controllers may use these fields
        joint_cmd_msg.velocity = [0.0] * len(self.joint_names)
        joint_cmd_msg.effort = [0.0] * len(self.joint_names)
        
        self.joint_cmd_pub.publish(joint_cmd_msg)

    def validate_command(self, command_type, command_value):
        """
        Validate that a command is safe before sending to robot
        """
        if command_type == 'velocity':
            # Check for extreme velocities
            if abs(command_value.linear.x) > 1.0 or abs(command_value.angular.z) > 1.0:
                return False, "Velocity command exceeds safe limits"
            return True, ""
        elif command_type == 'joint':
            # Check each joint command against limits
            for i, (joint_name, target_pos) in enumerate(zip(command_value.name, command_value.position)):
                if joint_name in self.joint_limits:
                    min_pos, max_pos = self.joint_limits[joint_name]
                    if target_pos < min_pos or target_pos > max_pos:
                        return False, f"Joint {joint_name} command {target_pos} outside limits [{min_pos}, {max_pos}]"
            return True, ""
        return True, ""


def main(args=None):
    rclpy.init(args=args)
    
    node = AICommandConverter()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down AI Command Converter')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## Command Validation and Safety Filtering

Safety is paramount when translating AI decisions to robot commands. Here's a more comprehensive safety validation implementation:

```python
# safety_validator.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState, Imu
from geometry_msgs.msg import Twist
from std_msgs.msg import Float64MultiArray
import numpy as np
from collections import deque
import threading


class SafetyValidator(Node):
    """
    Validates AI commands and implements safety filters
    """
    def __init__(self):
        super().__init__('safety_validator')
        
        # Initialize safety state
        self.last_joint_state = None
        self.last_imu_data = None
        self.last_command_time = self.get_clock().now()
        
        # Safety parameters
        self.safety_params = {
            'max_joint_velocity': 2.0,  # rad/s
            'max_joint_acceleration': 5.0,  # rad/s^2
            'max_linear_velocity': 0.5,  # m/s
            'max_angular_velocity': 0.5,  # rad/s
            'max_angular_acceleration': 2.0,  # rad/s^2
            'max_roll_pitch': 0.785,  # 45 degrees in radians
            'max_imu_magnitude': 15.0,  # m/s^2 for total acceleration
        }
        
        # Command buffers for velocity/acceleration calculations
        self.joint_command_buffer = deque(maxlen=5)
        self.velocity_command_buffer = deque(maxlen=5)
        
        # Subscribers for safety monitoring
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
        
        # Subscribers for commands to validate
        self.joint_cmd_sub = self.create_subscription(
            JointState,
            '/joint_commands_unsafe',
            self.joint_command_callback,
            10
        )
        
        self.velocity_cmd_sub = self.create_subscription(
            Twist,
            '/cmd_vel_unsafe',
            self.velocity_command_callback,
            10
        )
        
        # Publishers for validated commands
        self.safe_joint_cmd_pub = self.create_publisher(
            JointState,
            '/joint_commands_safe',
            10
        )
        
        self.safe_velocity_cmd_pub = self.create_publisher(
            Twist,
            '/cmd_vel_safe',
            10
        )
        
        self.get_logger().info('Safety Validator initialized')

    def joint_state_callback(self, msg):
        """Update current robot state for safety monitoring"""
        self.last_joint_state = {
            'name': msg.name,
            'position': np.array(msg.position),
            'velocity': np.array(msg.velocity),
            'timestamp': msg.header.stamp.sec + msg.header.stamp.nanosec / 1e9
        }

    def imu_callback(self, msg):
        """Update IMU data for safety monitoring"""
        # Convert quaternion to roll/pitch (simplified)
        w, x, y, z = msg.orientation.w, msg.orientation.x, msg.orientation.y, msg.orientation.z
        sinr_cosp = 2 * (w * x + y * z)
        cosr_cosp = 1 - 2 * (x * x + y * y)
        roll = np.arctan2(sinr_cosp, cosr_cosp)
        
        sinp = 2 * (w * y - z * x)
        pitch = np.arcsin(sinp)
        
        # Calculate total acceleration magnitude
        acc_magnitude = np.linalg.norm([
            msg.linear_acceleration.x,
            msg.linear_acceleration.y,
            msg.linear_acceleration.z
        ])
        
        self.last_imu_data = {
            'roll': abs(roll),
            'pitch': abs(pitch),
            'acceleration_magnitude': acc_magnitude,
            'angular_velocity': np.array([
                msg.angular_velocity.x,
                msg.angular_velocity.y,
                msg.angular_velocity.z
            ])
        }

    def joint_command_callback(self, msg):
        """Validate and publish safe joint commands"""
        if self.validate_joint_command(msg):
            # Add to buffer for velocity/acceleration calculations
            self.joint_command_buffer.append({
                'positions': np.array(msg.position),
                'timestamp': self.get_clock().now().nanoseconds / 1e9
            })
            
            # Apply smoothing filter if needed
            smoothed_cmd = self.apply_joint_smoothing(msg)
            self.safe_joint_cmd_pub.publish(smoothed_cmd)
        else:
            # Command was unsafe, publish default safe command
            self.publish_safe_joint_fallback()

    def velocity_command_callback(self, msg):
        """Validate and publish safe velocity commands"""
        if self.validate_velocity_command(msg):
            # Add to buffer for acceleration calculations
            self.velocity_command_buffer.append({
                'linear': np.array([msg.linear.x, msg.linear.y, msg.linear.z]),
                'angular': np.array([msg.angular.x, msg.angular.y, msg.angular.z]),
                'timestamp': self.get_clock().now().nanoseconds / 1e9
            })
            
            # Apply smoothing filter if needed
            smoothed_cmd = self.apply_twist_smoothing(msg)
            self.safe_velocity_cmd_pub.publish(smoothed_cmd)
        else:
            # Command was unsafe, publish stop command
            self.publish_safe_velocity_fallback()

    def validate_joint_command(self, cmd_msg):
        """Validate joint command for safety"""
        # Check for current state availability
        if self.last_joint_state is None or self.last_imu_data is None:
            return True  # Can't validate without state data, allow through
        
        # Check if robot is in unsafe orientation
        if (self.last_imu_data['roll'] > self.safety_params['max_roll_pitch'] or 
            self.last_imu_data['pitch'] > self.safety_params['max_roll_pitch']):
            self.get_logger().warn('Robot in unstable orientation, rejecting joint commands')
            return False
        
        # Check joint velocity limits
        if len(self.joint_command_buffer) >= 2:
            prev_cmd = self.joint_command_buffer[-2]
            curr_cmd = self.joint_command_buffer[-1]  # Current command just added
            
            # Calculate time delta
            dt = curr_cmd['timestamp'] - prev_cmd['timestamp']
            if dt > 0:
                # Calculate velocity for each joint
                velocities = (curr_cmd['positions'] - prev_cmd['positions']) / dt
                
                # Check velocity limits
                if np.any(np.abs(velocities) > self.safety_params['max_joint_velocity']):
                    self.get_logger().warn('Joint velocity limit exceeded')
                    return False
        
        # Check joint limits
        for i, joint_name in enumerate(cmd_msg.name):
            if i < len(cmd_msg.position):
                pos = cmd_msg.position[i]
                if joint_name in self.joint_limits:
                    min_pos, max_pos = self.joint_limits[joint_name]
                    if pos < min_pos or pos > max_pos:
                        self.get_logger().warn(f'Joint {joint_name} position limit exceeded')
                        return False
        
        # If all checks pass, command is safe
        return True

    def validate_velocity_command(self, cmd_msg):
        """Validate velocity command for safety"""
        # Check if robot is in unsafe orientation
        if (self.last_imu_data and 
            (self.last_imu_data['roll'] > self.safety_params['max_roll_pitch'] or 
             self.last_imu_data['pitch'] > self.safety_params['max_roll_pitch'])):
            self.get_logger().warn('Robot in unstable orientation, rejecting velocity commands')
            return False
        
        # Check velocity limits
        if (abs(cmd_msg.linear.x) > self.safety_params['max_linear_velocity'] or
            abs(cmd_msg.angular.z) > self.safety_params['max_angular_velocity']):
            self.get_logger().warn('Velocity command exceeds limits')
            return False
        
        # Check angular acceleration limits
        if len(self.velocity_command_buffer) >= 2:
            prev_cmd = self.velocity_command_buffer[-2]
            curr_cmd = self.velocity_command_buffer[-1]  # Current command just added
            
            dt = curr_cmd['timestamp'] - prev_cmd['timestamp']
            if dt > 0:
                # Calculate angular acceleration
                prev_ang = prev_cmd['angular']
                curr_ang = curr_cmd['angular']
                ang_accel = np.linalg.norm((curr_ang - prev_ang)) / dt
                
                if ang_accel > self.safety_params['max_angular_acceleration']:
                    self.get_logger().warn('Angular acceleration limit exceeded')
                    return False
        
        return True

    def apply_joint_smoothing(self, cmd_msg):
        """Apply smoothing to joint commands"""
        # This is a simple example - in practice, you might use more sophisticated filtering
        smoothed = JointState()
        smoothed.header = cmd_msg.header
        smoothed.name = cmd_msg.name
        
        if self.joint_command_buffer and len(self.joint_command_buffer) > 1:
            # Apply simple moving average with previous command
            prev_positions = self.joint_command_buffer[-2]['positions']
            curr_positions = np.array(cmd_msg.position)
            
            # Weighted average (70% current, 30% previous)
            smoothed_positions = 0.7 * curr_positions + 0.3 * prev_positions
            smoothed.position = smoothed_positions.tolist()
        else:
            smoothed.position = cmd_msg.position
        
        smoothed.velocity = [0.0] * len(smoothed.position)
        smoothed.effort = [0.0] * len(smoothed.position)
        
        return smoothed

    def apply_twist_smoothing(self, cmd_msg):
        """Apply smoothing to velocity commands"""
        # This is a simple example - in practice, you might use more sophisticated filtering
        smoothed = Twist()
        
        if self.velocity_command_buffer and len(self.velocity_command_buffer) > 1:
            # Apply simple moving average with previous command
            prev_linear = self.velocity_command_buffer[-2]['linear']
            prev_angular = self.velocity_command_buffer[-2]['angular']
            curr_linear = np.array([cmd_msg.linear.x, cmd_msg.linear.y, cmd_msg.linear.z])
            curr_angular = np.array([cmd_msg.angular.x, cmd_msg.angular.y, cmd_msg.angular.z])
            
            # Weighted average (80% current, 20% previous)
            smoothed.linear.x = float(0.8 * curr_linear[0] + 0.2 * prev_linear[0])
            smoothed.linear.y = float(0.8 * curr_linear[1] + 0.2 * prev_linear[1])
            smoothed.linear.z = float(0.8 * curr_linear[2] + 0.2 * prev_linear[2])
            smoothed.angular.x = float(0.8 * curr_angular[0] + 0.2 * prev_angular[0])
            smoothed.angular.y = float(0.8 * curr_angular[1] + 0.2 * prev_angular[1])
            smoothed.angular.z = float(0.8 * curr_angular[2] + 0.2 * prev_angular[2])
        else:
            smoothed = cmd_msg
        
        return smoothed

    def publish_safe_joint_fallback(self):
        """Publish safe fallback joint commands (typically hold current position)"""
        if self.last_joint_state:
            fallback = JointState()
            fallback.header.stamp = self.get_clock().now().to_msg()
            fallback.header.frame_id = 'safety_fallback'
            fallback.name = self.last_joint_state['name']
            fallback.position = self.last_joint_state['position'].tolist()
            fallback.velocity = [0.0] * len(fallback.position)
            fallback.effort = [0.0] * len(fallback.position)
            self.safe_joint_cmd_pub.publish(fallback)

    def publish_safe_velocity_fallback(self):
        """Publish safe fallback velocity commands (stop)"""
        stop_cmd = Twist()
        # Set all velocities to zero
        stop_cmd.linear.x = 0.0
        stop_cmd.linear.y = 0.0
        stop_cmd.linear.z = 0.0
        stop_cmd.angular.x = 0.0
        stop_cmd.angular.y = 0.0
        stop_cmd.angular.z = 0.0
        self.safe_velocity_cmd_pub.publish(stop_cmd)
        
        self.get_logger().warn('Safety fallback: Stopping robot motion')


def main(args=None):
    rclpy.init(args=args)
    
    node = SafetyValidator()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down Safety Validator')
    finally:
        node.destroy_node()
        rclpy.shutdown()
```

## Humanoid-Specific Command Patterns

Humanoid robots require special considerations for command generation:

```python
# humanoid_command_patterns.py
import numpy as np


class HumanoidCommandGenerator:
    """
    Generates appropriate commands for humanoid robots
    """
    
    def __init__(self):
        # Define common humanoid behaviors
        self.behaviors = {
            'balance_stand': self.balance_stand,
            'step_forward': self.step_forward,
            'step_backward': self.step_backward,
            'turn_left': self.turn_left,
            'turn_right': self.turn_right
        }
        
        # Default joint positions for standing
        self.standing_pose = {
            'left_hip_joint': 0.0,
            'left_knee_joint': 0.0,
            'left_ankle_joint': 0.0,
            'right_hip_joint': 0.0,
            'right_knee_joint': 0.0,
            'right_ankle_joint': 0.0,
            'left_shoulder_joint': 0.2,
            'left_elbow_joint': -0.5,
            'left_wrist_joint': 0.0,
            'right_shoulder_joint': 0.2,
            'right_elbow_joint': -0.5,
            'right_wrist_joint': 0.0
        }
    
    def generate_behavior_command(self, behavior_name, params=None):
        """
        Generate joint positions for specific humanoid behaviors
        """
        if behavior_name in self.behaviors:
            return self.behaviors[behavior_name](params or {})
        else:
            # Default to standing position
            return self.balance_stand({})
    
    def balance_stand(self, params):
        """
        Generate standing pose with balance adjustments
        """
        # Start with base standing pose
        joint_positions = self.standing_pose.copy()
        
        # Apply balance adjustments based on parameters
        if 'roll_correction' in params:
            # Adjust hip joints to counter roll
            roll_corr = params['roll_correction']
            joint_positions['left_hip_joint'] -= roll_corr * 0.3
            joint_positions['right_hip_joint'] += roll_corr * 0.3
            
        if 'pitch_correction' in params:
            # Adjust ankle joints to counter pitch
            pitch_corr = params['pitch_correction']
            joint_positions['left_ankle_joint'] -= pitch_corr * 0.5
            joint_positions['right_ankle_joint'] -= pitch_corr * 0.5
        
        return list(joint_positions.values())
    
    def step_forward(self, params):
        """
        Generate commands for stepping forward motion
        """
        # This is a simplified example - real implementation would be more complex
        step_size = params.get('step_size', 0.1)  # meters
        step_height = params.get('step_height', 0.05)  # meters
        
        # Calculate joint angles for stepping motion
        # This would involve inverse kinematics in a real implementation
        joint_positions = self.standing_pose.copy()
        
        # Simplified forward step motion
        joint_positions['right_hip_joint'] = 0.1 * step_size
        joint_positions['right_knee_joint'] = -0.2 * step_size
        joint_positions['right_ankle_joint'] = 0.1 * step_size
        
        # Adjust other joints for balance
        joint_positions['left_hip_joint'] = -0.05 * step_size  # Shift weight
        joint_positions['left_ankle_joint'] = -0.05 * step_size
        
        return list(joint_positions.values())
    
    def step_backward(self, params):
        """
        Generate commands for stepping backward motion
        """
        # Similar to forward step but in reverse
        step_size = params.get('step_size', 0.1)
        
        joint_positions = self.standing_pose.copy()
        
        # Simplified backward step motion
        joint_positions['right_hip_joint'] = -0.1 * step_size
        joint_positions['right_knee_joint'] = 0.1 * step_size
        joint_positions['right_ankle_joint'] = -0.1 * step_size
        
        # Adjust other joints for balance
        joint_positions['left_hip_joint'] = 0.05 * step_size  # Shift weight
        joint_positions['left_ankle_joint'] = 0.05 * step_size
        
        return list(joint_positions.values())
    
    def turn_left(self, params):
        """
        Generate commands for turning left
        """
        turn_amount = params.get('turn_amount', 0.3)  # radians
        
        joint_positions = self.standing_pose.copy()
        
        # Shift weight and rotate hips
        joint_positions['right_hip_joint'] = -turn_amount * 0.3
        joint_positions['right_ankle_joint'] = -turn_amount * 0.2
        joint_positions['right_shoulder_joint'] = turn_amount * 0.1  # Counterbalance
        
        return list(joint_positions.values())
    
    def turn_right(self, params):
        """
        Generate commands for turning right
        """
        turn_amount = params.get('turn_amount', 0.3)  # radians
        
        joint_positions = self.standing_pose.copy()
        
        # Shift weight and rotate hips
        joint_positions['left_hip_joint'] = -turn_amount * 0.3
        joint_positions['left_ankle_joint'] = -turn_amount * 0.2
        joint_positions['left_shoulder_joint'] = turn_amount * 0.1  # Counterbalance
        
        return list(joint_positions.values())


def main():
    # Example usage
    generator = HumanoidCommandGenerator()
    
    # Generate different behaviors
    standing_cmd = generator.generate_behavior_command('balance_stand', {
        'roll_correction': 0.05,
        'pitch_correction': -0.02
    })
    
    forward_cmd = generator.generate_behavior_command('step_forward', {
        'step_size': 0.15,
        'step_height': 0.05
    })
    
    print("Standing command:", standing_cmd)
    print("Forward step command:", forward_cmd)


if __name__ == '__main__':
    main()
```

## Summary

In this section, we explored how AI algorithm decisions are converted into robot control commands, with particular attention to safety and humanoid-specific requirements. We covered:

1. **Command Flow Architecture**: The systematic flow from AI algorithms to robot hardware
2. **Translation Techniques**: How to convert abstract AI decisions to specific robot commands
3. **Safety Validation**: Critical safety checks before executing commands
4. **Command Smoothing**: Filtering techniques to ensure smooth, safe motion
5. **Humanoid-Specific Patterns**: Special techniques for humanoid robot control

The examples demonstrate practical implementations of these concepts, including proper safety validation, command filtering, and humanoid-specific movement patterns. In the next section, we'll build a complete AI-ROS integration example that combines everything we've learned.