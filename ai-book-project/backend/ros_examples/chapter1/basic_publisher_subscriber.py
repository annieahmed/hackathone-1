#!/usr/bin/env python3
# Basic Publisher Example for Humanoid Robot Joint Control
# File: basic_publisher_subscriber.py

import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float64
import time
import threading


class JointCommandPublisher(Node):
    def __init__(self):
        super().__init__('joint_command_publisher')
        self.publisher = self.create_publisher(Float64, 'joint_command', 10)
        timer_period = 2  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0

    def timer_callback(self):
        msg = Float64()
        # Simulate varying joint positions for a humanoid robot
        msg.data = float(self.i % 10) * 0.5  # Values from 0.0 to 4.5
        self.publisher.publish(msg)
        self.get_logger().info(f'Publishing joint command: {msg.data}')
        self.i += 1


class JointStateSubscriber(Node):
    def __init__(self):
        super().__init__('joint_state_subscriber')
        self.subscription = self.create_subscription(
            Float64,
            'joint_command',
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning

    def listener_callback(self, msg):
        self.get_logger().info(f'Received joint command: {msg.data}')
        # In a real robot, this would command the physical joint
        # Here we just simulate processing the command


def main(args=None):
    rclpy.init(args=args)

    publisher = JointCommandPublisher()
    subscriber = JointStateSubscriber()

    # Use MultiThreadedExecutor to run both nodes simultaneously
    executor = rclpy.executors.MultiThreadedExecutor()
    executor.add_node(publisher)
    executor.add_node(subscriber)

    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        publisher.destroy_node()
        subscriber.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()