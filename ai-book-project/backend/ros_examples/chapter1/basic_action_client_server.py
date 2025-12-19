#!/usr/bin/env python3
# Basic Action Example for Humanoid Robot Joint Movement
# File: basic_action_client_server.py

import time
import rclpy
from rclpy.action import ActionServer, ActionClient
from rclpy.node import Node
from example_interfaces.action import Fibonacci  # Using a standard action type for simplicity


class JointMovementActionServer(Node):
    def __init__(self):
        super().__init__('joint_movement_action_server')
        self._action_server = ActionServer(
            self,
            Fibonacci,  # Using Fibonacci as a simple example action type
            'joint_movement_action',
            self.execute_callback)

    def execute_callback(self, goal_handle):
        self.get_logger().info('Executing goal...')
        
        # Simulate the joint movement
        feedback_msg = Fibonacci.Feedback()
        feedback_msg.sequence = [0, 1, 1]
        
        # Simulate the movement process
        for i in range(1, goal_handle.request.order):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('Goal canceled')
                return Fibonacci.Result()
                
            feedback_msg.sequence.append(feedback_msg.sequence[i] + feedback_msg.sequence[i-1])
            self.get_logger().info(f'Feedback: {feedback_msg.sequence}')
            
            goal_handle.publish_feedback(feedback_msg)
            time.sleep(0.2)  # Simulate time for movement
        
        goal_handle.succeed()
        result = Fibonacci.Result()
        result.sequence = feedback_msg.sequence
        self.get_logger().info(f'Result: {result.sequence}')
        
        return result


class JointMovementActionClient(Node):
    def __init__(self):
        super().__init__('joint_movement_action_client')
        self._action_client = ActionClient(self, Fibonacci, 'joint_movement_action')

    def send_goal(self, order):
        goal_msg = Fibonacci.Goal()
        goal_msg.order = order

        self._action_client.wait_for_server()

        self._send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback)
        
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected')
            return

        self.get_logger().info('Goal accepted')

        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def feedback_callback(self, feedback_msg):
        feedback = feedback_msg.feedback
        self.get_logger().info(f'Received feedback: {feedback.sequence}')

    def get_result_callback(self, future):
        result = future.result().result
        self.get_logger().info(f'Result: {result.sequence}')
        rclpy.shutdown()


def main(args=None):
    # Example usage of the action server and client
    print("This file contains both action server and client code")
    print("To run the server: rclpy.init() and spin the JointMovementActionServer")
    print("To run the client: rclpy.init() and send goal from JointMovementActionClient")


if __name__ == '__main__':
    main()