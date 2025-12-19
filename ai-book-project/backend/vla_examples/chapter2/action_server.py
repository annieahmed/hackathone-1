"""
ROS 2 Action Server Implementation for Humanoid Robot Control

This module implements a complete ROS 2 action server that executes commands
received from the VLA system. This version includes enhanced features for
the Planning & Action Execution chapter.
"""

import rclpy
from rclpy.action import ActionServer, GoalResponse, CancelResponse
from rclpy.node import Node
from rclpy.executors import MultiThreadedExecutor
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.qos import QoSProfile, DurabilityPolicy

from std_msgs.msg import String
from geometry_msgs.msg import Twist, Point
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

from enum import Enum
import time
import threading
from typing import Dict, Any, Optional
import json


class RobotCommandType(Enum):
    """Types of commands the humanoid robot can execute."""
    NAVIGATE = "navigate"
    GRASP = "grasp"
    PLACE = "place"
    SPEAK = "speak"
    WAVE = "wave"
    LOOK_AT = "look_at"
    MOVE = "move"
    DETECT = "detect"


class RobotActionGoal:
    """Action goal definition for humanoid robot commands."""
    def __init__(self):
        self.command = ""
        self.parameters = {}
        self.priority = 1  # 1 = high priority, 10 = low priority


class RobotActionResult:
    """Action result definition for humanoid robot commands."""
    def __init__(self):
        self.success = False
        self.message = ""
        self.execution_time = 0.0
        self.action_log = []


class RobotActionFeedback:
    """Action feedback definition for humanoid robot commands."""
    def __init__(self):
        self.status = ""
        self.progress = 0.0
        self.current_step = ""
        self.remaining_steps = []


class VLAActionServer(Node):
    """
    A ROS 2 action server for processing VLA system commands
    and controlling a humanoid robot with enhanced capabilities.
    """
    
    def __init__(self):
        super().__init__('vla_action_server')
        
        # Create action server with a reentrant callback group to handle multiple goals
        callback_group = ReentrantCallbackGroup()
        self._action_server = ActionServer(
            self,
            RobotActionGoal,  # In practice, this would use actual action definitions
            'execute_robot_command',
            self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback,
            callback_group=callback_group
        )
        
        # Publishers for robot control
        self.cmd_vel_publisher = self.create_publisher(Twist, 'cmd_vel', 10)
        self.speech_publisher = self.create_publisher(String, 'robot_speech', 10)
        self.joint_trajectory_publisher = self.create_publisher(JointTrajectory, 'joint_trajectory', 10)
        
        # Robot state tracking
        self.current_position = Point(x=0.0, y=0.0, z=0.0)
        self.joint_states = {}
        self.is_executing = False
        self.current_goal = None
        
        # Create a timer to simulate robot state updates
        self.timer = self.create_timer(0.1, self.update_robot_state)
        
        self.get_logger().info('Enhanced VLA Action Server initialized')
    
    def goal_callback(self, goal_request):
        """Accept or reject a goal request."""
        self.get_logger().info(f'Received goal request: {goal_request.command}')
        
        # Check if we can handle this goal
        if self.is_executing:
            self.get_logger().info('Current goal is executing, rejecting new goal')
            return GoalResponse.REJECT
        
        # Check if command type is supported
        if goal_request.command not in [cmd.value for cmd in RobotCommandType]:
            self.get_logger().error(f'Unsupported command: {goal_request.command}')
            return GoalResponse.REJECT
        
        return GoalResponse.ACCEPT
    
    def cancel_callback(self, goal_handle):
        """Accept or reject a cancel request."""
        self.get_logger().info('Received cancel request')
        return CancelResponse.ACCEPT
    
    def execute_callback(self, goal_handle):
        """
        Execute the robot command based on the VLA system decision.
        
        Args:
            goal_handle: The action goal handle
            
        Returns:
            Result of the action execution
        """
        self.get_logger().info(f'Executing robot command: {goal_handle.command}')
        self.is_executing = True
        self.current_goal = goal_handle
        
        start_time = time.time()
        action_log = []
        
        try:
            # Update feedback
            feedback_msg = RobotActionFeedback()
            feedback_msg.status = "Processing command"
            feedback_msg.progress = 0.0
            feedback_msg.current_step = "Starting execution"
            goal_handle.publish_feedback(feedback_msg)
            
            # Process the command
            success = self.process_command(goal_handle.command, goal_handle.parameters, goal_handle, action_log)
            
            # Calculate execution time
            execution_time = time.time() - start_time
            
            # Create result
            result = RobotActionResult()
            result.success = success
            result.message = "Command executed successfully" if success else "Command failed"
            result.execution_time = execution_time
            result.action_log = action_log
            
            if success:
                goal_handle.succeed()
                self.get_logger().info(f'Command execution succeeded in {execution_time:.2f}s')
            else:
                goal_handle.abort()
                self.get_logger().info(f'Command execution failed after {execution_time:.2f}s')
                
        except Exception as e:
            self.get_logger().error(f'Error during command execution: {e}')
            
            result = RobotActionResult()
            result.success = False
            result.message = f"Execution error: {str(e)}"
            result.execution_time = time.time() - start_time
            result.action_log = action_log
            
            goal_handle.abort()
        
        finally:
            self.is_executing = False
            self.current_goal = None
        
        return result
    
    def process_command(self, command: str, parameters: Dict, goal_handle, action_log: list) -> bool:
        """
        Process the specific robot command with detailed state updates.
        
        Args:
            command: The command to execute
            parameters: Additional parameters for the command
            goal_handle: The goal handle for feedback
            action_log: List to log actions taken
            
        Returns:
            True if command executed successfully, False otherwise
        """
        # Define sequence of actions for complex commands
        command_sequences = {
            RobotCommandType.NAVIGATE.value: [
                ("validate_destination", self.validate_destination),
                ("plan_path", self.plan_path),
                ("execute_navigation", self.execute_navigation)
            ],
            RobotCommandType.GRASP.value: [
                ("locate_object", self.locate_object),
                ("approach_object", self.approach_object),
                ("grasp_object", self.grasp_object)
            ],
            RobotCommandType.WAVE.value: [
                ("move_arm_to_wave_position", self.move_arm_to_wave_position),
                ("execute_wave_motion", self.execute_wave_motion),
                ("return_to_home_position", self.return_to_home_position)
            ]
        }
        
        # Update feedback
        feedback_msg = RobotActionFeedback()
        feedback_msg.status = "Initiating command sequence"
        feedback_msg.current_step = command
        feedback_msg.progress = 0.0
        goal_handle.publish_feedback(feedback_msg)
        
        try:
            if command in command_sequences:
                # Execute a sequence of actions for complex commands
                sequence = command_sequences[command]
                total_steps = len(sequence)
                
                for i, (step_name, step_func) in enumerate(sequence):
                    feedback_msg.status = f"Executing {step_name}"
                    feedback_msg.current_step = step_name
                    feedback_msg.progress = (i / total_steps) * 100.0
                    goal_handle.publish_feedback(feedback_msg)
                    
                    success = step_func(parameters, action_log)
                    if not success:
                        action_log.append(f"Step {step_name} failed")
                        return False
                    
                    action_log.append(f"Step {step_name} completed")
                    time.sleep(0.5)  # Simulate processing time
                
                return True
            
            else:
                # Handle simple commands directly
                if command == RobotCommandType.SPEAK.value:
                    return self.speak(parameters.get("text", "Hello"), action_log)
                elif command == RobotCommandType.LOOK_AT.value:
                    return self.look_at(parameters.get("target", "forward"), action_log)
                elif command == RobotCommandType.MOVE.value:
                    return self.move(parameters, action_log)
                else:
                    self.get_logger().warn(f"Unknown command: {command}")
                    return False
        
        except Exception as e:
            self.get_logger().error(f"Error processing command {command}: {e}")
            action_log.append(f"Error processing command: {e}")
            return False
    
    def validate_destination(self, parameters: Dict, action_log: list) -> bool:
        """Validate that the destination is reachable."""
        # In a real implementation, this would check maps and obstacles
        action_log.append("Validated destination")
        self.get_logger().info("Destination validated")
        return True
    
    def plan_path(self, parameters: Dict, action_log: list) -> bool:
        """Plan a path to the destination."""
        # In a real implementation, this would use path planning algorithms
        action_log.append("Planned path to destination")
        self.get_logger().info("Path planned")
        return True
    
    def execute_navigation(self, parameters: Dict, action_log: list) -> bool:
        """Execute navigation to destination."""
        # Simulate navigation by publishing velocity commands
        twist_msg = Twist()
        twist_msg.linear.x = 0.5  # Move forward at 0.5 m/s
        twist_msg.angular.z = 0.0  # No rotation
        
        # For simplicity, just move forward for 2 seconds
        for _ in range(20):  # 20 iterations at 10Hz = 2 seconds
            self.cmd_vel_publisher.publish(twist_msg)
            time.sleep(0.1)
        
        # Stop the robot
        stop_msg = Twist()
        self.cmd_vel_publisher.publish(stop_msg)
        
        action_log.append("Navigation completed")
        self.get_logger().info("Navigation completed")
        return True
    
    def locate_object(self, parameters: Dict, action_log: list) -> bool:
        """Locate an object in the environment."""
        # In a real implementation, this would use computer vision
        target_object = parameters.get("target_object", "object")
        action_log.append(f"Located {target_object}")
        self.get_logger().info(f"Located {target_object}")
        return True
    
    def approach_object(self, parameters: Dict, action_log: list) -> bool:
        """Approach the located object."""
        # Simulate approach by moving forward
        twist_msg = Twist()
        twist_msg.linear.x = 0.2  # Move forward slowly
        twist_msg.angular.z = 0.0
        
        # Move forward for 1 second
        for _ in range(10):  # 10 iterations at 10Hz = 1 second
            self.cmd_vel_publisher.publish(twist_msg)
            time.sleep(0.1)
        
        # Stop the robot
        stop_msg = Twist()
        self.cmd_vel_publisher.publish(stop_msg)
        
        action_log.append("Approached object")
        self.get_logger().info("Approached object")
        return True
    
    def grasp_object(self, parameters: Dict, action_log: list) -> bool:
        """Grasp the object."""
        # In a real implementation, this would control the robot's gripper
        target_object = parameters.get("target_object", "object")
        action_log.append(f"Grasped {target_object}")
        self.get_logger().info(f"Grasped {target_object}")
        return True
    
    def move_arm_to_wave_position(self, parameters: Dict, action_log: list) -> bool:
        """Move arm to initial wave position."""
        # Simulate by publishing joint trajectory
        trajectory_msg = JointTrajectory()
        trajectory_msg.joint_names = ["right_shoulder_pitch", "right_shoulder_roll", "right_elbow"]
        
        point = JointTrajectoryPoint()
        point.positions = [0.5, 0.3, 0.8]  # Example positions
        point.time_from_start.sec = 1
        point.time_from_start.nanosec = 0
        
        trajectory_msg.points.append(point)
        self.joint_trajectory_publisher.publish(trajectory_msg)
        
        action_log.append("Arm moved to wave position")
        self.get_logger().info("Arm moved to wave position")
        time.sleep(1.0)  # Wait for movement to complete
        return True
    
    def execute_wave_motion(self, parameters: Dict, action_log: list) -> bool:
        """Execute waving motion."""
        # Simulate wave by publishing multiple joint trajectories
        for i in range(3):  # Wave 3 times
            trajectory_msg = JointTrajectory()
            trajectory_msg.joint_names = ["right_elbow"]
            
            point = JointTrajectoryPoint()
            point.positions = [0.8 + (0.2 * (-1)**i)]  # Alternate positions
            point.time_from_start.sec = 0
            point.time_from_start.nanosec = 500000000  # 0.5 seconds
            
            trajectory_msg.points.append(point)
            self.joint_trajectory_publisher.publish(trajectory_msg)
            
            time.sleep(0.5)
        
        action_log.append("Wave motion completed")
        self.get_logger().info("Wave motion completed")
        return True
    
    def return_to_home_position(self, parameters: Dict, action_log: list) -> bool:
        """Return arm to home position."""
        # Simulate by publishing joint trajectory
        trajectory_msg = JointTrajectory()
        trajectory_msg.joint_names = ["right_shoulder_pitch", "right_shoulder_roll", "right_elbow"]
        
        point = JointTrajectoryPoint()
        point.positions = [0.0, 0.0, 0.0]  # Home positions
        point.time_from_start.sec = 1
        point.time_from_start.nanosec = 0
        
        trajectory_msg.points.append(point)
        self.joint_trajectory_publisher.publish(trajectory_msg)
        
        action_log.append("Arm returned to home position")
        self.get_logger().info("Arm returned to home position")
        time.sleep(1.0)  # Wait for movement to complete
        return True
    
    def speak(self, text: str, action_log: list) -> bool:
        """Make the robot speak the specified text."""
        msg = String()
        msg.data = text
        self.speech_publisher.publish(msg)
        
        action_log.append(f"Spoke: {text}")
        self.get_logger().info(f"Robot spoke: {text}")
        return True
    
    def look_at(self, target: str, action_log: list) -> bool:
        """Make the robot look at the specified target."""
        # In a real implementation, this would control the head joints
        action_log.append(f"Looked at: {target}")
        self.get_logger().info(f"Robot looked at: {target}")
        return True
    
    def move(self, parameters: Dict, action_log: list) -> bool:
        """Move the robot in a specific direction."""
        direction = parameters.get("direction", "forward")
        distance = parameters.get("distance", 1.0)
        
        twist_msg = Twist()
        
        if direction == "forward":
            twist_msg.linear.x = 0.5
        elif direction == "backward":
            twist_msg.linear.x = -0.5
        elif direction == "left":
            twist_msg.angular.z = 0.5
        elif direction == "right":
            twist_msg.angular.z = -0.5
        else:
            self.get_logger().error(f"Unknown direction: {direction}")
            return False
        
        # Calculate movement time based on distance and speed
        movement_time = abs(distance / 0.5)  # 0.5 m/s speed
        
        # Execute movement
        start_time = time.time()
        while time.time() - start_time < movement_time:
            self.cmd_vel_publisher.publish(twist_msg)
            time.sleep(0.1)
        
        # Stop the robot
        stop_msg = Twist()
        self.cmd_vel_publisher.publish(stop_msg)
        
        action_log.append(f"Moved {direction} for {movement_time}s")
        self.get_logger().info(f"Robot moved {direction} for {movement_time:.2f}s")
        return True
    
    def update_robot_state(self):
        """Update the robot's internal state (simulated)."""
        # In a real implementation, this would subscribe to odometry and joint state topics
        pass


def main(args=None):
    """Main function to run the VLA Action Server."""
    rclpy.init(args=args)
    
    action_server = VLAActionServer()
    
    # Use a multi-threaded executor to handle callbacks
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(action_server)
    
    try:
        action_server.get_logger().info('Starting action server...')
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        action_server.get_logger().info('Shutting down action server...')
        action_server.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()