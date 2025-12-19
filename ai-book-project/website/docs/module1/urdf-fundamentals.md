---
title: URDF Fundamentals for Humanoid Robots
sidebar_position: 4
---

# URDF Fundamentals for Humanoid Robots

## Learning Objectives

By the end of this section, you will be able to:

- Understand the structure and components of URDF files
- Create URDF models for humanoid robots
- Load and manipulate URDF models in ROS 2
- Visualize humanoid robot models using RViz
- Understand how URDF integrates with ROS 2 control systems

## Introduction to URDF

URDF (Unified Robot Description Format) is an XML-based format used in ROS to describe robots. For humanoid robots, URDF is essential for:

- Defining the physical structure (links) and joints
- Specifying kinematic chains for each limb
- Defining collision and visual properties
- Setting joint limits and dynamics parameters
- Connecting to robot state publishers and controllers

## URDF Structure for Humanoid Robots

A humanoid URDF typically includes:

- A base/root link (usually torso)
- Limbs defined as kinematic chains (arms, legs)
- Joint definitions with appropriate types (revolute, continuous, prismatic)
- Visual and collision properties for each link
- Inertial properties for dynamics simulation

Here's a simplified example of a humanoid torso and one leg:

```xml
<?xml version="1.0"?>
<robot name="simple_humanoid">
  <!-- Materials -->
  <material name="blue">
    <color rgba="0.0 0.0 1.0 1.0"/>
  </material>
  <material name="white">
    <color rgba="1.0 1.0 1.0 1.0"/>
  </material>

  <!-- Torso Link -->
  <link name="torso">
    <visual>
      <geometry>
        <box size="0.3 0.15 0.4"/>
      </geometry>
      <material name="white"/>
    </visual>
    <collision>
      <geometry>
        <box size="0.3 0.15 0.4"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="5.0"/>
      <inertia ixx="0.1" ixy="0.0" ixz="0.0" iyy="0.1" iyz="0.0" izz="0.1"/>
    </inertial>
  </link>

  <!-- Hip Joint and Right Thigh -->
  <joint name="right_hip_joint" type="revolute">
    <parent link="torso"/>
    <child link="right_thigh"/>
    <origin xyz="0.0 -0.1 -0.2" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-1.57" upper="1.57" effort="100.0" velocity="1.0"/>
  </joint>

  <link name="right_thigh">
    <visual>
      <geometry>
        <capsule length="0.3" radius="0.05"/>
      </geometry>
      <material name="blue"/>
    </visual>
    <collision>
      <geometry>
        <capsule length="0.3" radius="0.05"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="2.0"/>
      <inertia ixx="0.05" ixy="0.0" ixz="0.0" iyy="0.05" iyz="0.0" izz="0.01"/>
    </inertial>
  </link>

  <!-- Knee Joint and Right Shin -->
  <joint name="right_knee_joint" type="revolute">
    <parent link="right_thigh"/>
    <child link="right_shin"/>
    <origin xyz="0.0 0.0 -0.3" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="0" upper="2.35" effort="100.0" velocity="1.0"/>
  </joint>

  <link name="right_shin">
    <visual>
      <geometry>
        <capsule length="0.3" radius="0.05"/>
      </geometry>
      <material name="blue"/>
    </visual>
    <collision>
      <geometry>
        <capsule length="0.3" radius="0.05"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="1.5"/>
      <inertia ixx="0.04" ixy="0.0" ixz="0.0" iyy="0.04" iyz="0.0" izz="0.01"/>
    </inertial>
  </link>

  <!-- Ankle Joint and Right Foot -->
  <joint name="right_ankle_joint" type="revolute">
    <parent link="right_shin"/>
    <child link="right_foot"/>
    <origin xyz="0.0 0.0 -0.3" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-0.78" upper="0.78" effort="50.0" velocity="1.0"/>
  </joint>

  <link name="right_foot">
    <visual>
      <geometry>
        <box size="0.2 0.1 0.05"/>
      </geometry>
      <material name="white"/>
    </visual>
    <collision>
      <geometry>
        <box size="0.2 0.1 0.05"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="0.5"/>
      <inertia ixx="0.001" ixy="0.0" ixz="0.0" iyy="0.002" iyz="0.0" izz="0.002"/>
    </inertial>
  </link>
</robot>
```

## Loading and Using URDF in ROS 2

The robot state publisher node is typically responsible for loading the URDF and publishing the static transforms between links. Here's how to work with URDF in ROS 2:

```python
# urdf_loader_demo.py
import rclpy
from rclpy.node import Node
import os
from ament_index_python.packages import get_package_share_directory
from urdf_parser_py.urdf import URDF
from pykdl_utils.kdl_parser import kdl_tree_from_urdf_model
import numpy as np


class URDFLoaderDemo(Node):
    def __init__(self):
        super().__init__('urdf_loader_demo')
        
        # In a real application, you'd typically load URDF from a parameter
        # or from a file using robot_state_publisher
        self.get_logger().info('URDF Loader Demo node initialized')
        
        # If we want to parse URDF directly in Python code (for analysis)
        self.load_and_analyze_urdf()

    def load_and_analyze_urdf(self):
        """This function demonstrates how to load and analyze a URDF in Python"""
        self.get_logger().info('Loading and analyzing URDF...')
        
        # Example URDF as a string (in practice, this would come from a file)
        urdf_string = """
        <?xml version="1.0"?>
        <robot name="simple_humanoid">
          <link name="torso">
            <visual>
              <geometry>
                <box size="0.3 0.15 0.4"/>
              </geometry>
            </visual>
            <inertial>
              <mass value="5.0"/>
              <inertia ixx="0.1" ixy="0.0" ixz="0.0" iyy="0.1" iyz="0.0" izz="0.1"/>
            </inertial>
          </link>
          
          <joint name="right_hip_joint" type="revolute">
            <parent link="torso"/>
            <child link="right_thigh"/>
            <origin xyz="0.0 -0.1 -0.2" rpy="0 0 0"/>
            <axis xyz="0 0 1"/>
            <limit lower="-1.57" upper="1.57" effort="100.0" velocity="1.0"/>
          </joint>
          
          <link name="right_thigh">
            <visual>
              <geometry>
                <capsule length="0.3" radius="0.05"/>
              </geometry>
            </visual>
            <inertial>
              <mass value="2.0"/>
              <inertia ixx="0.05" ixy="0.0" ixz="0.0" iyy="0.05" iyz="0.0" izz="0.01"/>
            </inertial>
          </link>
        </robot>
        """
        
        # Parse the URDF
        try:
            robot = URDF.from_xml_string(urdf_string)
            self.get_logger().info(f'Loaded URDF for robot: {robot.name}')
            self.get_logger().info(f'Number of links: {len(robot.links)}')
            self.get_logger().info(f'Number of joints: {len(robot.joints)}')
            
            # Print link information
            for link in robot.links:
                self.get_logger().info(f'Link: {link.name}')
                
            # Print joint information
            for joint in robot.joints:
                self.get_logger().info(
                    f'Joint: {joint.name}, Type: {joint.type}, '
                    f'Parent: {joint.parent}, Child: {joint.child}'
                )
                
            # Create KDL tree for kinematic analysis (if available)
            try:
                tree = kdl_tree_from_urdf_model(robot)
                self.get_logger().info('Successfully created KDL tree from URDF')
            except Exception as e:
                self.get_logger().warn(f'Could not create KDL tree: {e}')
                
        except Exception as e:
            self.get_logger().error(f'Error parsing URDF: {e}')


def main(args=None):
    rclpy.init(args=args)
    
    node = URDFLoaderDemo()
    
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

## URDF with Joint Limits and Safety

For humanoid robots, safety is paramount. URDF provides a way to specify joint limits that safety systems can enforce:

```python
# joint_limits_demo.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from control_msgs.msg import JointTrajectoryControllerState
import numpy as np


class JointLimitsDemo(Node):
    def __init__(self):
        super().__init__('joint_limits_demo')
        
        # In practice, joint limits would come from URDF
        # Here we define them explicitly
        self.joint_limits = {
            'right_hip_joint': {'min': -1.57, 'max': 1.57},
            'right_knee_joint': {'min': 0.0, 'max': 2.35},
            'right_ankle_joint': {'min': -0.78, 'max': 0.78}
        }
        
        # Subscriber for joint states
        self.state_sub = self.create_subscription(
            JointState,
            'joint_states',
            self.state_callback,
            10
        )
        
        # Publisher for safety alerts
        self.alert_pub = self.create_publisher(
            JointState,  # Using JointState for alert messages
            'joint_limit_alerts',
            10
        )
        
        self.get_logger().info('Joint Limits Demo initialized')

    def state_callback(self, msg):
        """Monitor joint states and check for limit violations"""
        for i, name in enumerate(msg.name):
            if name in self.joint_limits:
                limits = self.joint_limits[name]
                position = msg.position[i]
                
                # Check if position is outside limits
                if position < limits['min'] or position > limits['max']:
                    self.get_logger().error(
                        f'JOINT LIMIT VIOLATION: {name} at {position:.3f}, '
                        f'limits [{limits["min"]:.3f}, {limits["max"]:.3f}]'
                    )
                    
                    # Publish alert
                    alert_msg = JointState()
                    alert_msg.name = [name]
                    alert_msg.position = [position]
                    self.alert_pub.publish(alert_msg)
                else:
                    # Check if close to limits (within 5% of range)
                    range_size = limits['max'] - limits['min']
                    margin = 0.05 * range_size
                    if (position < limits['min'] + margin or 
                        position > limits['max'] - margin):
                        self.get_logger().warn(
                            f'Joint {name} approaching limits: {position:.3f}'
                        )


def main(args=None):
    rclpy.init(args=args)
    
    node = JointLimitsDemo()
    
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

## Working with URDF in Practice

In ROS 2, URDF files are typically loaded using the `robot_state_publisher` node, which:

1. Reads the URDF from a parameter or file
2. Parses the joint transforms from joint state messages
3. Publishes the resulting transforms to TF

Here's a launch file concept showing how this works:

```python
# In practice, this would be a .py launch file
"""
# humanoid_robot.launch.py
from launch import LaunchDescription
from launch.substitutions import Command
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    # Load URDF from file
    urdf_file = os.path.join(
        get_package_share_directory('humanoid_description'),
        'urdf',
        'simple_humanoid.urdf'
    )
    
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[
            {'robot_description': Command(['xacro ', urdf_file])}
        ]
    )
    
    return LaunchDescription([
        robot_state_publisher,
    ])
"""
```

## Visualization with RViz

URDF models can be visualized in RViz by:

1. Ensuring robot_state_publisher is running with your URDF
2. Publishing joint states to the `/joint_states` topic
3. Adding RobotModel display in RViz

## Summary

URDF is fundamental to representing humanoid robots in ROS 2. It defines the physical structure, kinematic properties, and visual appearance of your robot. Properly configured URDF enables:

- Accurate simulation in tools like Gazebo
- Visualization in RViz
- Kinematic analysis using tools like KDL
- Proper robot state publishing to TF

In the next section, we'll continue with Chapter 2 by creating practical examples that combine rclpy and URDF for humanoid robot control.