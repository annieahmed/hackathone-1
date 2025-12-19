---
title: Introduction to Gazebo Simulation & World Building
sidebar_position: 7
---

# Chapter 2: Gazebo Simulation & World Building

## Learning Objectives

By the end of this chapter, you will be able to:

- Set up a Gazebo simulation environment for humanoid robots
- Create and customize Gazebo worlds with complex environments
- Import and configure URDF models in Gazebo for realistic simulation
- Configure physics parameters and sensor properties for humanoid robots
- Build complete simulation scenarios for robot testing and validation

## Overview

This chapter focuses on practical implementation of Gazebo simulation environments specifically designed for humanoid robots. Gazebo is the standard ROS simulation environment and provides realistic physics simulation, sensor emulation, and world building capabilities essential for humanoid robotics development.

We'll cover the entire process of creating sophisticated simulation environments, from basic world setup to complex humanoid robot integration. By the end of this chapter, you'll be able to create complete simulation scenarios that accurately reflect the challenges your humanoid robot will face in the real world.

## Gazebo Fundamentals for Humanoid Robotics

Gazebo provides several key capabilities that make it ideal for humanoid robot simulation:

### Physics Simulation
Gazebo uses state-of-the-art physics engines (ODE, Bullet, Dart) to accurately simulate the complex dynamics of humanoid robots. This includes:
- Multi-body dynamics for interconnected joints
- Realistic collision detection and response
- Ground contact and friction modeling
- Gravity and inertial effects

### Sensor Simulation
For humanoid robots, Gazebo provides simulation of various sensors:
- Cameras and depth sensors for vision-based perception
- IMU sensors for balance and orientation
- Force/torque sensors for touch detection
- Joint position/effort sensors

### ROS Integration
Gazebo has deep integration with ROS through the `gazebo_ros_pkgs` package, allowing:
- Direct communication between simulation and ROS nodes
- Realistic sensor data publishing
- Robot control command subscription
- Plugin architecture for custom functionality

## Setting Up Gazebo for Humanoid Robots

Before building complex worlds, we need to understand the basic setup requirements for humanoid robots in Gazebo.

### Installing and Configuring Gazebo

For humanoid robot simulation, we typically use Gazebo 11+ with ROS Noetic or Gazebo Garden with ROS 2. Here's a basic setup example:

```xml
<!-- Example: Basic Gazebo world for humanoid simulation -->
<?xml version="1.0" ?>
<sdf version="1.7">
  <world name="humanoid_world">
    <!-- Physics engine configuration -->
    <physics type="ode">
      <gravity>0 0 -9.8</gravity>
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1</real_time_factor>
      <real_time_update_rate>1000</real_time_update_rate>
      <ode>
        <solver>
          <type>quick</type>
          <iters>10</iters>
          <sor>1.0</sor>
        </solver>
        <constraints>
          <cfm>0.0</cfm>
          <erp>0.2</erp>
          <contact_max_correcting_vel>100.0</contact_max_correcting_vel>
          <contact_surface_layer>0.001</contact_surface_layer>
        </constraints>
      </ode>
    </physics>

    <!-- Include default ground plane -->
    <include>
      <uri>model://ground_plane</uri>
    </include>

    <!-- Include default lighting -->
    <include>
      <uri>model://sun</uri>
    </include>

    <!-- Your humanoid robot and custom models go here -->
  </world>
</sdf>
```

### Basic World Structure

A Gazebo world file typically includes:

1. **Physics Configuration**: Settings for the physics engine that affect how objects behave
2. **Environment Models**: Ground plane, lighting, and static obstacles
3. **Robot Models**: Your humanoid robot and any other dynamic objects
4. **Plugins**: Additional functionality like ROS interfaces

## Creating Complex Environments

Humanoid robots operate in complex environments, so our simulation worlds need to reflect this reality.

### Indoor Environments

For humanoid robots that operate indoors, we need to create realistic indoor scenarios:

```xml
<!-- Example: Indoor environment for humanoid robot -->
<?xml version="1.0" ?>
<sdf version="1.7">
  <world name="indoor_humanoid_world">
    <physics type="ode">
      <gravity>0 0 -9.8</gravity>
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1</real_time_factor>
      <real_time_update_rate>1000</real_time_update_rate>
    </physics>

    <!-- Add a building with multiple rooms -->
    <model name="office_building">
      <static>true</static>
      <link name="building_link">
        <!-- Main building structure -->
        <collision name="walls_collision">
          <geometry>
            <box>
              <size>10 8 3</size>
            </box>
          </geometry>
        </collision>
        <visual name="walls_visual">
          <geometry>
            <box>
              <size>10 8 3</size>
            </box>
          </geometry>
          <material>
            <ambient>0.7 0.7 0.7 1</ambient>
            <diffuse>0.7 0.7 0.7 1</diffuse>
          </material>
        </visual>

        <!-- Interior walls -->
        <collision name="interior_wall_1">
          <pose>2 0 1.5 0 0 0</pose>
          <geometry>
            <box>
              <size>0.2 4 2</size>
            </box>
          </geometry>
        </collision>
        <visual name="interior_wall_1_visual">
          <pose>2 0 1.5 0 0 0</pose>
          <geometry>
            <box>
              <size>0.2 4 2</size>
            </box>
          </geometry>
        </visual>
      </link>
    </model>

    <!-- Add furniture that the humanoid might interact with -->
    <model name="table">
      <pose>3 1 0 0 0 0</pose>
      <link name="table_top">
        <collision name="top_collision">
          <geometry>
            <box>
              <size>1.5 0.8 0.05</size>
            </box>
          </geometry>
        </collision>
        <visual name="top_visual">
          <geometry>
            <box>
              <size>1.5 0.8 0.05</size>
            </box>
          </geometry>
          <material>
            <ambient>0.8 0.6 0.4 1</ambient>
            <diffuse>0.8 0.6 0.4 1</diffuse>
          </material>
        </visual>
      </link>
      <link name="leg1">
        <pose>0.6 0.3 -0.375 0 0 0</pose>
        <collision name="leg1_collision">
          <geometry>
            <cylinder>
              <radius>0.05</radius>
              <length>0.75</length>
            </cylinder>
          </geometry>
        </collision>
      </link>
    </model>

    <!-- Lighting -->
    <include>
      <uri>model://sun</uri>
    </include>
  </world>
</sdf>
```

### Outdoor Environments

For humanoid robots that operate outdoors, we need to model terrain and outdoor obstacles:

```xml
<!-- Example: Outdoor environment with terrain variations -->
<?xml version="1.0" ?>
<sdf version="1.7">
  <world name="outdoor_humanoid_world">
    <physics type="ode">
      <gravity>0 0 -9.8</gravity>
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1</real_time_factor>
      <real_time_update_rate>1000</real_time_update_rate>
    </physics>

    <!-- Add uneven terrain -->
    <model name="terrain">
      <static>true</static>
      <link name="terrain_link">
        <collision name="terrain_collision">
          <geometry>
            <heightmap>
              <uri>model://terrain_heights.png</uri>
              <size>100 100 20</size>
            </heightmap>
          </geometry>
        </collision>
        <visual name="terrain_visual">
          <geometry>
            <heightmap>
              <uri>model://terrain_texture.png</uri>
              <size>100 100 20</size>
            </heightmap>
          </geometry>
        </visual>
      </link>
    </model>

    <!-- Add obstacles with different properties -->
    <model name="rock_large">
      <pose>10 5 0 0 0 0</pose>
      <static>true</static>
      <link name="rock_link">
        <collision name="rock_collision">
          <geometry>
            <mesh>
              <uri>model://rock.dae</uri>
            </mesh>
          </geometry>
        </collision>
        <visual name="rock_visual">
          <geometry>
            <mesh>
              <uri>model://rock.dae</uri>
            </mesh>
          </geometry>
        </visual>
      </link>
    </model>

    <include>
      <uri>model://sun</uri>
    </include>
  </world>
</sdf>
```

## Importing and Configuring URDF Models

One of Gazebo's key features is the ability to directly import URDF models of your humanoid robot:

### Basic URDF to Gazebo Integration

```xml
<!-- Example: URDF model integrated with Gazebo-specific elements -->
<?xml version="1.0" ?>
<robot name="simple_humanoid" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <!-- Include Gazebo-specific extensions -->
  <gazebo>
    <plugin name="gazebo_ros_control" filename="libgazebo_ros_control.so">
      <robotNamespace>/simple_humanoid</robotNamespace>
    </plugin>
  </gazebo>

  <!-- Define materials -->
  <material name="blue">
    <color rgba="0.0 0.0 0.8 1.0"/>
  </material>
  <material name="white">
    <color rgba="1.0 1.0 1.0 1.0"/>
  </material>

  <!-- Base link -->
  <link name="base_link">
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
      <inertia 
        ixx="0.1" ixy="0.0" ixz="0.0" 
        iyy="0.1" iyz="0.0" 
        izz="0.1"/>
    </inertial>
  </link>

  <!-- Right leg -->
  <joint name="right_hip_joint" type="revolute">
    <parent link="base_link"/>
    <child link="right_thigh"/>
    <origin xyz="0.0 -0.1 -0.2" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-1.57" upper="1.57" effort="100.0" velocity="1.0"/>
    <dynamics damping="1.0" friction="0.0"/>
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
      <inertia 
        ixx="0.05" ixy="0.0" ixz="0.0" 
        iyy="0.05" iyz="0.0" 
        izz="0.01"/>
    </inertial>
  </link>

  <!-- Gazebo-specific extensions for the link -->
  <gazebo reference="right_thigh">
    <material>Gazebo/Blue</material>
    <mu1>0.8</mu1>
    <mu2>0.8</mu2>
    <kp>1000000.0</kp>
    <kd>100.0</kd>
  </gazebo>

  <!-- Continue for other joints and links -->
</robot>
```

### Sensor Integration

Adding sensors to your humanoid robot model for Gazebo simulation:

```xml
<!-- Example: Adding sensors to a humanoid model -->
<link name="head">
  <visual>
    <geometry>
      <sphere radius="0.1"/>
    </geometry>
    <material name="white"/>
  </visual>
  <collision>
    <geometry>
      <sphere radius="0.1"/>
    </geometry>
  </collision>
  <inertial>
    <mass value="2.0"/>
    <inertia ixx="0.004" ixy="0.0" ixz="0.0" iyy="0.004" iyz="0.0" izz="0.004"/>
  </inertial>
</link>

<!-- RGBD camera in the head -->
<gazebo reference="head">
  <sensor type="depth" name="rgbd_camera">
    <always_on>true</always_on>
    <update_rate>10</update_rate>
    <camera name="head_camera">
      <horizontal_fov>1.047</horizontal_fov>
      <image>
        <format>R8G8B8</format>
        <width>640</width>
        <height>480</height>
      </image>
      <clip>
        <near>0.1</near>
        <far>10</far>
      </clip>
    </camera>
    <plugin name="camera_controller" filename="libgazebo_ros_openni_kinect.so">
      <alwaysOn>true</alwaysOn>
      <updateRate>10.0</updateRate>
      <cameraName>simple_humanoid/rgbd_camera</cameraName>
      <imageTopicName>rgb/image_raw</imageTopicName>
      <depthImageTopicName>depth/image_raw</depthImageTopicName>
      <pointCloudTopicName>depth/points</pointCloudTopicName>
      <cameraInfoTopicName>rgb/camera_info</cameraInfoTopicName>
      <depthImageCameraInfoTopicName>depth/camera_info</depthImageCameraInfoTopicName>
      <frameName>head_camera_optical_frame</frameName>
      <baseline>0.1</baseline>
      <distortion_k1>0.0</distortion_k1>
      <distortion_k2>0.0</distortion_k2>
      <distortion_k3>0.0</distortion_k3>
      <distortion_t1>0.0</distortion_t1>
      <distortion_t2>0.0</distortion_t2>
      <pointCloudCutoff>0.5</pointCloudCutoff>
      <pointCloudCutoffMax>3.0</pointCloudCutoffMax>
    </plugin>
  </sensor>
</gazebo>

<!-- IMU sensor -->
<gazebo reference="torso">
  <sensor type="imu" name="torso_imu">
    <always_on>true</always_on>
    <update_rate>100</update_rate>
    <imu>
      <angular_velocity>
        <x>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.001</stddev>
          </noise>
        </x>
        <y>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.001</stddev>
          </noise>
        </y>
        <z>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.001</stddev>
          </noise>
        </z>
      </angular_velocity>
      <linear_acceleration>
        <x>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.017</stddev>
          </noise>
        </x>
        <y>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.017</stddev>
          </noise>
        </y>
        <z>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.017</stddev>
          </noise>
        </z>
      </linear_acceleration>
    </imu>
    <plugin name="imu_plugin" filename="libgazebo_ros_imu.so">
      <alwaysOn>true</alwaysOn>
      <bodyName>torso</bodyName>
      <topicName>simple_humanoid/imu/data</topicName>
      <serviceName>simple_humanoid/imu/service</serviceName>
      <gaussianNoise>0.0</gaussianNoise>
      <updateRate>100.0</updateRate>
    </plugin>
  </sensor>
</gazebo>
```

## Controller Integration

For your humanoid robot to be properly simulated in Gazebo, you need appropriate controllers:

```xml
<!-- Example: Controller configuration -->
<?xml version="1.0"?>
<robot xmlns:xacro="http://www.ros.org/wiki/xacro">
  <gazebo>
    <plugin name="gazebo_ros_control" filename="libgazebo_ros_control.so">
      <robotNamespace>/simple_humanoid</robotNamespace>
      <robotSimType>gazebo_ros_control/DefaultRobotHWSim</robotSimType>
    </plugin>
  </gazebo>

  <!-- Transmission elements for ROS control -->
  <transmission name="right_hip_trans">
    <type>transmission_interface/SimpleTransmission</type>
    <joint name="right_hip_joint">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
    </joint>
    <actuator name="right_hip_motor">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
      <mechanicalReduction>1</mechanicalReduction>
    </actuator>
  </transmission>

  <transmission name="right_knee_trans">
    <type>transmission_interface/SimpleTransmission</type>
    <joint name="right_knee_joint">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
    </joint>
    <actuator name="right_knee_motor">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
      <mechanicalReduction>1</mechanicalReduction>
    </actuator>
  </transmission>

  <!-- Add transmissions for other joints -->
</robot>
```

## Launch Files for Simulation

To properly load your world and robot in Gazebo, you typically use ROS launch files:

```xml
<!-- Example: Launch file for humanoid simulation -->
<?xml version="1.0"?>
<launch>
  <!-- These are the arguments you can pass to this launch file -->
  <arg name="world" default="worlds/empty.world"/>
  <arg name="paused" default="false"/>
  <arg name="use_sim_time" default="true"/>
  <arg name="gui" default="true"/>
  <arg name="headless" default="false"/>
  <arg name="debug" default="false"/>

  <!-- Start Gazebo with the specified world -->
  <include file="$(find gazebo_ros)/launch/empty_world.launch">
    <arg name="world_name" value="$(arg world)"/>
    <arg name="paused" value="$(arg paused)"/>
    <arg name="use_sim_time" value="$(arg use_sim_time)"/>
    <arg name="gui" value="$(arg gui)"/>
    <arg name="headless" value="$(arg headless)"/>
    <arg name="debug" value="$(arg debug)"/>
  </include>

  <!-- Load the URDF into the parameter server -->
  <param name="robot_description" command="$(find xacro)/xacro --inorder '$(find simple_humanoid_description)/urdf/simple_humanoid.xacro'" />

  <!-- Spawn the robot in Gazebo -->
  <node name="spawn_urdf" pkg="gazebo_ros" type="spawn_model" 
        args="-param robot_description -urdf -model simple_humanoid -x 0 -y 0 -z 0.5" />

  <!-- Load joint controller configurations from YAML file -->
  <rosparam file="$(find simple_humanoid_control)/config/simple_humanoid_control.yaml" command="load"/>

  <!-- Load the standard joint controller -->
  <node name="simple_humanoid_controller_spawner" pkg="controller_manager" type="spawner" 
        args="joint_state_controller 
              right_leg_controller 
              left_leg_controller 
              torso_controller" 
        respawn="false" output="screen"/>
</launch>
```

## Summary

This section introduced the fundamental concepts of Gazebo simulation for humanoid robots. We covered the basic structure of Gazebo worlds, how to create complex environments, and how to properly integrate URDF models with Gazebo-specific configurations.

In the next sections, we'll dive deeper into creating complete simulation scenarios, configuring physics parameters for realistic humanoid movement, and building sophisticated testing environments for humanoid robots.