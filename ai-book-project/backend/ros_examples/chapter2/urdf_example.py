#!/usr/bin/env python3
# URDF loading and manipulation example for humanoid robot
# File: urdf_example.py

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from visualization_msgs.msg import Marker, MarkerArray
from geometry_msgs.msg import Point
import math


class URDFManipulationDemo(Node):
    def __init__(self):
        super().__init__('urdf_manipulation_demo')
        
        # Publisher for joint states (if we were controlling a simulated robot)
        self.joint_state_pub = self.create_publisher(
            JointState,
            'joint_states',
            10
        )
        
        # Publisher for visualization markers (to visualize the robot structure)
        self.marker_pub = self.create_publisher(
            MarkerArray,
            'robot_markers',
            10
        )
        
        # Timer to publish visualization
        self.viz_timer = self.create_timer(0.1, self.publish_visualization)
        
        # Simple representation of humanoid structure
        # In a real application, this would come from parsing a URDF file
        self.links = [
            {'name': 'torso', 'parent': None, 'offset': (0, 0, 0.5), 'size': (0.3, 0.15, 0.4)},
            {'name': 'right_thigh', 'parent': 'torso', 'offset': (0, -0.1, 0.1), 'size': (0.3, 0.05, 0.05)},
            {'name': 'right_shin', 'parent': 'right_thigh', 'offset': (0, 0, -0.3), 'size': (0.3, 0.05, 0.05)},
            {'name': 'right_foot', 'parent': 'right_shin', 'offset': (0, 0, -0.3), 'size': (0.2, 0.1, 0.05)},
            {'name': 'left_thigh', 'parent': 'torso', 'offset': (0, 0.1, 0.1), 'size': (0.3, 0.05, 0.05)},
            {'name': 'left_shin', 'parent': 'left_thigh', 'offset': (0, 0, -0.3), 'size': (0.3, 0.05, 0.05)},
            {'name': 'left_foot', 'parent': 'left_shin', 'offset': (0, 0, -0.3), 'size': (0.2, 0.1, 0.05)},
        ]
        
        # Joint definitions
        self.joints = [
            {'name': 'right_hip_joint', 'parent': 'torso', 'child': 'right_thigh'},
            {'name': 'right_knee_joint', 'parent': 'right_thigh', 'child': 'right_shin'},
            {'name': 'right_ankle_joint', 'parent': 'right_shin', 'child': 'right_foot'},
            {'name': 'left_hip_joint', 'parent': 'torso', 'child': 'left_thigh'},
            {'name': 'left_knee_joint', 'parent': 'left_thigh', 'child': 'left_shin'},
            {'name': 'left_ankle_joint', 'parent': 'left_shin', 'child': 'left_foot'},
        ]
        
        # Simulated joint positions
        self.joint_positions = {
            'right_hip_joint': 0.0,
            'right_knee_joint': 0.0,
            'right_ankle_joint': 0.0,
            'left_hip_joint': 0.0,
            'left_knee_joint': 0.0,
            'left_ankle_joint': 0.0,
        }
        
        # Timer to simulate changing joint positions
        self.joint_timer = self.create_timer(0.5, self.update_joints)
        
        self.get_logger().info('URDF Manipulation Demo initialized')

    def calculate_link_positions(self):
        """Calculate positions of links based on joint angles (simplified)"""
        # This is a simplified forward kinematics calculation
        # For a real humanoid, you'd use a kinematics library like KDL or PyKDL
        
        # Start with torso position
        positions = {'torso': (0, 0, 0)}  # Base position
        
        # Calculate positions for each link based on parent and joint angles
        # This is a simplified example - in reality, each joint would affect
        # the position of all descendant links
        for joint in self.joints:
            joint_name = joint['name']
            parent_link = joint['parent']
            child_link = joint['child']
            
            if parent_link in positions:
                parent_pos = positions[parent_link]
                
                # Extract joint angle for this joint
                joint_angle = self.joint_positions[joint_name]
                
                # Simplified calculation - in reality, this would involve
                # complex transformations based on joint type and axis
                if 'hip' in joint_name:
                    # Hip joints affect the position in X-Z plane
                    offset_x = math.sin(joint_angle) * 0.05
                    offset_z = math.cos(joint_angle) * 0.05
                elif 'knee' in joint_name:
                    # Knee joints affect the position in Z direction
                    offset_x = 0
                    offset_z = -0.3  # length of thigh
                elif 'ankle' in joint_name:
                    # Ankle joints affect the position in X-Z plane
                    offset_x = math.sin(joint_angle) * 0.02
                    offset_z = math.cos(joint_angle) * 0.02
                else:
                    offset_x = 0
                    offset_z = 0
                
                # Calculate child position (simplified)
                child_pos = (
                    parent_pos[0] + offset_x,
                    parent_pos[1],
                    parent_pos[2] + offset_z
                )
                
                positions[child_link] = child_pos
        
        return positions

    def publish_visualization(self):
        """Publish visualization markers for the robot structure"""
        # Calculate current link positions
        link_positions = self.calculate_link_positions()
        
        # Create marker array
        marker_array = MarkerArray()
        
        # Create markers for each link
        for i, link in enumerate(self.links):
            marker = Marker()
            marker.header.frame_id = "base_link"
            marker.header.stamp = self.get_clock().now().to_msg()
            marker.ns = "robot_model"
            marker.id = i
            marker.type = Marker.CUBE
            marker.action = Marker.ADD
            
            # Set position based on calculated position
            if link['name'] in link_positions:
                pos = link_positions[link['name']]
                marker.pose.position.x = pos[0]
                marker.pose.position.y = pos[1]
                marker.pose.position.z = pos[2]
            else:
                marker.pose.position.x = 0.0
                marker.pose.position.y = 0.0
                marker.pose.position.z = 0.0
            
            marker.pose.orientation.x = 0.0
            marker.pose.orientation.y = 0.0
            marker.pose.orientation.z = 0.0
            marker.pose.orientation.w = 1.0
            
            # Set size based on link definition
            size = link['size']
            marker.scale.x = size[0]
            marker.scale.y = size[1]
            marker.scale.z = size[2]
            
            # Set color based on link type
            if 'torso' in link['name']:
                marker.color.r = 0.8
                marker.color.g = 0.8
                marker.color.b = 0.8
                marker.color.a = 0.8
            elif 'foot' in link['name']:
                marker.color.r = 0.7
                marker.color.g = 0.7
                marker.color.b = 0.7
                marker.color.a = 0.8
            else:  # limbs
                marker.color.r = 0.5
                marker.color.g = 0.5
                marker.color.b = 1.0
                marker.color.a = 0.8
            
            marker_array.markers.append(marker)
        
        # Create markers for joints/connections
        for i, joint in enumerate(self.joints, start=len(self.links)):
            marker = Marker()
            marker.header.frame_id = "base_link"
            marker.header.stamp = self.get_clock().now().to_msg()
            marker.ns = "robot_joints"
            marker.id = i
            marker.type = Marker.LINE_STRIP
            marker.action = Marker.ADD
            
            # Get positions of parent and child links
            parent_name = joint['parent']
            child_name = joint['child']
            
            if parent_name in link_positions and child_name in link_positions:
                parent_pos = link_positions[parent_name]
                child_pos = link_positions[child_name]
                
                # Create line from parent to child
                p1 = Point()
                p1.x, p1.y, p1.z = parent_pos
                p2 = Point()
                p2.x, p2.y, p2.z = child_pos
                
                marker.points = [p1, p2]
                
                marker.scale.x = 0.02  # Line width
                
                # Color based on joint status
                marker.color.r = 1.0
                marker.color.g = 1.0
                marker.color.b = 0.0  # Yellow for active joints
                marker.color.a = 0.8
            
            marker_array.markers.append(marker)
        
        # Publish the markers
        self.marker_pub.publish(marker_array)
        
        # Also publish joint states
        joint_state_msg = JointState()
        joint_state_msg.header.stamp = self.get_clock().now().to_msg()
        joint_state_msg.header.frame_id = 'base_link'
        
        for joint_name in self.joint_positions:
            joint_state_msg.name.append(joint_name)
            joint_state_msg.position.append(self.joint_positions[joint_name])
            joint_state_msg.velocity.append(0.0)  # Simplified
            joint_state_msg.effort.append(0.0)    # Simplified
        
        self.joint_state_pub.publish(joint_state_msg)

    def update_joints(self):
        """Simulate changing joint positions"""
        t = self.get_clock().now().nanoseconds / 1e9  # time in seconds
        
        # Create oscillating joint movements
        for joint_name in self.joint_positions:
            if 'hip' in joint_name:
                self.joint_positions[joint_name] = math.sin(t * 0.5) * 0.2
            elif 'knee' in joint_name:
                self.joint_positions[joint_name] = math.sin(t * 0.5 + 1.0) * 0.3
            elif 'ankle' in joint_name:
                self.joint_positions[joint_name] = math.sin(t * 0.5 + 2.0) * 0.1


def main(args=None):
    rclpy.init(args=args)
    
    node = URDFManipulationDemo()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down URDF Manipulation Demo')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()