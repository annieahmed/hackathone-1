---
title: rclpy Fundamentals for Humanoid Control
sidebar_position: 2
---

# rclpy Fundamentals for Humanoid Control

## Learning Objectives

By the end of this section, you will be able to:

- Create ROS 2 nodes using the Python client library (rclpy)
- Implement publishers, subscribers, services, and actions in Python
- Structure Python-based ROS 2 packages for humanoid applications
- Design node interfaces for humanoid-specific functionality

## Introduction to rclpy

`rclpy` is the Python client library for ROS 2, providing Python bindings to the ROS 2 client library (rcl) and the underlying middleware interface. For AI practitioners familiar with Python, rclpy offers a natural way to interface with ROS 2 systems without needing to work with C++.

For humanoid robotics, Python is particularly appealing because:
- Many AI/ML libraries are Python-native (TensorFlow, PyTorch, scikit-learn)
- Rapid prototyping capabilities for behavior algorithms
- Easy integration with perception and planning systems

## Basic Node Structure

Let's start with a more sophisticated humanoid joint controller example that demonstrates advanced rclpy features:

```python
# advanced_joint_controller.py
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64
from builtin_interfaces.msg import Duration
from rclpy.duration import Duration as RclDuration
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
import time
import math


class AdvancedJointController(Node):
    def __init__(self):
        super().__init__('advanced_joint_controller')
        
        # Define joint parameters
        self.joint_name = self.declare_parameter('joint_name', 'left_knee_joint').value
        self.max_velocity = self.declare_parameter('max_velocity', 1.0).value
        self.max_effort = self.declare_parameter('max_effort', 10.0).value
        
        # Create a subscription for joint commands
        self.command_subscription = self.create_subscription(
            Float64,
            f'{self.joint_name}/command',
            self.command_callback,
            10  # QoS history depth
        )
        
        # Create a publisher for joint state feedback
        self.state_publisher = self.create_publisher(
            Float64,
            f'{self.joint_name}/state',
            10  # QoS history depth
        )
        
        # Initialize joint state
        self.current_position = 0.0
        self.target_position = 0.0
        self.current_velocity = 0.0
        
        # Create a timer for control loop
        self.control_period = 0.01  # 10ms
        self.control_timer = self.create_timer(
            self.control_period, 
            self.control_loop
        )
        
        # Log initialization
        self.get_logger().info(
            f'Advanced Joint Controller for {self.joint_name} initialized'
        )
        self.get_logger().info(
            f'Max velocity: {self.max_velocity}, Max effort: {self.max_effort}'
        )

    def command_callback(self, msg):
        """Process joint position commands"""
        self.target_position = msg.data
        self.get_logger().info(
            f'Received command for {self.joint_name}: {self.target_position:.2f}'
        )

    def control_loop(self):
        """Main control loop for the joint controller"""
        # Simple PD controller implementation
        position_error = self.target_position - self.current_position
        
        # Calculate control effort (PD controller)
        kp = 10.0  # Proportional gain
        kd = 1.0   # Derivative gain
        
        control_effort = kp * position_error - kd * self.current_velocity
        
        # Limit control effort
        control_effort = max(min(control_effort, self.max_effort), -self.max_effort)
        
        # Update velocity and position (simplified physics)
        acceleration = control_effort
        self.current_velocity += acceleration * self.control_period
        
        # Limit velocity
        self.current_velocity = max(
            min(self.current_velocity, self.max_velocity), 
            -self.max_velocity
        )
        
        # Update position
        self.current_position += self.current_velocity * self.control_period
        
        # Publish current state
        state_msg = Float64()
        state_msg.data = self.current_position
        self.state_publisher.publish(state_msg)

        # Log if there's a significant change
        if abs(position_error) > 0.01:
            self.get_logger().debug(
                f'Joint {self.joint_name}: pos={self.current_position:.3f}, '
                f'vel={self.current_velocity:.3f}, effort={control_effort:.3f}'
            )


def main(args=None):
    rclpy.init(args=args)
    
    # Create controller with parameters
    controller = AdvancedJointController()
    
    try:
        rclpy.spin(controller)
    except KeyboardInterrupt:
        controller.get_logger().info('Shutting down Advanced Joint Controller')
    finally:
        controller.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## Parameter Management

ROS 2 provides a robust parameter system that allows nodes to be configured at runtime. This is particularly useful for humanoid robots where different joints might have different physical constraints:

```python
# joint_parameters_demo.py
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from std_msgs.msg import Float64


class JointParametersDemo(Node):
    def __init__(self):
        super().__init__('joint_parameters_demo')
        
        # Declare parameters with descriptions and constraints
        self.declare_parameter('joint_limits.position_min', -3.14)
        self.declare_parameter('joint_limits.position_max', 3.14)
        self.declare_parameter('joint_limits.velocity_max', 2.0)
        self.declare_parameter('control.pid.kp', 10.0)
        self.declare_parameter('control.pid.ki', 0.1)
        self.declare_parameter('control.pid.kd', 0.01)
        
        # Create publisher for status
        self.status_publisher = self.create_publisher(
            Float64, 
            'joint_parameters_status', 
            10
        )
        
        # Timer to periodically publish status
        self.timer = self.create_timer(1.0, self.publish_status)
        
        # Callback for parameter changes
        self.add_on_set_parameters_callback(self.parameters_callback)

    def parameters_callback(self, params):
        """Handle parameter changes"""
        successful = True
        reason = ''
        
        for param in params:
            if param.name == 'control.pid.kp' and param.value < 0:
                successful = False
                reason = 'Kp must be positive'
                break
                
        return SetParametersResult(successful=successful, reason=reason)

    def publish_status(self):
        """Publish current parameter values"""
        # Get current parameter values
        pos_min = self.get_parameter('joint_limits.position_min').value
        pos_max = self.get_parameter('joint_limits.position_max').value
        kp = self.get_parameter('control.pid.kp').value
        
        # Publish status (in a real system, this might be a custom message)
        status_msg = Float64()
        status_msg.data = float(kp)  # Just sending Kp as an example
        self.status_publisher.publish(status_msg)
        
        self.get_logger().info(
            f'Params - Pos limits: [{pos_min}, {pos_max}], Kp: {kp}'
        )


def main(args=None):
    rclpy.init(args=args)
    
    node = JointParametersDemo()
    
    # Example of setting parameters programmatically
    node.set_parameters([
        Parameter('control.pid.kp', value=15.0),
        Parameter('joint_limits.velocity_max', value=3.0)
    ])
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## Quality of Service (QoS) Settings

For humanoid robots requiring real-time performance and safety, understanding QoS profiles is crucial:

```python
# qos_demo.py
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64


class QoSDemoNode(Node):
    def __init__(self):
        super().__init__('qos_demo_node')
        
        # Different QoS for different types of data
        # High-reliability for critical control data
        reliable_qos = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST
        )
        
        # Best-effort for sensor streams where some packet loss is acceptable
        best_effort_qos = QoSProfile(
            depth=5,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST
        )
        
        # Create publishers with different QoS requirements
        self.critical_control_pub = self.create_publisher(
            Float64, 'critical_control', reliable_qos
        )
        
        self.sensor_stream_pub = self.create_publisher(
            JointState, 'sensor_stream', best_effort_qos
        )
        
        # Create timer to periodically send data
        self.timer = self.create_timer(0.1, self.timer_callback)

    def timer_callback(self):
        # Publish critical control data (requires reliability)
        control_msg = Float64()
        control_msg.data = 1.0  # Example control value
        self.critical_control_pub.publish(control_msg)
        
        # Publish sensor data (can tolerate some loss)
        sensor_msg = JointState()
        sensor_msg.name = ['joint1', 'joint2']
        sensor_msg.position = [0.5, -0.3]
        self.sensor_stream_pub.publish(sensor_msg)


def main(args=None):
    rclpy.init(args=args)
    
    node = QoSDemoNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## Summary

In this section, we've explored the practical aspects of using rclpy for humanoid robot control. We covered:

1. Creating sophisticated ROS 2 nodes with parameter management
2. Implementing closed-loop control for humanoid joints
3. Using Quality of Service settings for different data types
4. Structuring nodes for maintainability and safety

These concepts form the foundation for building more complex humanoid robot systems in following sections, particularly when we integrate with URDF models and create multi-node systems.