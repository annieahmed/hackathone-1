---
title: ROS 2 Topics and Message Passing
sidebar_position: 3
---

# ROS 2 Topics and Message Passing

## Learning Objectives

By the end of this section, you will be able to:

- Explain the concept of topics and their role in ROS 2 communication
- Create publishers and subscribers for data exchange
- Design topic-based communication patterns for humanoid robots
- Implement a publisher-subscriber pair for sensor data exchange

## What are Topics?

**Topics** in ROS 2 implement a publish-subscribe communication pattern, similar to the way nerves carry information in a biological nervous system. Topics are named buses over which nodes exchange messages. Unlike services (which we'll cover next), topic communication is asynchronous - the publisher sends messages without waiting for a response, and any number of subscribers can listen to the same topic.

In our humanoid robot metaphor, topics are like the neural pathways that carry sensory information from sensors to the "brain" (AI algorithms) and motor commands from the "brain" to actuators.

## Publisher-Subscriber Pattern

The publish-subscribe pattern consists of two main components:

- **Publishers**: Nodes that send messages to a topic
- **Subscribers**: Nodes that receive messages from a topic

A single topic can have multiple publishers and multiple subscribers, creating a flexible communication network. For example, a camera sensor node might publish images to a topic, with multiple perception nodes (object detection, depth estimation, etc.) subscribing to that topic.

## Creating a Publisher-Subscriber Example

Let's implement a publisher-subscriber pair that simulates sensor data flow relevant to humanoid robots. This will be the code example mentioned in the user story acceptance criteria.

First, create a publisher that simulates IMU (Inertial Measurement Unit) data from a humanoid robot's torso:

```python
# imu_publisher.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
import math
import time

class ImuPublisher(Node):
    def __init__(self):
        super().__init__('imu_publisher')
        self.publisher = self.create_publisher(Imu, 'humanoid_imu_data', 10)
        timer_period = 0.1  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0

    def timer_callback(self):
        msg = Imu()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'torso_imu'
        
        # Simulate IMU data with slight variations
        msg.orientation.x = 0.0
        msg.orientation.y = 0.0
        msg.orientation.z = math.sin(self.i / 100.0)
        msg.orientation.w = math.cos(self.i / 100.0)
        
        # Angular velocity (simulating minor balance adjustments)
        msg.angular_velocity.x = math.sin(self.i / 50.0) * 0.1
        msg.angular_velocity.y = math.cos(self.i / 50.0) * 0.1
        msg.angular_velocity.z = 0.0
        
        # Linear acceleration (simulating movement)
        msg.linear_acceleration.x = math.cos(self.i / 30.0) * 0.5
        msg.linear_acceleration.y = math.sin(self.i / 30.0) * 0.5
        msg.linear_acceleration.z = 9.81  # gravity
        
        self.publisher.publish(msg)
        self.get_logger().info(f'Publishing IMU data: ({msg.linear_acceleration.x:.2f}, {msg.linear_acceleration.y:.2f}, {msg.linear_acceleration.z:.2f})')
        self.i += 1

def main(args=None):
    rclpy.init(args=args)
    imu_publisher = ImuPublisher()
    
    try:
        rclpy.spin(imu_publisher)
    except KeyboardInterrupt:
        pass
    finally:
        imu_publisher.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

Now, create a subscriber that receives and processes this IMU data:

```python
# imu_subscriber.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
import math

class ImuSubscriber(Node):
    def __init__(self):
        super().__init__('imu_subscriber')
        self.subscription = self.create_subscription(
            Imu,
            'humanoid_imu_data',
            self.listener_callback,
            10
        )
        self.subscription  # Prevent unused variable warning
        self.get_logger().info('IMU Subscriber node initialized')

    def listener_callback(self, msg):
        # Extract orientation from quaternion
        orientation_z = msg.orientation.z
        orientation_w = msg.orientation.w
        yaw = math.atan2(2.0 * (orientation_w * orientation_z), 
                         1.0 - 2.0 * (orientation_z * orientation_z))
        
        # Calculate magnitude of linear acceleration
        accel_magnitude = math.sqrt(
            msg.linear_acceleration.x ** 2 + 
            msg.linear_acceleration.y ** 2 + 
            msg.linear_acceleration.z ** 2
        )
        
        # Log important data for humanoid balance
        self.get_logger().info(
            f'Received IMU data - Yaw: {yaw:.2f}, Accel Magnitude: {accel_magnitude:.2f}'
        )
        
        # Check if humanoid is balanced (simplified check)
        if abs(msg.linear_acceleration.x) > 5.0:
            self.get_logger().warn('Humanoid may be unbalanced! X-acceleration is high.')

def main(args=None):
    rclpy.init(args=args)
    imu_subscriber = ImuSubscriber()
    
    try:
        rclpy.spin(imu_subscriber)
    except KeyboardInterrupt:
        pass
    finally:
        imu_subscriber.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Humanoid-Specific Topic Design

When designing topics for humanoid robots, consider:

- **Sensor Integration**: Topics for different sensor modalities (vision, touch, proprioception)
- **Control Hierarchy**: Topics for different control levels (high-level goals, mid-level planning, low-level motor commands)
- **Safety Systems**: Dedicated topics for safety-critical information
- **Coordination**: Topics that enable coordination between different body parts

## Quality of Service (QoS) Considerations

For humanoid robots, timing and reliability are crucial. ROS 2 provides Quality of Service (QoS) settings to fine-tune communication behavior:

- **Reliability**: Whether messages are guaranteed to be delivered
- **Durability**: Whether late-joining subscribers receive previous messages
- **History**: How many messages to store
- **Deadline**: Maximum time between messages

For safety-critical data like IMU readings for balance control, you might use:

```python
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy

qos_profile = QoSProfile(
    depth=10,
    reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.VOLATILE
)
```

## Summary

Topics provide the asynchronous communication backbone for ROS 2 systems. In humanoid robotics, they enable the distributed processing of sensor data and coordination of actions across different body parts. The publisher-subscriber pattern allows for flexible, decoupled system design where multiple nodes can respond to the same information.

In the next section, we'll explore services, which provide synchronous request-response communication.