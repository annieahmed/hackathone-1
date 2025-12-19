#!/usr/bin/env python3
# Basic Service Example for Humanoid Robot Joint Status
# File: basic_service_client_server.py

import rclpy
from rclpy.node import Node
from example_interfaces.srv import Trigger  # Using a standard service type for simplicity
import time
import threading


class JointStatusService(Node):
    def __init__(self):
        super().__init__('joint_status_service')
        self.srv = self.create_service(Trigger, 'get_joint_status', self.get_joint_status_callback)
        self.get_logger().info('Joint Status Service is ready')

    def get_joint_status_callback(self, request, response):
        self.get_logger().info('Received request for joint status')
        
        # Simulate some processing time
        time.sleep(0.5)
        
        # In a real robot, this would check actual joint states
        # For simulation, we'll just return success
        response.success = True
        response.message = 'All joints in safe positions'
        
        return response


class JointStatusClient(Node):
    def __init__(self):
        super().__init__('joint_status_client')
        self.cli = self.create_client(Trigger, 'get_joint_status')
        
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available, waiting again...')
        
        self.req = Trigger.Request()

    def send_request(self):
        self.future = self.cli.call_async(self.req)
        return self.future


def run_service():
    rclpy.init()
    service_node = JointStatusService()
    
    try:
        rclpy.spin(service_node)
    except KeyboardInterrupt:
        pass
    finally:
        service_node.destroy_node()
        rclpy.shutdown()


def run_client():
    time.sleep(2)  # Wait for service to be available
    rclpy.init()
    client_node = JointStatusClient()
    
    future = client_node.send_request()
    
    try:
        rclpy.spin_until_future_complete(client_node, future)
        if future.result() is not None:
            response = future.result()
            client_node.get_logger().info(
                f'Result: {response.success}, Message: {response.message}'
            )
        else:
            client_node.get_logger().error('Service call failed')
    except KeyboardInterrupt:
        client_node.get_logger().info('Interrupted by user')
    finally:
        client_node.destroy_node()
        rclpy.shutdown()


def main(args=None):
    # In a real application, you'd typically run service and client in separate processes
    # For this example, we'll just define the code structure
    print("This file contains both service and client code")
    print("To run the service: rclpy.init() and spin the JointStatusService")
    print("To run the client: rclpy.init() and call the service from JointStatusClient")


if __name__ == '__main__':
    main()