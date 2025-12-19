---
title: ROS 2 Actions and Asynchronous Communication with Feedback
sidebar_position: 5
---

# ROS 2 Actions and Asynchronous Communication with Feedback

## Learning Objectives

By the end of this section, you will be able to:

- Explain the concept of actions and their role in ROS 2 communication
- Create action servers and clients
- Design action-based communication patterns for humanoid robots
- Implement an action client-server pair for long-running robot tasks

## What are Actions?

**Actions** in ROS 2 implement a more sophisticated form of communication that combines aspects of both services and topics. Like services, actions are designed for specific tasks, but unlike services, they are intended for long-running operations and provide continuous feedback and status updates. Think of actions as complex behaviors in a biological system that have a beginning, middle, and end, with the ability to report progress along the way.

In humanoid robotics, actions are ideal for:
- Walking to a specific location (with feedback on progress)
- Performing a manipulation task (with feedback on grasp success)
- Executing a dance routine (with feedback on step completion)
- Conducting a full system diagnostic (with feedback on each test)

## Action Structure

A ROS 2 action consists of three message types:

- **Goal**: The request sent to start the action
- **Result**: The final outcome of the action
- **Feedback**: Continuous updates on the action's progress

The action definition file (`.action`) specifies:

```
# Goal definition
float64 target_position
---
# Result definition
bool reached_target
float64 final_position
---
# Feedback definition
float64 current_position
float64 distance_to_goal
```

## Creating an Action Client-Server Example

Let's implement an action client-server pair for controlling a humanoid robot's leg movement to reach a specific position. 

First, let's create an action server that controls a humanoid leg:

```python
# leg_movement_server.py
import time
import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.node import Node
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration

class LegMovementActionServer(Node):
    def __init__(self):
        super().__init__('leg_movement_action_server')
        
        # Action server to move the leg to a target position
        self._action_server = ActionServer(
            self,
            FollowJointTrajectory,
            'leg_movement_controller',
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback
        )
        
        self.get_logger().info('Leg Movement Action Server initialized')

    def goal_callback(self, goal_request):
        """Accept or reject a client request to begin an action."""
        # Validate the goal request
        if len(goal_request.trajectory.points) == 0:
            self.get_logger().info('Rejected goal request with no trajectory points')
            return GoalResponse.REJECT
        else:
            self.get_logger().info('Accepted goal request')
            return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        """Accept or reject a client request to cancel an action."""
        self.get_logger().info('Received cancel request')
        return CancelResponse.ACCEPT

    async def execute_callback(self, goal_handle):
        """Execute the goal."""
        self.get_logger().info('Executing goal...')
        
        # Get the target trajectory
        target_trajectory = goal_handle.request.trajectory
        feedback_msg = FollowJointTrajectory.Feedback()
        feedback_msg.joint_names = target_trajectory.joint_names
        
        # Simulate moving through the trajectory
        for i, point in enumerate(target_trajectory.points):
            # Check if there's a cancel request
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('Goal canceled')
                return FollowJointTrajectory.Result()
            
            # Simulate moving to this trajectory point
            # In a real robot, this would interface with the actual hardware
            self.get_logger().info(f'Moving to trajectory point {i+1}/{len(target_trajectory.points)}')
            
            # Simulate time to reach this point
            time.sleep(0.5)
            
            # Update feedback
            feedback_msg.actual.positions = point.positions
            feedback_msg.actual.velocities = point.velocities
            feedback_msg.desired = point
            feedback_msg.error.positions = [0.0] * len(point.positions)  # No error in simulation
            
            # Publish feedback
            goal_handle.publish_feedback(feedback_msg)
            
            self.get_logger().info(f'Feedback: current position = {point.positions}')
        
        # Check if the goal was canceled
        if goal_handle.is_cancel_requested:
            goal_handle.canceled()
            self.get_logger().info('Goal canceled')
            return FollowJointTrajectory.Result()
        
        # Return success result
        goal_handle.succeed()
        result = FollowJointTrajectory.Result()
        result.error_string = "Trajectory completed successfully"
        self.get_logger().info('Goal succeeded')
        return result

def main(args=None):
    rclpy.init(args=args)
    action_server = LegMovementActionServer()
    
    try:
        rclpy.spin(action_server)
    except KeyboardInterrupt:
        pass
    finally:
        action_server.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

Now, create an action client that sends a trajectory goal for leg movement:

```python
# leg_movement_client.py
import time
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

class LegMovementActionClient(Node):
    def __init__(self):
        super().__init__('leg_movement_action_client')
        self._action_client = ActionClient(self, FollowJointTrajectory, 'leg_movement_controller')

    def send_goal(self, joint_names, trajectory_points):
        # Wait for the action server to be available
        self._action_client.wait_for_server()
        
        # Create the goal message
        goal_msg = FollowJointTrajectory.Goal()
        goal_msg.trajectory.joint_names = joint_names
        
        # Add the trajectory points
        for point in trajectory_points:
            trajectory_point = JointTrajectoryPoint()
            trajectory_point.positions = point['positions']
            trajectory_point.velocities = point['velocities']
            trajectory_point.accelerations = point['accelerations']
            trajectory_point.time_from_start = Duration(sec=point['time_sec'], nanosec=point['time_nsec'])
            goal_msg.trajectory.points.append(trajectory_point)
        
        # Send the goal
        self._send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )
        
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
        self.get_logger().info(f'Received feedback: current positions = {feedback.actual.positions}')

    def get_result_callback(self, future):
        result = future.result().result
        self.get_logger().info(f'Result: {result.error_string}')
        rclpy.shutdown()

def main(args=None):
    rclpy.init(args=args)
    action_client = LegMovementActionClient()
    
    # Define the trajectory for the leg
    joint_names = ['left_hip_joint', 'left_knee_joint', 'left_ankle_joint']
    trajectory_points = [
        {
            'positions': [0.0, 0.0, 0.0],
            'velocities': [0.0, 0.0, 0.0],
            'accelerations': [0.0, 0.0, 0.0],
            'time_sec': 1, 'time_nsec': 0
        },
        {
            'positions': [0.5, -1.0, 0.5],
            'velocities': [0.0, 0.0, 0.0],
            'accelerations': [0.0, 0.0, 0.0],
            'time_sec': 2, 'time_nsec': 0
        },
        {
            'positions': [0.0, 0.0, 0.0],
            'velocities': [0.0, 0.0, 0.0],
            'accelerations': [0.0, 0.0, 0.0],
            'time_sec': 3, 'time_nsec': 0
        }
    ]
    
    action_client.send_goal(joint_names, trajectory_points)
    
    try:
        rclpy.spin(action_client)
    except KeyboardInterrupt:
        pass
    finally:
        action_client.destroy_node()

if __name__ == '__main__':
    main()
```

## Humanoid-Specific Action Design

When designing actions for humanoid robots, consider:

- **Locomotion Actions**: Walking, running, climbing stairs
- **Manipulation Actions**: Grasping, lifting, placing objects
- **Balance Actions**: Recovery from disturbances, standing up
- **Behavioral Actions**: Greeting, dancing, gestures

## Advanced Action Concepts

### Preemption
Actions can be preempted by new goals, allowing for dynamic replanning:

```python
# In the execute_callback, you can check for new goals:
if goal_handle.is_new_goal_available:
    # Cancel current execution and start new goal
    self.get_logger().info('Preempting current goal for new one')
    goal_handle.abort()
    return FollowJointTrajectory.Result()
```

### Multiple Action Servers
For humanoid robots, it's common to have multiple action servers for different subsystems:
- One for each arm (for manipulation tasks)
- One for leg locomotion
- One for head/neck movement

## Error Handling in Actions

Actions provide rich error reporting through their result messages:

```python
async def execute_callback(self, goal_handle):
    try:
        # Execute the action...
        if some_error_condition:
            goal_handle.abort()
            result = FollowJointTrajectory.Result()
            result.error_code = -1  # Custom error code
            result.error_string = "Obstacle detected, cannot proceed"
            return result
            
        # If successful
        goal_handle.succeed()
        result = FollowJointTrajectory.Result()
        result.error_string = "Operation completed successfully"
        return result
    except Exception as e:
        # Handle unexpected errors
        goal_handle.abort()
        result = FollowJointTrajectory.Result()
        result.error_string = f"Unexpected error: {str(e)}"
        return result
```

## Summary

Actions provide a sophisticated communication mechanism ideal for long-running operations that require feedback. They're perfect for humanoid robot tasks like locomotion, manipulation, and complex behaviors where you need to monitor progress and potentially cancel or modify the action. Actions bridge the gap between the simple request-response pattern of services and the continuous data flow of topics, offering both structured communication and real-time feedback.

With this understanding of nodes, topics, services, and actions, you have the foundation to build sophisticated ROS 2 applications for humanoid robotics.