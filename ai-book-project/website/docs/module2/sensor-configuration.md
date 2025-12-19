---
title: Sensor Configuration for Humanoid Robots in Gazebo
sidebar_position: 11
---

# Sensor Configuration for Humanoid Robots in Gazebo

## Learning Objectives

By the end of this section, you will be able to:

- Configure LiDAR sensors for environmental perception in humanoid robots
- Set up depth cameras for 3D scene understanding
- Configure IMU sensors for balance and orientation estimation
- Integrate multiple sensors for comprehensive perception
- Optimize sensor parameters for realistic simulation

## Introduction to Sensor Simulation in Gazebo

Gazebo provides realistic simulation of various sensors that are essential for humanoid robots. Proper sensor configuration allows the robot to perceive its environment, maintain balance, and navigate effectively. The key sensors for humanoid robots include:

- **LiDAR**: For environment mapping and obstacle detection
- **Depth Cameras**: For 3D scene understanding and object recognition
- **IMU (Inertial Measurement Unit)**: For balance control and orientation estimation
- **Force/Torque Sensors**: For manipulation and contact detection
- **Cameras**: For visual perception and navigation

## LiDAR Sensor Configuration

LiDAR sensors are crucial for humanoid robots to perceive their environment and navigate safely. Gazebo can simulate various types of LiDAR sensors with different properties.

### Basic LiDAR Configuration

```xml
<!-- Example: Basic LiDAR sensor configuration -->
<gazebo reference="lidar_mount">
  <sensor type="ray" name="humanoid_lidar">
    <always_on>true</always_on>
    <update_rate>10</update_rate>
    
    <ray>
      <scan>
        <horizontal>
          <samples>720</samples>  <!-- Number of rays per revolution -->
          <resolution>1</resolution>  <!-- Angular resolution -->
          <min_angle>-3.14159</min_angle>  <!-- -180 degrees -->
          <max_angle>3.14159</max_angle>  <!-- 180 degrees -->
        </horizontal>
      </scan>
      <range>
        <min>0.1</min>  <!-- Minimum detectable distance -->
        <max>30.0</max>  <!-- Maximum detectable distance -->
        <resolution>0.01</resolution>  <!-- Distance resolution -->
      </range>
    </ray>
    
    <plugin name="lidar_controller" filename="libgazebo_ros_laser.so">
      <topicName>/simple_humanoid/laser_scan</topicName>
      <frameName>lidar_mount</frameName>
      <min_range>0.1</min_range>
      <max_range>30.0</max_range>
      <gaussianNoise>0.01</gaussianNoise>
    </plugin>
  </sensor>
</gazebo>
```

### Advanced LiDAR Configuration

```xml
<!-- Example: Advanced LiDAR with multiple beams for 3D scanning -->
<gazebo reference="3d_lidar_mount">
  <sensor type="ray" name="humanoid_3d_lidar">
    <always_on>true</always_on>
    <update_rate>10</update_rate>
    
    <ray>
      <scan>
        <horizontal>
          <samples>1080</samples>
          <resolution>1</resolution>
          <min_angle>-3.14159</min_angle>
          <max_angle>3.14159</max_angle>
        </horizontal>
        <vertical>
          <samples>16</samples>  <!-- Number of vertical beams -->
          <resolution>1</resolution>
          <min_angle>-0.2618</min_angle>  <!-- -15 degrees -->
          <max_angle>0.2618</max_angle>   <!-- 15 degrees -->
        </vertical>
      </scan>
      <range>
        <min>0.08</min>
        <max>50.0</max>
        <resolution>0.01</resolution>
      </range>
    </ray>
    
    <plugin name="3d_lidar_controller" filename="libgazebo_ros_gpu_laser.so">
      <topicName>/simple_humanoid/points_laser</topicName>
      <frameName>3d_lidar_mount</frameName>
      <min_range>0.08</min_range>
      <max_range>50.0</max_range>
      <gaussianNoise>0.005</gaussianNoise>
    </plugin>
  </sensor>
</gazebo>
```

### LiDAR Integration in URDF

To properly integrate LiDAR in your URDF model:

```xml
<!-- Add a LiDAR mounting point to the robot -->
<link name="lidar_mount">
  <visual>
    <geometry>
      <cylinder radius="0.05" length="0.1"/>
    </geometry>
    <material name="black">
      <color rgba="0.1 0.1 0.1 1"/>
    </material>
  </visual>
  <collision>
    <geometry>
      <cylinder radius="0.05" length="0.1"/>
    </geometry>
  </collision>
  <inertial>
    <mass value="0.2"/>
    <inertia 
      ixx="0.0001" ixy="0" ixz="0" 
      iyy="0.0001" iyz="0" 
      izz="0.0002"/>
  </inertial>
</link>

<joint name="lidar_joint" type="fixed">
  <parent link="head"/>
  <child link="lidar_mount"/>
  <origin xyz="0 0 0.05" rpy="0 0 0"/>  <!-- Mount on top of head -->
</joint>

<!-- Include the Gazebo sensor definition for the LiDAR mount -->
<!-- (The Gazebo sensor config goes in the model file, as shown above) -->
```

## Depth Camera Configuration

Depth cameras are essential for 3D perception, allowing the humanoid robot to understand spatial relationships in its environment.

### Basic Depth Camera Setup

```xml
<!-- Example: Basic depth camera configuration -->
<gazebo reference="head_camera">
  <sensor type="depth" name="head_depth_camera">
    <always_on>true</always_on>
    <update_rate>30</update_rate>
    <camera name="head_camera">
      <horizontal_fov>1.047</horizontal_fov>  <!-- 60 degrees -->
      <image>
        <format>R8G8B8</format>
        <width>640</width>
        <height>480</height>
      </image>
      <clip>
        <near>0.1</near>  <!-- Near clipping distance -->
        <far>10</far>     <!-- Far clipping distance -->
      </clip>
    </camera>
    
    <plugin name="head_depth_camera_controller" filename="libgazebo_ros_openni_kinect.so">
      <alwaysOn>true</alwaysOn>
      <updateRate>10.0</updateRate>
      <cameraName>simple_humanoid/depth_camera</cameraName>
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
      <pointCloudCutoff>0.1</pointCloudCutoff>
      <pointCloudCutoffMax>10.0</pointCloudCutoffMax>
      <CxPrime>0</CxPrime>
      <Cx>0</Cx>
      <Cy>0</Cy>
      <focalLength>0</focalLength>
      <hackBaseline>0</hackBaseline>
    </plugin>
  </sensor>
</gazebo>
```

### High-Resolution Depth Camera

```xml
<!-- Example: High-resolution depth camera for detailed perception -->
<gazebo reference="high_res_camera">
  <sensor type="depth" name="high_res_depth_camera">
    <always_on>true</always_on>
    <update_rate>20</update_rate>
    <camera name="high_res_camera">
      <horizontal_fov>1.222</horizontal_fov>  <!-- 70 degrees -->
      <image>
        <format>R8G8B8</format>
        <width>1280</width>  <!-- Higher resolution -->
        <height>720</height>
      </image>
      <clip>
        <near>0.05</near>  <!-- Closer near clipping -->
        <far>15</far>      <!-- Further far clipping -->
      </clip>
      <noise>
        <type>gaussian</type>
        <mean>0.0</mean>
        <stddev>0.007</stddev>
      </noise>
    </camera>
    
    <plugin name="high_res_camera_controller" filename="libgazebo_ros_openni_kinect.so">
      <alwaysOn>true</alwaysOn>
      <updateRate>20.0</updateRate>
      <cameraName>simple_humanoid/high_res_camera</cameraName>
      <imageTopicName>rgb/image_raw</imageTopicName>
      <depthImageTopicName>depth/image_raw</depthImageTopicName>
      <pointCloudTopicName>depth/points</pointCloudTopicName>
      <cameraInfoTopicName>rgb/camera_info</cameraInfoTopicName>
      <depthImageCameraInfoTopicName>depth/camera_info</depthImageCameraInfoTopicName>
      <frameName>high_res_camera_optical_frame</frameName>
      <baseline>0.1</baseline>
      <distortion_k1>0.0001</distortion_k1>
      <distortion_k2>0.0001</distortion_k2>
      <distortion_k3>0.0001</distortion_k3>
      <distortion_t1>0.0001</distortion_t1>
      <distortion_t2>0.0001</distortion_t2>
      <pointCloudCutoff>0.05</pointCloudCutoff>
      <pointCloudCutoffMax>15.0</pointCloudCutoffMax>
    </plugin>
  </sensor>
</gazebo>
```

## IMU Sensor Configuration

IMU sensors are critical for humanoid robots to maintain balance and understand their orientation in space.

### Basic IMU Setup

```xml
<!-- Example: Basic IMU sensor configuration -->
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
            <bias_mean>0.0001</bias_mean>
            <bias_stddev>0.0001</bias_stddev>
          </noise>
        </x>
        <y>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.001</stddev>
            <bias_mean>0.0001</bias_mean>
            <bias_stddev>0.0001</bias_stddev>
          </noise>
        </y>
        <z>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.001</stddev>
            <bias_mean>0.0001</bias_mean>
            <bias_stddev>0.0001</bias_stddev>
          </noise>
        </z>
      </angular_velocity>
      <linear_acceleration>
        <x>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.017</stddev>
            <bias_mean>0.01</bias_mean>
            <bias_stddev>0.001</bias_stddev>
          </noise>
        </x>
        <y>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.017</stddev>
            <bias_mean>0.01</bias_mean>
            <bias_stddev>0.001</bias_stddev>
          </noise>
        </y>
        <z>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.017</stddev>
            <bias_mean>0.01</bias_mean>
            <bias_stddev>0.001</bias_stddev>
          </noise>
        </z>
      </linear_acceleration>
    </imu>
    
    <plugin name="imu_controller" filename="libgazebo_ros_imu.so">
      <alwaysOn>true</alwaysOn>
      <bodyName>torso</bodyName>
      <topicName>/simple_humanoid/imu/data</topicName>
      <serviceName>/simple_humanoid/imu/service</serviceName>
      <gaussianNoise>0.0</gaussianNoise>
      <updateRate>100.0</updateRate>
      <imu>
        <noise>
          <type>gaussian</type>
          <rate>
            <mean>0.0</mean>
            <stddev>2e-4</stddev>
          </rate>
          <accel>
            <mean>0.0</mean>
            <stddev>1.7e-2</stddev>
          </accel>
        </noise>
      </imu>
    </plugin>
  </sensor>
</gazebo>
```

### Advanced IMU Configuration

```xml
<!-- Example: Advanced IMU with custom mounting -->
<gazebo reference="imu_mount_link">
  <sensor type="imu" name="advanced_imu">
    <always_on>true</always_on>
    <update_rate>200</update_rate>  <!-- Higher update rate -->
    <pose>0 0 0 0 0 0</pose>  <!-- Position and orientation in the link -->
    
    <imu>
      <angular_velocity>
        <x>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.0005</stddev>
            <bias_mean>0.00005</bias_mean>
            <bias_stddev>0.00005</bias_stddev>
          </noise>
        </x>
        <y>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.0005</stddev>
            <bias_mean>0.00005</bias_mean>
            <bias_stddev>0.00005</bias_stddev>
          </noise>
        </y>
        <z>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.0005</stddev>
            <bias_mean>0.00005</bias_mean>
            <bias_stddev>0.00005</bias_stddev>
          </noise>
        </z>
      </angular_velocity>
      <linear_acceleration>
        <x>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.0085</stddev>
            <bias_mean>0.005</bias_mean>
            <bias_stddev>0.0005</bias_stddev>
          </noise>
        </x>
        <y>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.0085</stddev>
            <bias_mean>0.005</bias_mean>
            <bias_stddev>0.0005</bias_stddev>
          </noise>
        </y>
        <z>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.0085</stddev>
            <bias_mean>0.005</bias_mean>
            <bias_stddev>0.0005</bias_stddev>
          </noise>
        </z>
      </linear_acceleration>
    </imu>
    
    <plugin name="advanced_imu_controller" filename="libgazebo_ros_imu.so">
      <alwaysOn>true</alwaysOn>
      <bodyName>imu_mount_link</bodyName>
      <topicName>/simple_humanoid/imu/data</topicName>
      <serviceName>/simple_humanoid/imu/service</serviceName>
      <gaussianNoise>0.0</gaussianNoise>
      <updateRate>200.0</updateRate>
    </plugin>
  </sensor>
</gazebo>
```

## Multi-Sensor Integration

For comprehensive perception, humanoid robots typically have multiple sensors that need to work together.

### Head-Mounted Sensor Suite

```xml
<!-- Example: Complete head sensor suite -->
<gazebo reference="head">
  <!-- Main depth camera -->
  <sensor type="depth" name="head_depth_camera">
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
        <far>8</far>
      </clip>
    </camera>
    
    <plugin name="head_camera_controller" filename="libgazebo_ros_openni_kinect.so">
      <alwaysOn>true</alwaysOn>
      <updateRate>30.0</updateRate>
      <cameraName>simple_humanoid/head_camera</cameraName>
      <imageTopicName>rgb/image_raw</imageTopicName>
      <depthImageTopicName>depth/image_raw</depthImageTopicName>
      <pointCloudTopicName>depth/points</pointCloudTopicName>
      <cameraInfoTopicName>rgb/camera_info</cameraInfoTopicName>
      <depthImageCameraInfoTopicName>depth/camera_info</depthImageCameraInfoTopicName>
      <frameName>head_camera_optical_frame</frameName>
      <pointCloudCutoff>0.1</pointCloudCutoff>
      <pointCloudCutoffMax>8.0</pointCloudCutoffMax>
    </plugin>
  </sensor>
  
  <!-- Forward-facing LiDAR -->
  <sensor type="ray" name="head_lidar">
    <always_on>true</always_on>
    <update_rate>10</update_rate>
    
    <ray>
      <scan>
        <horizontal>
          <samples>360</samples>
          <resolution>1</resolution>
          <min_angle>-3.14159</min_angle>
          <max_angle>3.14159</max_angle>
        </horizontal>
      </scan>
      <range>
        <min>0.1</min>
        <max>10.0</max>
        <resolution>0.01</resolution>
      </range>
    </ray>
    
    <plugin name="head_lidar_controller" filename="libgazebo_ros_laser.so">
      <topicName>/simple_humanoid/head_laser_scan</topicName>
      <frameName>head</frameName>
      <min_range>0.1</min_range>
      <max_range>10.0</max_range>
      <gaussianNoise>0.01</gaussianNoise>
    </plugin>
  </sensor>
</gazebo>

<!-- Torso-mounted IMU -->
<gazebo reference="torso_imu_link">
  <sensor type="imu" name="torso_imu">
    <always_on>true</always_on>
    <update_rate>200</update_rate>
    <imu>
      <angular_velocity>
        <x>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.0008</stddev>
          </noise>
        </x>
        <y>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.0008</stddev>
          </noise>
        </y>
        <z>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.0008</stddev>
          </noise>
        </z>
      </angular_velocity>
      <linear_acceleration>
        <x>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.01</stddev>
          </noise>
        </x>
        <y>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.01</stddev>
          </noise>
        </y>
        <z>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>0.01</stddev>
          </noise>
        </z>
      </linear_acceleration>
    </imu>
    
    <plugin name="torso_imu_controller" filename="libgazebo_ros_imu.so">
      <alwaysOn>true</alwaysOn>
      <bodyName>torso_imu_link</bodyName>
      <topicName>/simple_humanoid/torso_imu/data</topicName>
      <updateRate>200.0</updateRate>
    </plugin>
  </sensor>
</gazebo>
```

## Contact Sensors for Feet

Contact sensors in the feet are crucial for humanoid balance and gait control:

```xml
<!-- Example: Foot contact sensors -->
<gazebo reference="left_foot">
  <sensor name="left_foot_contact" type="contact">
    <always_on>true</always_on>
    <update_rate>100</update_rate>
    <contact>
      <collision>left_foot_collision</collision>
    </contact>
    
    <plugin name="left_foot_contact_controller" filename="libgazebo_ros_bumper.so">
      <alwaysOn>true</alwaysOn>
      <topicName>/simple_humanoid/left_foot/contacts</topicName>
      <frameName>left_foot</frameName>
    </plugin>
  </sensor>
</gazebo>

<gazebo reference="right_foot">
  <sensor name="right_foot_contact" type="contact">
    <always_on>true</always_on>
    <update_rate>100</update_rate>
    <contact>
      <collision>right_foot_collision</collision>
    </contact>
    
    <plugin name="right_foot_contact_controller" filename="libgazebo_ros_bumper.so">
      <alwaysOn>true</alwaysOn>
      <topicName>/simple_humanoid/right_foot/contacts</topicName>
      <frameName>right_foot</frameName>
    </plugin>
  </sensor>
</gazebo>
```

## Sensor Mounting in URDF

To properly mount sensors in your URDF model:

```xml
<!-- Example: Adding sensor mounting points to URDF -->
<joint name="depth_camera_joint" type="fixed">
  <parent link="head"/>
  <child link="camera_link"/>
  <origin xyz="0.05 0 0.05" rpy="0 0 0"/>  <!-- Position in front and above head -->
</joint>

<link name="camera_link">
  <visual>
    <geometry>
      <box size="0.02 0.04 0.02"/>
    </geometry>
    <material name="black">
      <color rgba="0.1 0.1 0.1 1"/>
    </material>
  </visual>
  <collision>
    <geometry>
      <box size="0.02 0.04 0.02"/>
    </geometry>
  </collision>
  <inertial>
    <mass value="0.05"/>
    <inertia 
      ixx="0.000001" ixy="0" ixz="0" 
      iyy="0.000001" iyz="0" 
      izz="0.000002"/>
  </inertial>
</link>

<!-- Add optical frame for camera -->
<joint name="camera_optical_joint" type="fixed">
  <parent link="camera_link"/>
  <child link="camera_link_optical"/>
  <origin xyz="0 0 0" rpy="-1.57079632679 0 -1.57079632679"/>
</joint>

<link name="camera_link_optical"/>
```

## Performance Optimization

### Sensor Performance Settings

For better simulation performance, consider these settings:

```xml
<!-- Optimized sensor settings for performance -->
<!-- Lower update rates where possible -->
<gazebo reference="lower_res_camera">
  <sensor type="depth" name="performance_camera">
    <always_on>true</always_on>
    <update_rate>15</update_rate>  <!-- Lower update rate -->
    <camera name="low_res_camera">
      <horizontal_fov>1.047</horizontal_fov>
      <image>
        <format>R8G8B8</format>
        <width>320</width>  <!-- Lower resolution -->
        <height>240</height>
      </image>
      <clip>
        <near>0.1</near>
        <far>5</far>  <!-- Shorter range -->
      </clip>
    </camera>
    
    <plugin name="perf_camera_controller" filename="libgazebo_ros_openni_kinect.so">
      <alwaysOn>true</alwaysOn>
      <updateRate>15.0</updateRate>  <!-- Match sensor rate -->
      <cameraName>simple_humanoid/perf_camera</cameraName>
      <imageTopicName>rgb/image_raw</imageTopicName>
      <pointCloudCutoff>0.1</pointCloudCutoff>
    </plugin>
  </sensor>
</gazebo>

<!-- Use simplified physics for performance -->
<gazebo reference="sensor_mount">
  <max_contacts>8</max_contacts>  <!-- Limit contact calculations -->
  <self_collide>false</self_collide>  <!-- Disable self-collision if not needed -->
</gazebo>
```

## Sensor Validation

### Checking Sensor Configuration

```python
# Example: Sensor validation script
import xml.etree.ElementTree as ET

def validate_sensor_configurations(urdf_file):
    """
    Validate sensor configurations in an URDF file
    """
    tree = ET.parse(urdf_file)
    root = tree.getroot()
    
    sensors = []
    
    # Find Gazebo elements containing sensors
    for gazebo_elem in root.findall('.//gazebo'):
        for sensor_elem in gazebo_elem.findall('.//sensor'):
            sensor_name = sensor_elem.get('name')
            sensor_type = sensor_elem.get('type')
            
            # Extract key parameters
            always_on = sensor_elem.find('.//always_on')
            update_rate = sensor_elem.find('.//update_rate')
            topic_name = sensor_elem.find('.//topicName')
            
            params = {
                'name': sensor_name,
                'type': sensor_type,
                'always_on': always_on.text if always_on is not None else 'N/A',
                'update_rate': update_rate.text if update_rate is not None else 'N/A',
                'topic': topic_name.text if topic_name is not None else 'N/A'
            }
            
            sensors.append(params)
    
    return sensors

def print_sensor_summary(sensors):
    """
    Print a summary of sensor configurations
    """
    print("Sensor Configuration Summary:")
    print("-" * 50)
    
    for sensor in sensors:
        print(f"Name: {sensor['name']}")
        print(f"Type: {sensor['type']}")
        print(f"Always On: {sensor['always_on']}")
        print(f"Update Rate: {sensor['update_rate']}")
        print(f"Topic: {sensor['topic']}")
        print("-" * 30)

# Usage example:
# sensors = validate_sensor_configurations('path/to/your/robot.urdf')
# print_sensor_summary(sensors)
```

## Troubleshooting Common Issues

### Common Sensor Problems and Solutions

#### Issue 1: Sensor Not Publishing Data

```xml
<!-- PROBLEM: Sensor not publishing -->
<gazebo reference="sensor_link">
  <sensor type="camera" name="problematic_camera">
    <!-- Missing plugin configuration -->
  </sensor>
</gazebo>

<!-- SOLUTION: Add proper plugin -->
<gazebo reference="sensor_link">
  <sensor type="camera" name="working_camera">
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
      <cameraName>robot_name/camera</cameraName>
      <imageTopicName>image_raw</imageTopicName>
      <cameraInfoTopicName>camera_info</cameraInfoTopicName>
      <frameName>camera_optical_frame</frameName>
    </plugin>
  </sensor>
</gazebo>
```

#### Issue 2: High CPU Usage Due to Sensors

```xml
<!-- SOLUTION: Optimize sensor parameters -->
<gazebo reference="optimized_sensor_link">
  <sensor type="depth" name="optimized_camera">
    <always_on>true</always_on>
    <update_rate>10</update_rate>  <!-- Lower update rate -->
    <camera name="low_res_camera">
      <horizontal_fov>1.047</horizontal_fov>
      <image>
        <format>L8</format>  <!-- Lower color depth -->
        <width>320</width>   <!-- Smaller resolution -->
        <height>240</height>
      </image>
      <clip>
        <near>0.2</near>   <!-- Increase near clip to reduce processing -->
        <far>5.0</far>     <!-- Decrease far clip -->
      </clip>
    </camera>
  </sensor>
</gazebo>
```

## Humanoid-Specific Sensor Considerations

### Placement Considerations

For humanoid robots, sensor placement is critical:

1. **Head-mounted sensors**: Cameras and LiDAR for environmental perception
2. **Torso-mounted IMU**: For balance and orientation estimation
3. **Foot-mounted contact sensors**: For ground contact detection
4. **Joint-mounted force/torque sensors**: For manipulation control

### Integration with Control Systems

```xml
<!-- Example: Sensor integration with control system -->
<!-- IMU data used for balance control -->
<!-- Camera data used for visual navigation -->
<!-- LiDAR data for obstacle detection -->
<!-- Contact sensors for gait control -->
```

## Summary

Proper sensor configuration is essential for realistic humanoid robot simulation in Gazebo:

1. **LiDAR Configuration**: Properly set range, resolution, and update rate for environmental perception
2. **Depth Camera Setup**: Configure for 3D scene understanding with appropriate parameters
3. **IMU Configuration**: Critical for balance and orientation control with realistic noise parameters
4. **Contact Sensors**: Essential for foot-ground contact detection and gait control
5. **Performance Optimization**: Balance sensor quality with simulation performance
6. **Integration**: All sensors should work together for comprehensive perception

With properly configured sensors, your humanoid robot can perceive its environment realistically, providing valuable data for navigation, manipulation, and balance control algorithms.

In the next section, we'll explore how to configure the complete simulation environment for humanoid robots, including world setup, lighting, and multi-robot scenarios.