---
title: Creating and Using Custom Messages for Humanoid Robots
sidebar_position: 3
---

# Creating and Using Custom Messages for Humanoid Robots

## Learning Objectives

By the end of this section, you will be able to:

- Create custom message definitions for humanoid-specific data
- Generate Python code from custom message definitions
- Use custom messages in ROS 2 publishers and subscribers
- Design message structures appropriate for humanoid robots
- Implement complex data structures for humanoid state and control

## Introduction to Custom Messages

While ROS 2 provides many standard message types in packages like `std_msgs`, `sensor_msgs`, and `geometry_msgs`, humanoid robots often require custom message types to represent their specific data. These might include:

- Complex humanoid joint states with additional metadata
- Humanoid-specific sensor data (e.g., full body pose)
- Complex control commands (e.g., whole body motion plans)
- Interaction-specific messages (e.g., gesture commands)

## Creating Custom Message Definitions

Custom messages are defined using the `.msg` file format. Let's create some message definitions for humanoid robots:

### HumanoidJointState.msg
```
# Humanoid specific joint state message
std_msgs/Header header
string[] name
float64[] position
float64[] velocity
float64[] effort
# Additional humanoid-specific fields
float64[] temperature          # Joint temperature
bool[] limits_active          # Whether position limits are active
bool[] safety_fault           # Safety fault status for each joint
```

### HumanoidCommand.msg
```
# Full body humanoid command message
std_msgs/Header header
# Joint position targets
string[] joint_names
float64[] positions
float64[] velocities
float64[] accelerations
# Additional control parameters
float64 stiffness
float64 damping
```

## Python Implementation of Custom Messages

Since we're working with Python and standard ROS 2 messages (to avoid needing to build custom message packages), we'll demonstrate how to structure complex data using existing message types and Python classes. Here's how to simulate custom message functionality:

```python
# humanoid_messages.py
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray, String, Bool
from sensor_msgs.msg import JointState
from geometry_msgs.msg import Pose
from builtin_interfaces.msg import Time
from collections import namedtuple


# Using Python data structures to represent humanoid-specific data
HumanoidJointData = namedtuple('HumanoidJointData', [
    'name',           # Joint name
    'position',       # Joint position
    'velocity',       # Joint velocity
    'effort',         # Joint effort/torque
    'temperature',    # Joint temperature
    'limit_status',   # Whether joint is at limits
    'fault_status'    # Safety fault status
])


class HumanoidMessageDemo(Node):
    def __init__(self):
        super().__init__('humanoid_message_demo')
        
        # Publisher for humanoid joint states
        self.joint_state_pub = self.create_publisher(
            JointState, 
            'humanoid_joint_states', 
            10
        )
        
        # Publisher for humanoid-specific extended data
        self.extended_data_pub = self.create_publisher(
            Float64MultiArray,  # Using standard message as container
            'humanoid_extended_data',
            10
        )
        
        # Timer to periodically publish data
        self.timer = self.create_timer(0.1, self.publish_data)
        
        # Initialize humanoid joint data
        self.humanoid_joints = [
            HumanoidJointData(
                name='left_hip_joint',
                position=0.0,
                velocity=0.0,
                effort=0.0,
                temperature=25.0,
                limit_status=False,
                fault_status=False
            ),
            HumanoidJointData(
                name='left_knee_joint',
                position=0.0,
                velocity=0.0,
                effort=0.0,
                temperature=25.0,
                limit_status=False,
                fault_status=False
            ),
            HumanoidJointData(
                name='right_hip_joint',
                position=0.0,
                velocity=0.0,
                effort=0.0,
                temperature=25.0,
                limit_status=False,
                fault_status=False
            )
        ]

    def publish_data(self):
        # Publish standard JointState message
        joint_state_msg = JointState()
        joint_state_msg.header.stamp = self.get_clock().now().to_msg()
        joint_state_msg.header.frame_id = 'humanoid_root'
        
        # Extract standard fields from our humanoid joint data
        joint_state_msg.name = [joint.name for joint in self.humanoid_joints]
        joint_state_msg.position = [joint.position for joint in self.humanoid_joints]
        joint_state_msg.velocity = [joint.velocity for joint in self.humanoid_joints]
        joint_state_msg.effort = [joint.effort for joint in self.humanoid_joints]
        
        self.joint_state_pub.publish(joint_state_msg)
        
        # Publish extended data using Float64MultiArray as container
        # Format: [temperature_data..., limit_status_encoded..., fault_status_encoded...]
        extended_msg = Float64MultiArray()
        
        # Temperature values
        temperatures = [joint.temperature for joint in self.humanoid_joints]
        # Encode boolean values as floats (0.0 or 1.0)
        limits = [1.0 if joint.limit_status else 0.0 for joint in self.humanoid_joints]
        faults = [1.0 if joint.fault_status else 0.0 for joint in self.humanoid_joints]
        
        # Concatenate all data
        extended_msg.data = temperatures + limits + faults
        self.extended_data_pub.publish(extended_msg)
        
        self.get_logger().debug(f'Published joint states and extended data')


def main(args=None):
    rclpy.init(args=args)
    
    node = HumanoidMessageDemo()
    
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

## Custom Message Publisher/Subscriber Example

Here's a complete example showing how to implement publisher and subscriber for complex humanoid data:

```python
# humanoid_command_publisher.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Header, Float64MultiArray
import time


class HumanoidCommandPublisher(Node):
    def __init__(self):
        super().__init__('humanoid_command_publisher')
        
        # Publisher for commanding joint positions
        self.command_pub = self.create_publisher(
            JointState, 
            'humanoid_command', 
            10
        )
        
        # Timer to periodically send commands
        self.timer = self.create_timer(0.5, self.send_command)

    def send_command(self):
        # Create a joint command message
        cmd_msg = JointState()
        cmd_msg.header.stamp = self.get_clock().now().to_msg()
        cmd_msg.header.frame_id = 'humanoid_command'
        
        # Define joint names for a humanoid
        cmd_msg.name = [
            'left_hip_joint', 'left_knee_joint', 'left_ankle_joint',
            'right_hip_joint', 'right_knee_joint', 'right_ankle_joint',
            'left_shoulder_joint', 'left_elbow_joint', 'left_wrist_joint',
            'right_shoulder_joint', 'right_elbow_joint', 'right_wrist_joint'
        ]
        
        # Define target positions for a simple pose
        cmd_msg.position = [
            0.1, -0.2, 0.1,   # Left leg
            0.1, -0.2, 0.1,   # Right leg
            0.2, -0.5, 0.0,   # Left arm
            0.2, -0.5, 0.0    # Right arm
        ]
        
        # Zero velocities and efforts
        cmd_msg.velocity = [0.0] * len(cmd_msg.position)
        cmd_msg.effort = [0.0] * len(cmd_msg.position)
        
        self.command_pub.publish(cmd_msg)
        self.get_logger().info(f'Sent command for {len(cmd_msg.position)} joints')


# humanoid_state_subscriber.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray
import numpy as np


class HumanoidStateSubscriber(Node):
    def __init__(self):
        super().__init__('humanoid_state_subscriber')
        
        # Subscriber for joint states
        self.state_sub = self.create_subscription(
            JointState,
            'humanoid_joint_states',  # This would come from the robot's state publisher
            self.state_callback,
            10
        )
        
        # Subscriber for extended data
        self.extended_sub = self.create_subscription(
            Float64MultiArray,
            'humanoid_extended_data',
            self.extended_callback,
            10
        )
        
        self.joint_names = None
        self.received_state = False

    def state_callback(self, msg):
        if not self.joint_names:
            self.joint_names = msg.name
        
        # Process the joint state data
        position_dict = dict(zip(msg.name, msg.position))
        
        # Example: Check if left knee is at an unusual position
        if 'left_knee_joint' in position_dict:
            left_knee_pos = position_dict['left_knee_joint']
            if abs(left_knee_pos) > 2.0:
                self.get_logger().warn(f'Left knee at unusual position: {left_knee_pos}')
        
        self.get_logger().debug(f'Received state for {len(msg.name)} joints')
        self.received_state = True

    def extended_callback(self, msg):
        if not self.joint_names:
            self.get_logger().warn('Joint names not received yet')
            return
            
        n_joints = len(self.joint_names)
        
        if len(msg.data) != 3 * n_joints:  # temperatures + limits + faults
            self.get_logger().error(f'Unexpected extended data length: {len(msg.data)}')
            return
        
        # Extract the three components
        temperatures = msg.data[:n_joints]
        limits = msg.data[n_joints:2*n_joints]
        faults = msg.data[2*n_joints:3*n_joints]
        
        # Convert limits and faults back to booleans
        limit_status = [temp > 0.5 for temp in limits]
        fault_status = [temp > 0.5 for temp in faults]
        
        # Check for issues
        for i, name in enumerate(self.joint_names):
            if fault_status[i]:
                self.get_logger().error(f'Joint {name} has a safety fault!')
            elif temperatures[i] > 70.0:  # High temperature threshold
                self.get_logger().warn(f'Joint {name} temperature high: {temperatures[i]}°C')


def main(args=None):
    rclpy.init(args=args)
    
    # In a real application, publisher and subscriber would run in separate nodes
    pub_node = HumanoidCommandPublisher()
    sub_node = HumanoidStateSubscriber()
    
    # Use MultiThreadedExecutor to run both nodes
    executor = rclpy.executors.MultiThreadedExecutor()
    executor.add_node(pub_node)
    executor.add_node(sub_node)
    
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        pub_node.destroy_node()
        sub_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## Designing Effective Messages

When designing messages for humanoid robots, consider:

1. **Performance**: Minimize message size for real-time control
2. **Safety**: Include status fields for safety monitoring
3. **Expandability**: Design messages that can accommodate future needs
4. **Standardization**: Where possible, extend existing standard messages rather than creating completely new ones

## Summary

Custom messages allow you to represent exactly the data your humanoid robot needs to communicate. While we demonstrated using standard messages as containers, the principles shown here apply to true custom messages as well. The key is to design messages that are efficient, safe, and appropriate for your specific humanoid robot's needs.

In the next section, we'll explore URDF (Unified Robot Description Format), which is essential for representing humanoid robots in ROS 2.