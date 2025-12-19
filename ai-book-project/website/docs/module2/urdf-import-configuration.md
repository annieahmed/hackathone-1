---
title: URDF Import and Configuration in Gazebo
sidebar_position: 9
---

# URDF Import and Configuration in Gazebo

## Learning Objectives

By the end of this section, you will be able to:

- Import URDF models into Gazebo for physics simulation
- Configure Gazebo-specific elements for humanoid robots
- Set up sensors and actuators in the simulation environment
- Optimize URDF models for realistic simulation
- Troubleshoot common URDF-to-Gazebo integration issues

## Understanding URDF-Gazebo Integration

URDF (Unified Robot Description Format) is the standard format for describing robot models in ROS, and Gazebo can directly import URDF files to create physics simulations. However, to fully leverage Gazebo's capabilities, additional Gazebo-specific tags must be added to the URDF.

The integration works as follows:
1. Gazebo reads the URDF model and creates visual and collision geometries
2. Physics properties from URDF (mass, inertia) are used for dynamics simulation
3. Gazebo-specific extensions add simulation-specific behaviors, sensors, and plugins
4. ROS integration allows control and data exchange between the simulation and ROS nodes

## Basic URDF to Gazebo Process

### Standard URDF Structure

First, let's understand the basic URDF structure with Gazebo integration:

```xml
<?xml version="1.0"?>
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
  <material name="red">
    <color rgba="0.8 0.0 0.0 1.0"/>
  </material>

  <!-- Base link of the robot -->
  <link name="base_link">
    <visual>
      <origin xyz="0 0 0.2" rpy="0 0 0"/>
      <geometry>
        <box size="0.3 0.15 0.4"/>
      </geometry>
      <material name="white"/>
    </visual>
    <collision>
      <origin xyz="0 0 0.2" rpy="0 0 0"/>
      <geometry>
        <box size="0.3 0.15 0.4"/>
      </geometry>
    </collision>
    <inertial>
      <origin xyz="0 0 0.2" rpy="0 0 0"/>
      <mass value="5.0"/>
      <inertia 
        ixx="0.1" ixy="0.0" ixz="0.0" 
        iyy="0.1" iyz="0.0" 
        izz="0.1"/>
    </inertial>
  </link>

  <!-- Hip joint and right thigh -->
  <joint name="right_hip_joint" type="revolute">
    <parent link="base_link"/>
    <child link="right_thigh"/>
    <origin xyz="0.0 -0.1 0.0" rpy="0 0 0"/>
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

  <!-- Knee joint and right shin -->
  <joint name="right_knee_joint" type="revolute">
    <parent link="right_thigh"/>
    <child link="right_shin"/>
    <origin xyz="0.0 0.0 -0.35" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="0" upper="2.35" effort="100.0" velocity="1.0"/>
    <dynamics damping="1.0" friction="0.0"/>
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
      <inertia 
        ixx="0.04" ixy="0.0" ixz="0.0" 
        iyy="0.04" iyz="0.0" 
        izz="0.01"/>
    </inertial>
  </link>

  <!-- Ankle joint and right foot -->
  <joint name="right_ankle_joint" type="revolute">
    <parent link="right_shin"/>
    <child link="right_foot"/>
    <origin xyz="0.0 0.0 -0.35" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-0.78" upper="0.78" effort="50.0" velocity="1.0"/>
    <dynamics damping="0.5" friction="0.0"/>
  </joint>

  <link name="right_foot">
    <visual>
      <geometry>
        <box size="0.2 0.1 0.05"/>
      </geometry>
      <material name="red"/>
    </visual>
    <collision>
      <geometry>
        <box size="0.2 0.1 0.05"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="0.5"/>
      <inertia 
        ixx="0.001" ixy="0.0" ixz="0.0" 
        iyy="0.002" iyz="0.0" 
        izz="0.002"/>
    </inertial>
  </link>

  <!-- Continue with left leg and other body parts -->
</robot>
```

## Gazebo-Specific Extensions

### Physics Properties Configuration

To optimize the model for Gazebo simulation, add Gazebo-specific physics properties:

```xml
<!-- Gazebo-specific physics properties for the right thigh link -->
<gazebo reference="right_thigh">
  <material>Gazebo/Blue</material>
  <mu1>0.8</mu1>  <!-- Friction coefficient 1 -->
  <mu2>0.8</mu2>  <!-- Friction coefficient 2 -->
  <kp>1000000.0</kp>  <!-- Contact stiffness -->
  <kd>100.0</kd>     <!-- Contact damping -->
  <fdir1>0 0 1</fdir1>  <!-- Friction direction -->
  <maxVel>100.0</maxVel>  <!-- Maximum contact velocity -->
  <minDepth>0.001</minDepth>  <!-- Minimum contact depth -->
  
  <!-- These parameters affect how the link behaves in collisions -->
</gazebo>

<!-- For the foot link, which has ground contact -->
<gazebo reference="right_foot">
  <material>Gazebo/Red</material>
  <mu1>0.9</mu1>  <!-- Higher friction for feet for better grip -->
  <mu2>0.9</mu2>
  <kp>1000000.0</kp>
  <kd>100.0</kd>
  <fdir1>0 0 1</fdir1>
  <maxVel>10.0</maxVel>  <!-- Lower for feet to prevent sliding -->
  <minDepth>0.001</minDepth>
  
  <!-- Add contact sensor for foot-ground detection -->
  <sensor name="right_foot_contact" type="contact">
    <always_on>true</always_on>
    <update_rate>100</update_rate>
    <contact>
      <collision>right_foot_collision</collision>
    </contact>
  </sensor>
</gazebo>
```

### Sensor Integration

Adding sensors to your humanoid model for simulation:

```xml
<!-- Inertial Measurement Unit in the torso -->
<gazebo reference="base_link">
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
      <bodyName>base_link</bodyName>
      <topicName>/simple_humanoid/imu/data</topicName>
      <serviceName>/simple_humanoid/imu/service</serviceName>
      <gaussianNoise>0.0</gaussianNoise>
      <updateRate>100.0</updateRate>
    </plugin>
  </sensor>
</gazebo>

<!-- Camera in the head -->
<gazebo reference="head_link">
  <sensor type="camera" name="head_camera">
    <always_on>true</always_on>
    <update_rate>30</update_rate>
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
    <plugin name="camera_controller" filename="libgazebo_ros_camera.so">
      <alwaysOn>true</alwaysOn>
      <updateRate>30.0</updateRate>
      <cameraName>simple_humanoid/head_camera</cameraName>
      <imageTopicName>image_raw</imageTopicName>
      <cameraInfoTopicName>camera_info</cameraInfoTopicName>
      <frameName>head_camera_optical_frame</frameName>
      <hackBaseline>0.07</hackBaseline>
      <distortion_k1>0.0</distortion_k1>
      <distortion_k2>0.0</distortion_k2>
      <distortion_k3>0.0</distortion_k3>
      <distortion_t1>0.0</distortion_t1>
      <distortion_t2>0.0</distortion_t2>
    </plugin>
  </sensor>
</gazebo>

<!-- Force/Torque sensor in the foot -->
<gazebo reference="right_foot">
  <sensor type="force_torque" name="right_foot_ft_sensor">
    <always_on>true</always_on>
    <update_rate>100</update_rate>
    <force_torque>
      <frame>child</frame>
      <measure_direction>child_to_parent</measure_direction>
    </force_torque>
    <plugin name="ft_sensor_plugin" filename="libgazebo_ros_ft_sensor.so">
      <updateRate>100.0</updateRate>
      <topicName>/simple_humanoid/right_foot/ft_sensor</topicName>
      <bodyName>right_foot</bodyName>
    </plugin>
  </sensor>
</gazebo>
```

## Controller Integration

To make your humanoid robot controllable in Gazebo, you need to set up ROS controllers:

### Transmission Elements

```xml
<!-- Add transmission elements to connect joints to ROS controllers -->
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

<transmission name="right_ankle_trans">
  <type>transmission_interface/SimpleTransmission</type>
  <joint name="right_ankle_joint">
    <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
  </joint>
  <actuator name="right_ankle_motor">
    <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
    <mechanicalReduction>1</mechanicalReduction>
  </actuator>
</transmission>

<!-- Add transmissions for other joints -->
```

### Gazebo Plugin for Control

```xml
<!-- Add the gazebo_ros_control plugin -->
<gazebo>
  <plugin name="gazebo_ros_control" filename="libgazebo_ros_control.so">
    <robotNamespace>/simple_humanoid</robotNamespace>
    <controlPeriod>0.001</controlPeriod>  <!-- Match physics update rate -->
    <robotSimType>gazebo_ros_control/DefaultRobotHWSim</robotSimType>
  </plugin>
</gazebo>
```

## Complete Example: Humanoid with Sensors and Control

```xml
<?xml version="1.0"?>
<robot name="full_humanoid" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <!-- Gazebo control plugin -->
  <gazebo>
    <plugin name="gazebo_ros_control" filename="libgazebo_ros_control.so">
      <robotNamespace>/full_humanoid</robotNamespace>
      <controlPeriod>0.001</controlPeriod>
      <robotSimType>gazebo_ros_control/DefaultRobotHWSim</robotSimType>
    </plugin>
  </gazebo>

  <!-- Materials -->
  <material name="blue">
    <color rgba="0.0 0.0 0.8 1.0"/>
  </material>
  <material name="white">
    <color rgba="1.0 1.0 1.0 1.0"/>
  </material>
  <material name="red">
    <color rgba="0.8 0.0 0.0 1.0"/>
  </material>

  <!-- Base link (torso) -->
  <link name="torso">
    <visual>
      <origin xyz="0 0 0.25" rpy="0 0 0"/>
      <geometry>
        <box size="0.3 0.2 0.5"/>
      </geometry>
      <material name="white"/>
    </visual>
    <collision>
      <origin xyz="0 0 0.25" rpy="0 0 0"/>
      <geometry>
        <box size="0.3 0.2 0.5"/>
      </geometry>
    </collision>
    <inertial>
      <origin xyz="0 0 0.25" rpy="0 0 0"/>
      <mass value="20.0"/>
      <inertia 
        ixx="1.0" ixy="0.0" ixz="0.0" 
        iyy="1.0" iyz="0.0" 
        izz="1.0"/>
    </inertial>
  </link>

  <!-- Head -->
  <joint name="neck_joint" type="revolute">
    <parent link="torso"/>
    <child link="head"/>
    <origin xyz="0 0 0.5" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-0.5" upper="0.5" effort="10.0" velocity="1.0"/>
    <dynamics damping="0.5" friction="0.0"/>
  </joint>

  <link name="head">
    <visual>
      <geometry>
        <sphere radius="0.1"/>
      </geometry>
      <material name="blue"/>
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

  <!-- Right arm -->
  <joint name="right_shoulder_joint" type="revolute">
    <parent link="torso"/>
    <child link="right_upper_arm"/>
    <origin xyz="0.2 0.1 0.3" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-1.57" upper="1.57" effort="50.0" velocity="1.0"/>
    <dynamics damping="0.5" friction="0.0"/>
  </joint>

  <link name="right_upper_arm">
    <visual>
      <geometry>
        <capsule length="0.3" radius="0.04"/>
      </geometry>
      <material name="red"/>
    </visual>
    <collision>
      <geometry>
        <capsule length="0.3" radius="0.04"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="1.5"/>
      <inertia ixx="0.01" ixy="0.0" ixz="0.0" iyy="0.01" iyz="0.0" izz="0.001"/>
    </inertial>
  </link>

  <!-- Right forearm -->
  <joint name="right_elbow_joint" type="revolute">
    <parent link="right_upper_arm"/>
    <child link="right_forearm"/>
    <origin xyz="0 0 -0.3" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-2.0" upper="0.0" effort="30.0" velocity="1.0"/>
    <dynamics damping="0.3" friction="0.0"/>
  </joint>

  <link name="right_forearm">
    <visual>
      <geometry>
        <capsule length="0.25" radius="0.03"/>
      </geometry>
      <material name="red"/>
    </visual>
    <collision>
      <geometry>
        <capsule length="0.25" radius="0.03"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="1.0"/>
      <inertia ixx="0.005" ixy="0.0" ixz="0.0" iyy="0.005" iyz="0.0" izz="0.0005"/>
    </inertial>
  </link>

  <!-- Right hand -->
  <joint name="right_wrist_joint" type="revolute">
    <parent link="right_forearm"/>
    <child link="right_hand"/>
    <origin xyz="0 0 -0.25" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-0.5" upper="0.5" effort="10.0" velocity="0.5"/>
    <dynamics damping="0.1" friction="0.0"/>
  </joint>

  <link name="right_hand">
    <visual>
      <geometry>
        <box size="0.1 0.08 0.1"/>
      </geometry>
      <material name="blue"/>
    </visual>
    <collision>
      <geometry>
        <box size="0.1 0.08 0.1"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="0.3"/>
      <inertia ixx="0.0001" ixy="0.0" ixz="0.0" iyy="0.0001" iyz="0.0" izz="0.0001"/>
    </inertial>
  </link>

  <!-- Add right leg joints and links (similar to left leg) -->
  <joint name="right_hip_joint" type="revolute">
    <parent link="torso"/>
    <child link="right_thigh"/>
    <origin xyz="0.0 -0.1 0.0" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-1.57" upper="1.57" effort="100.0" velocity="1.0"/>
    <dynamics damping="1.0" friction="0.0"/>
  </joint>

  <link name="right_thigh">
    <visual>
      <geometry>
        <capsule length="0.4" radius="0.06"/>
      </geometry>
      <material name="blue"/>
    </visual>
    <collision>
      <geometry>
        <capsule length="0.4" radius="0.06"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="3.0"/>
      <inertia 
        ixx="0.06" ixy="0.0" ixz="0.0" 
        iyy="0.06" iyz="0.0" 
        izz="0.01"/>
    </inertial>
  </link>

  <joint name="right_knee_joint" type="revolute">
    <parent link="right_thigh"/>
    <child link="right_shin"/>
    <origin xyz="0.0 0.0 -0.4" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="0" upper="2.35" effort="100.0" velocity="1.0"/>
    <dynamics damping="1.0" friction="0.0"/>
  </joint>

  <link name="right_shin">
    <visual>
      <geometry>
        <capsule length="0.4" radius="0.05"/>
      </geometry>
      <material name="blue"/>
    </visual>
    <collision>
      <geometry>
        <capsule length="0.4" radius="0.05"/>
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

  <joint name="right_ankle_joint" type="revolute">
    <parent link="right_shin"/>
    <child link="right_foot"/>
    <origin xyz="0.0 0.0 -0.4" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-0.78" upper="0.78" effort="50.0" velocity="1.0"/>
    <dynamics damping="0.5" friction="0.0"/>
  </joint>

  <link name="right_foot">
    <visual>
      <geometry>
        <box size="0.25 0.12 0.06"/>
      </geometry>
      <material name="red"/>
    </visual>
    <collision>
      <geometry>
        <box size="0.25 0.12 0.06"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="0.8"/>
      <inertia 
        ixx="0.002" ixy="0.0" ixz="0.0" 
        iyy="0.004" iyz="0.0" 
        izz="0.004"/>
    </inertial>
  </link>

  <!-- Left leg (similar to right leg but mirrored) -->
  <joint name="left_hip_joint" type="revolute">
    <parent link="torso"/>
    <child link="left_thigh"/>
    <origin xyz="0.0 0.1 0.0" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-1.57" upper="1.57" effort="100.0" velocity="1.0"/>
    <dynamics damping="1.0" friction="0.0"/>
  </joint>

  <link name="left_thigh">
    <visual>
      <geometry>
        <capsule length="0.4" radius="0.06"/>
      </geometry>
      <material name="blue"/>
    </visual>
    <collision>
      <geometry>
        <capsule length="0.4" radius="0.06"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="3.0"/>
      <inertia 
        ixx="0.06" ixy="0.0" ixz="0.0" 
        iyy="0.06" iyz="0.0" 
        izz="0.01"/>
    </inertial>
  </link>

  <joint name="left_knee_joint" type="revolute">
    <parent link="left_thigh"/>
    <child link="left_shin"/>
    <origin xyz="0.0 0.0 -0.4" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="0" upper="2.35" effort="100.0" velocity="1.0"/>
    <dynamics damping="1.0" friction="0.0"/>
  </joint>

  <link name="left_shin">
    <visual>
      <geometry>
        <capsule length="0.4" radius="0.05"/>
      </geometry>
      <material name="blue"/>
    </visual>
    <collision>
      <geometry>
        <capsule length="0.4" radius="0.05"/>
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

  <joint name="left_ankle_joint" type="revolute">
    <parent link="left_shin"/>
    <child link="left_foot"/>
    <origin xyz="0.0 0.0 -0.4" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-0.78" upper="0.78" effort="50.0" velocity="1.0"/>
    <dynamics damping="0.5" friction="0.0"/>
  </joint>

  <link name="left_foot">
    <visual>
      <geometry>
        <box size="0.25 0.12 0.06"/>
      </geometry>
      <material name="red"/>
    </visual>
    <collision>
      <geometry>
        <box size="0.25 0.12 0.06"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="0.8"/>
      <inertia 
        ixx="0.002" ixy="0.0" ixz="0.0" 
        iyy="0.004" iyz="0.0" 
        izz="0.004"/>
    </inertial>
  </link>

  <!-- Gazebo-specific configurations -->
  <gazebo reference="torso">
    <material>Gazebo/White</material>
    <mu1>0.8</mu1>
    <mu2>0.8</mu2>
  </gazebo>

  <gazebo reference="head">
    <material>Gazebo/Blue</material>
    <mu1>0.8</mu1>
    <mu2>0.8</mu2>
  </gazebo>

  <gazebo reference="right_thigh">
    <material>Gazebo/Blue</material>
    <mu1>0.8</mu1>
    <mu2>0.8</mu2>
  </gazebo>

  <gazebo reference="right_shin">
    <material>Gazebo/Blue</material>
    <mu1>0.8</mu1>
    <mu2>0.8</mu2>
  </gazebo>

  <gazebo reference="right_foot">
    <material>Gazebo/Red</material>
    <mu1>0.9</mu1>  <!-- Higher friction for feet -->
    <mu2>0.9</mu2>
    <!-- Add contact sensor to detect ground contact -->
    <sensor name="right_foot_contact" type="contact">
      <always_on>true</always_on>
      <update_rate>100</update_rate>
      <contact>
        <collision>right_foot_collision</collision>
      </contact>
    </sensor>
  </gazebo>

  <gazebo reference="left_foot">
    <material>Gazebo/Red</material>
    <mu1>0.9</mu1>  <!-- Higher friction for feet -->
    <mu2>0.9</mu2>
    <!-- Add contact sensor to detect ground contact -->
    <sensor name="left_foot_contact" type="contact">
      <always_on>true</always_on>
      <update_rate>100</update_rate>
      <contact>
        <collision>left_foot_collision</collision>
      </contact>
    </sensor>
  </gazebo>

  <!-- Add IMU to torso -->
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
        <topicName>/full_humanoid/imu/data</topicName>
        <serviceName>/full_humanoid/imu/service</serviceName>
        <gaussianNoise>0.0</gaussianNoise>
        <updateRate>100.0</updateRate>
      </plugin>
    </sensor>
  </gazebo>

  <!-- Add camera to head -->
  <gazebo reference="head">
    <sensor type="camera" name="head_camera">
      <always_on>true</always_on>
      <update_rate>30</update_rate>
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
      <plugin name="camera_controller" filename="libgazebo_ros_camera.so">
        <alwaysOn>true</alwaysOn>
        <updateRate>30.0</updateRate>
        <cameraName>full_humanoid/head_camera</cameraName>
        <imageTopicName>image_raw</imageTopicName>
        <cameraInfoTopicName>camera_info</cameraInfoTopicName>
        <frameName>head_camera_optical_frame</frameName>
        <hackBaseline>0.07</hackBaseline>
        <distortion_k1>0.0</distortion_k1>
        <distortion_k2>0.0</distortion_k2>
        <distortion_k3>0.0</distortion_k3>
        <distortion_t1>0.0</distortion_t1>
        <distortion_t2>0.0</distortion_t2>
      </plugin>
    </sensor>
  </gazebo>

  <!-- Transmissions for all joints -->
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

  <transmission name="right_ankle_trans">
    <type>transmission_interface/SimpleTransmission</type>
    <joint name="right_ankle_joint">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
    </joint>
    <actuator name="right_ankle_motor">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
      <mechanicalReduction>1</mechanicalReduction>
    </actuator>
  </transmission>

  <transmission name="left_hip_trans">
    <type>transmission_interface/SimpleTransmission</type>
    <joint name="left_hip_joint">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
    </joint>
    <actuator name="left_hip_motor">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
      <mechanicalReduction>1</mechanicalReduction>
    </actuator>
  </transmission>

  <transmission name="left_knee_trans">
    <type>transmission_interface/SimpleTransmission</type>
    <joint name="left_knee_joint">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
    </joint>
    <actuator name="left_knee_motor">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
      <mechanicalReduction>1</mechanicalReduction>
    </actuator>
  </transmission>

  <transmission name="left_ankle_trans">
    <type>transmission_interface/SimpleTransmission</type>
    <joint name="left_ankle_joint">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
    </joint>
    <actuator name="left_ankle_motor">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
      <mechanicalReduction>1</mechanicalReduction>
    </actuator>
  </transmission>

  <transmission name="right_shoulder_trans">
    <type>transmission_interface/SimpleTransmission</type>
    <joint name="right_shoulder_joint">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
    </joint>
    <actuator name="right_shoulder_motor">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
      <mechanicalReduction>1</mechanicalReduction>
    </actuator>
  </transmission>

  <transmission name="right_elbow_trans">
    <type>transmission_interface/SimpleTransmission</type>
    <joint name="right_elbow_joint">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
    </joint>
    <actuator name="right_elbow_motor">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
      <mechanicalReduction>1</mechanicalReduction>
    </actuator>
  </transmission>

  <transmission name="right_wrist_trans">
    <type>transmission_interface/SimpleTransmission</type>
    <joint name="right_wrist_joint">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
    </joint>
    <actuator name="right_wrist_motor">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
      <mechanicalReduction>1</mechanicalReduction>
    </actuator>
  </transmission>

  <transmission name="neck_trans">
    <type>transmission_interface/SimpleTransmission</type>
    <joint name="neck_joint">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
    </joint>
    <actuator name="neck_motor">
      <hardwareInterface>hardware_interface/PositionJointInterface</hardwareInterface>
      <mechanicalReduction>1</mechanicalReduction>
    </actuator>
  </transmission>
</robot>
```

## Optimization for Simulation

### Simplified Collision Geometries

For better simulation performance, use simplified collision geometries:

```xml
<!-- Use simplified collision models for better performance -->
<gazebo reference="torso">
  <!-- Instead of a complex mesh, use a simple box for collisions -->
  <collision>
    <geometry>
      <box>
        <size>0.3 0.2 0.5</size>
      </box>
    </geometry>
  </collision>
  
  <!-- Keep detailed visual geometry -->
  <visual>
    <geometry>
      <box>
        <size>0.3 0.2 0.5</size>
      </box>
    </geometry>
  </visual>
</gazebo>
```

### Physics Parameter Tuning

Fine-tune physics parameters for stable simulation:

```xml
<!-- Properly configured inertial parameters are critical -->
<link name="improved_link">
  <inertial>
    <!-- Mass should be realistic -->
    <mass value="2.0"/>
    <!-- Inertia values should be physically plausible -->
    <!-- For a cylinder: Ixx=Iyy=1/12*m*(3*r² + h²), Izz=1/2*m*r² -->
    <inertia 
      ixx="0.05" ixy="0.0" ixz="0.0" 
      iyy="0.05" iyz="0.0" 
      izz="0.01"/>
  </inertial>
</link>

<!-- Proper damping values prevent oscillation -->
<joint name="improved_joint" type="revolute">
  <parent link="parent_link"/>
  <child link="child_link"/>
  <origin xyz="0 0 -0.35" rpy="0 0 0"/>
  <axis xyz="0 1 0"/>
  <limit lower="0" upper="2.35" effort="100.0" velocity="1.0"/>
  <!-- Proper damping prevents oscillations -->
  <dynamics damping="2.0" friction="0.5"/>
</joint>
```

## Troubleshooting Common Issues

### Inertial Issues

Common problems and solutions:

```xml
<!-- PROBLEM: Robot tips over or behaves erratically -->
<!-- SOLUTION: Check inertial parameters -->
<link name="problematic_link">
  <inertial>
    <mass value="0.001"/>  <!-- Too small! Causes instability -->
    <inertia ixx="0.0001" ixy="0" ixz="0" iyy="0.0001" iyz="0" izz="0.0001"/>
  </inertial>
</link>

<!-- CORRECTED: Realistic mass and properly computed inertia -->
<link name="stable_link">
  <inertial>
    <!-- Appropriate mass value -->
    <mass value="2.0"/>
    <!-- Properly computed inertia values -->
    <inertia 
      ixx="0.05" ixy="0.0" ixz="0.0" 
      iyy="0.05" iyz="0.0" 
      izz="0.01"/>
  </inertial>
</link>
```

### Joint Limit Issues

```xml
<!-- PROBLEM: Robot joints exceed their limits -->
<!-- SOLUTION: Proper joint limits and safety controllers -->
<joint name="safe_joint" type="revolute">
  <parent link="parent"/>
  <child link="child"/>
  <origin xyz="0 0 -0.35" rpy="0 0 0"/>
  <axis xyz="0 1 0"/>
  <!-- Appropriate limits -->
  <limit lower="-0.5" upper="2.0" effort="50.0" velocity="2.0"/>
  <!-- Add appropriate damping -->
  <dynamics damping="1.0" friction="0.1"/>
</joint>
```

## Model Validation

To ensure your URDF model works well in Gazebo:

```bash
# Validate the URDF
check_urdf /path/to/your/model.urdf

# Or using xacro if you're using xacro format
rosrun xacro xacro --inorder /path/to/your/model.xacro > /tmp/compiled_model.urdf
check_urdf /tmp/compiled_model.urdf

# Test in Rviz to visualize the model
rosrun rviz rviz -d `rospack find urdf_tutorial`/urdf.rviz
rosparam set robot_description "`cat /tmp/compiled_model.urdf`"
```

## Summary

URDF import and configuration for Gazebo involves:

1. **Proper URDF Structure**: Well-defined links, joints, and inertial properties
2. **Gazebo Extensions**: Adding simulation-specific physics, sensors, and plugins
3. **Controller Setup**: Configuring transmissions and ROS control plugins
4. **Optimization**: Using simplified collision geometries and appropriate physics parameters
5. **Validation**: Testing the model to ensure stable simulation behavior

With properly configured URDF models, your humanoid robot can be effectively simulated in Gazebo, providing a realistic testing environment for control algorithms and hardware validation.

In the next section, we'll explore how to configure physics parameters specifically for realistic humanoid simulation in Gazebo.