---
title: Understanding ROS 2 Nodes
sidebar_position: 2
---

# Understanding ROS 2 Nodes

## Learning Objectives

By the end of this section, you will be able to:

- Define what a ROS 2 node is and its role in the robotic system
- Create a basic ROS 2 node using Python
- Understand the lifecycle of a ROS 2 node
- Apply node concepts to humanoid robot subsystems

## What is a Node?

In ROS 2, a **Node** is the fundamental building block of a robotic application. Conceptually, it's similar to a process in traditional computing - a running unit of software that performs a specific function. In the context of our "robotic nervous system" metaphor, nodes are like specialized organs or subsystems, each responsible for a particular aspect of the robot's functionality.

For a humanoid robot, nodes might represent:
- Vision processing systems
- Motor controllers for joints
- Path planning algorithms
- Speech recognition modules
- AI decision-making systems

## Creating Your First Node

Let's create a simple ROS 2 node that simulates a humanoid joint controller. First, make sure you have ROS 2 Humble Hawksbill installed.

Create the basic structure for this node in Python:

```python
# humanoid_joint_controller.py
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64

class HumanoidJointController(Node):
    def __init__(self):
        super().__init__('humanoid_joint_controller')
        
        # Create a subscription to receive joint position commands
        self.subscription = self.create_subscription(
            Float64,
            'joint_position_command',
            self.listener_callback,
            10
        )
        self.subscription  # Prevent unused variable warning
        
        # Create a publisher to report joint status
        self.publisher = self.create_publisher(
            Float64,
            'joint_status',
            10
        )
        
        # Simulate current joint position
        self.current_position = 0.0
        
        self.get_logger().info('Humanoid Joint Controller node initialized')

    def listener_callback(self, msg):
        self.get_logger().info(f'Received joint position command: {msg.data}')
        
        # In a real robot, this would command the physical joint
        self.current_position = msg.data
        
        # Publish updated joint status
        status_msg = Float64()
        status_msg.data = self.current_position
        self.publisher.publish(status_msg)
        self.get_logger().info(f'Published joint status: {status_msg.data}')

def main(args=None):
    rclpy.init(args=args)
    
    joint_controller = HumanoidJointController()
    
    try:
        rclpy.spin(joint_controller)
    except KeyboardInterrupt:
        pass
    finally:
        joint_controller.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Node Lifecycle

ROS 2 nodes have a well-defined lifecycle that allows for more sophisticated state management than the simple on/off nature of basic nodes. The node lifecycle includes:

1. **Unconfigured**: The node is created but not yet configured
2. **Inactive**: The node is configured but not executing
3. **Active**: The node is running and executing its callbacks
4. **Finalized**: The node has been shut down and cleaned up

For our humanoid robot, we might want to use lifecycle nodes for safety-critical systems. For example, a leg controller node might start in the unconfigured state, move to inactive when safety checks pass, and only then transition to active when the robot is ready to move.

## Humanoid-Specific Node Design

When designing nodes for humanoid robots, consider:

- **Modularity**: Each joint controller should be a separate node for fault isolation
- **Resource Management**: Monitor CPU and memory usage, especially for real-time control nodes
- **Timing**: Critical control loops require precise timing to maintain balance
- **Safety**: Implement proper error handling and safe shutdown procedures

## Summary

Nodes form the foundation of ROS 2 applications. In humanoid robotics, they enable modular, distributed control where different subsystems can be developed, tested, and maintained independently. Each node represents a specialized organ in the robotic nervous system, performing a specific function while communicating with other nodes through topics, services, and actions.

In the next section, we'll explore how nodes communicate with each other using topics.