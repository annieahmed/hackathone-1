---
title: ROS 2 Services and Synchronous Communication
sidebar_position: 4
---

# ROS 2 Services and Synchronous Communication

## Learning Objectives

By the end of this section, you will be able to:

- Explain the concept of services and their role in ROS 2 communication
- Create service servers and clients
- Design service-based communication patterns for humanoid robots
- Implement a service client-server pair for synchronous robot control

## What are Services?

**Services** in ROS 2 implement a synchronous request-response communication pattern, similar to a reflex action or a specific query in a biological system. Unlike topics which provide asynchronous, one-way communication, services enable a client to send a request to a server and wait for a specific response. This is akin to the way the brain might send a direct command to move a limb and expect confirmation that the action was executed.

In our humanoid robot context, services are appropriate for operations that require a definitive response, such as:
- Requesting the current state of all joints
- Setting a specific configuration parameter
- Requesting a specific action with a guaranteed outcome
- Calibrating sensors or actuators

## Service Structure

A ROS 2 service consists of:

- **Service Definition**: Defines the request and response message types
- **Service Server**: A node that provides the service
- **Service Client**: A node that calls the service

The service definition file (`.srv`) specifies two parts:
- `Request`: The data that the client sends to the server
- `Response`: The data that the server sends back to the client

## Creating a Service Client-Server Example

Let's implement a service client-server pair for requesting a humanoid robot's joint positions. First, we'll create the service definition file:

```python
# joint_state_service.srv
---
# Request: Empty request to get all joint states
---
# Response: Joint names and their positions
string[] joint_names
float64[] positions
float64[] velocities
float64[] efforts
```

Now, let's create a service server that provides the humanoid's current joint states:

```python
# joint_state_server.py
import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger
import time
from sensor_msgs.msg import JointState

# For this example, we'll use the Trigger service which is already defined
# In practice, you'd define your own service
class JointStateServer(Node):
    def __init__(self):
        super().__init__('joint_state_server')
        
        # Create a simple service to request joint status
        self.srv = self.create_service(Trigger, 'get_joint_status', self.get_joint_status_callback)
        
        # Simulate joint states for a humanoid robot
        self.joint_states = JointState()
        self.joint_states.name = [
            'left_hip_joint', 'left_knee_joint', 'left_ankle_joint',
            'right_hip_joint', 'right_knee_joint', 'right_ankle_joint',
            'left_shoulder_joint', 'left_elbow_joint', 'left_wrist_joint',
            'right_shoulder_joint', 'right_elbow_joint', 'right_wrist_joint'
        ]
        self.joint_states.position = [0.0] * len(self.joint_states.name)
        self.joint_states.velocity = [0.0] * len(self.joint_states.name)
        self.joint_states.effort = [0.0] * len(self.joint_states.name)
        
        self.get_logger().info('Joint State Server initialized')

    def get_joint_status_callback(self, request, response):
        # In a real implementation, this would interface with the actual hardware
        # For simulation, we'll just return the current simulated values
        self.get_logger().info('Request for joint status received')
        
        # Simulate some time for processing
        time.sleep(0.1)
        
        # Check if all joints are in safe positions (simplified check)
        all_safe = all(abs(pos) < 2.0 for pos in self.joint_states.position)
        
        if all_safe:
            response.success = True
            response.message = f"All {len(self.joint_states.name)} joints are in safe positions"
        else:
            response.success = False
            response.message = "Some joints are in unsafe positions"
        
        return response

def main(args=None):
    rclpy.init(args=args)
    joint_state_server = JointStateServer()
    
    try:
        rclpy.spin(joint_state_server)
    except KeyboardInterrupt:
        pass
    finally:
        joint_state_server.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

Now, create a service client that requests joint status:

```python
# joint_status_client.py
import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger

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

def main(args=None):
    rclpy.init(args=args)
    client = JointStatusClient()
    
    future = client.send_request()
    
    try:
        rclpy.spin_until_future_complete(client, future)
        if future.result() is not None:
            response = future.result()
            client.get_logger().info(
                f'Result: {response.success}, Message: {response.message}'
            )
        else:
            client.get_logger().error('Service call failed')
    except KeyboardInterrupt:
        client.get_logger().info('Interrupted by user')
    finally:
        client.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Humanoid-Specific Service Design

When designing services for humanoid robots, consider:

- **Configuration Services**: For setting robot-specific parameters
- **Calibration Services**: For sensor and actuator calibration
- **Safety Services**: For emergency stop and safety checks
- **State Services**: For querying robot state at specific moments

## Synchronous vs. Asynchronous Communication

Understanding when to use services vs. topics is crucial:

- **Use Topics** when you need continuous, asynchronous data flow (sensor streams, status updates)
- **Use Services** when you need guaranteed response to a specific request (configuration changes, state queries, specific actions)
- **Use Actions** (next section) when you need to track the progress of a long-running operation

## Error Handling in Services

Service calls can fail for various reasons. Implement proper error handling:

```python
import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger

class RobustJointStatusClient(Node):
    def __init__(self):
        super().__init__('robust_joint_status_client')
        self.cli = self.create_client(Trigger, 'get_joint_status')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available, waiting again...')
        self.req = Trigger.Request()

    def send_request_with_retry(self, max_retries=3):
        for attempt in range(max_retries):
            try:
                self.future = self.cli.call_async(self.req)
                rclpy.spin_until_future_complete(self, self.future, timeout_sec=5.0)
                
                if self.future.result() is not None:
                    response = self.future.result()
                    self.get_logger().info(
                        f'Service call succeeded: {response.message}'
                    )
                    return response
                else:
                    self.get_logger().warning(f'Service call failed on attempt {attempt + 1}')
            except Exception as e:
                self.get_logger().error(f'Exception on attempt {attempt + 1}: {e}')
            
            if attempt < max_retries - 1:
                self.get_logger().info('Retrying service call...')
                time.sleep(1.0)
        
        self.get_logger().error('Service call failed after all retries')
        return None

def main(args=None):
    rclpy.init(args=args)
    client = RobustJointStatusClient()
    
    response = client.send_request_with_retry()
    if response:
        print(f"Success: {response.success}, Message: {response.message}")
    else:
        print("Service call ultimately failed")
    
    client.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Summary

Services provide synchronous, request-response communication in ROS 2. They're ideal for operations requiring a guaranteed response, such as configuration queries, state checks, and specific robot actions. In humanoid robotics, services complement the asynchronous communication provided by topics, offering reliable interactions when needed.

In the next section, we'll explore Actions, which are ideal for long-running tasks that require feedback on progress.