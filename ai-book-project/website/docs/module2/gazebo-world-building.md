---
title: Gazebo World Building for Humanoid Robots
sidebar_position: 8
---

# Gazebo World Building for Humanoid Robots

## Learning Objectives

By the end of this section, you will be able to:

- Create complex Gazebo worlds with multiple rooms and obstacles
- Configure physics properties for realistic humanoid interaction
- Add lighting, textures, and visual elements to simulation environments
- Implement multi-story buildings and complex architectural features
- Optimize world files for performance and stability

## Understanding Gazebo World Structure

A Gazebo world file (typically in SDF format) defines the complete simulation environment. For humanoid robots, the world must include:

1. **Physics Configuration**: Settings that affect how objects behave
2. **Environment Models**: Ground, walls, furniture, and obstacles
3. **Lighting**: Proper illumination for camera sensors
4. **Robot Placement**: Initial position and environment for the humanoid
5. **Plugins**: Additional functionality like ROS interfaces

### Basic World File Structure

```xml
<?xml version="1.0" ?>
<sdf version="1.7">
  <world name="humanoid_test_world">
    <!-- Physics engine configuration -->
    <physics type="ode">
      <gravity>0 0 -9.8</gravity>
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1</real_time_factor>
      <real_time_update_rate>1000</real_time_update_rate>
    </physics>

    <!-- Include default models -->
    <include>
      <uri>model://ground_plane</uri>
    </include>
    <include>
      <uri>model://sun</uri>
    </include>

    <!-- Custom models and environment elements go here -->
  </world>
</sdf>
```

## Creating Complex Indoor Environments

Humanoid robots typically operate in indoor environments, so creating realistic indoor worlds is essential:

### Multi-Room Environment

```xml
<?xml version="1.0" ?>
<sdf version="1.7">
  <world name="multi_room_house">
    <physics type="ode">
      <gravity>0 0 -9.8</gravity>
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1</real_time_factor>
      <real_time_update_rate>1000</real_time_update_rate>
    </physics>

    <!-- Main building structure -->
    <model name="main_building">
      <static>true</static>
      <pose>0 0 0 0 0 0</pose>
      
      <!-- Main structure -->
      <link name="main_structure">
        <collision name="outer_walls_collision">
          <geometry>
            <box>
              <size>12 10 3</size>
            </box>
          </geometry>
          <surface>
            <friction>
              <ode>
                <mu>1.0</mu>
                <mu2>1.0</mu2>
              </ode>
            </friction>
          </surface>
        </collision>
        
        <visual name="outer_walls_visual">
          <geometry>
            <box>
              <size>12 10 3</size>
            </box>
          </geometry>
          <material>
            <ambient>0.8 0.8 0.8 1</ambient>
            <diffuse>0.8 0.8 0.8 1</diffuse>
            <specular>0.1 0.1 0.1 1</specular>
          </material>
        </visual>
      </link>
    </model>

    <!-- Interior walls to create rooms -->
    <!-- Living room wall -->
    <model name="interior_wall_1">
      <static>true</static>
      <pose>3 0 1.5 0 0 0</pose>
      <link name="wall_link">
        <collision name="wall_collision">
          <geometry>
            <box>
              <size>0.2 4 3</size>
            </box>
          </geometry>
        </collision>
        <visual name="wall_visual">
          <geometry>
            <box>
              <size>0.2 4 3</size>
            </box>
          </geometry>
          <material>
            <ambient>0.9 0.9 0.9 1</ambient>
            <diffuse>0.9 0.9 0.9 1</diffuse>
          </material>
        </visual>
      </link>
    </model>

    <!-- Bedroom wall with opening for door -->
    <model name="interior_wall_2">
      <static>true</static>
      <pose>-3 0 1.5 0 0 0</pose>
      <link name="wall_link">
        <collision name="wall_left_collision">
          <pose>-1.5 0 0 0 0 0</pose>
          <geometry>
            <box>
              <size>2 0.2 2.5</size>
            </box>
          </geometry>
        </collision>
        <visual name="wall_left_visual">
          <pose>-1.5 0 0 0 0 0</pose>
          <geometry>
            <box>
              <size>2 0.2 2.5</size>
            </box>
          </geometry>
        </visual>
        
        <collision name="wall_right_collision">
          <pose>1.5 0 0 0 0 0</pose>
          <geometry>
            <box>
              <size>2 0.2 2.5</size>
            </box>
          </geometry>
        </collision>
        <visual name="wall_right_visual">
          <pose>1.5 0 0 0 0 0</pose>
          <geometry>
            <box>
              <size>2 0.2 2.5</size>
            </box>
          </geometry>
        </visual>
      </link>
    </model>

    <!-- Kitchen island -->
    <model name="kitchen_island">
      <pose>-4 -3 0.9 0 0 0</pose>
      <link name="island_base">
        <collision name="island_collision">
          <geometry>
            <box>
              <size>1.5 2.0 0.8</size>
            </box>
          </geometry>
        </collision>
        <visual name="island_visual">
          <geometry>
            <box>
              <size>1.5 2.0 0.8</size>
            </box>
          </geometry>
          <material>
            <ambient>0.6 0.4 0.2 1</ambient>
            <diffuse>0.6 0.4 0.2 1</diffuse>
          </material>
        </visual>
      </link>
      <link name="countertop">
        <pose>0 0 0.45 0 0 0</pose>
        <collision name="countertop_collision">
          <geometry>
            <box>
              <size>1.6 2.1 0.1</size>
            </box>
          </geometry>
        </collision>
        <visual name="countertop_visual">
          <geometry>
            <box>
              <size>1.6 2.1 0.1</size>
            </box>
          </geometry>
          <material>
            <ambient>0.95 0.95 0.95 1</ambient>
            <diffuse>0.95 0.95 0.95 1</diffuse>
          </material>
        </visual>
      </link>
    </model>

    <!-- Furniture for the humanoid to navigate around -->
    <model name="sofa">
      <pose>4 2 0.2 0 0 1.57</pose>
      <link name="sofa_base">
        <collision name="sofa_collision">
          <geometry>
            <box>
              <size>2.0 0.8 0.6</size>
            </box>
          </geometry>
        </collision>
        <visual name="sofa_visual">
          <geometry>
            <box>
              <size>2.0 0.8 0.6</size>
            </box>
          </geometry>
          <material>
            <ambient>0.2 0.2 0.7 1</ambient>
            <diffuse>0.2 0.2 0.7 1</diffuse>
          </material>
        </visual>
      </link>
    </model>

    <model name="coffee_table">
      <pose>3 0 0.3 0 0 0</pose>
      <link name="table_base">
        <collision name="table_collision">
          <geometry>
            <box>
              <size>1.0 0.6 0.5</size>
            </box>
          </geometry>
        </collision>
        <visual name="table_visual">
          <geometry>
            <box>
              <size>1.0 0.6 0.5</size>
            </box>
          </geometry>
          <material>
            <ambient>0.5 0.3 0.1 1</ambient>
            <diffuse>0.5 0.3 0.1 1</diffuse>
          </material>
        </visual>
      </link>
    </model>

    <!-- Lighting -->
    <light name="main_light" type="point">
      <pose>0 0 2.5 0 0 0</pose>
      <diffuse>0.8 0.8 0.8 1</diffuse>
      <specular>0.8 0.8 0.8 1</specular>
      <attenuation>
        <range>10</range>
        <linear>0.2</linear>
        <constant>0.5</constant>
      </attenuation>
    </light>

    <!-- Ground plane and sun for outdoor lighting -->
    <include>
      <uri>model://ground_plane</uri>
    </include>
    <include>
      <uri>model://sun</uri>
    </include>
  </world>
</sdf>
```

## Physics Properties Configuration

For realistic humanoid simulation, physics properties need careful configuration:

### Surface Properties for Humanoid Interaction

```xml
<!-- Example: Surface properties optimized for humanoid interaction -->
<gazebo reference="ground_plane">
  <surface>
    <friction>
      <ode>
        <mu>0.8</mu>  <!-- High friction for stable walking -->
        <mu2>0.8</mu2>
        <fdir1>0 0 0</fdir1>
        <slip1>0.0</slip1>
        <slip2>0.0</slip2>
      </ode>
      <torsional>
        <coefficient>2.0</coefficient>
        <patch_radius>0.01</patch_radius>
        <surface_radius>0.01</surface_radius>
        <use_patch_radius>false</use_patch_radius>
        <ode>
          <slip>0.0</slip>
        </ode>
      </torsional>
    </friction>
    
    <bounce>
      <restitution_coefficient>0.1</restitution_coefficient>  <!-- Low bounce for floors -->
      <threshold>100000</threshold>
    </bounce>
    
    <contact>
      <ode>
        <soft_cfm>0</soft_cfm>
        <soft_erp>0.2</soft_erp>
        <kp>1e+12</kp>  <!-- High stiffness for solid ground -->
        <kd>100</kd>
        <max_vel>100.0</max_vel>
        <min_depth>0.001</min_depth>
      </ode>
    </contact>
  </surface>
</gazebo>

<!-- Example: Different properties for different surfaces -->
<gazebo reference="wood_floor">
  <surface>
    <friction>
      <ode>
        <mu>0.6</mu>  <!-- Slightly less friction than concrete -->
        <mu2>0.6</mu2>
      </ode>
    </friction>
  </surface>
</gazebo>

<gazebo reference="carpet">
  <surface>
    <friction>
      <ode>
        <mu>0.9</mu>  <!-- Higher friction for carpet -->
        <mu2>0.9</mu2>
      </ode>
    </friction>
  </surface>
</gazebo>

<gazebo reference="ice_patch">
  <surface>
    <friction>
      <ode>
        <mu>0.1</mu>  <!-- Very low friction for challenging terrain -->
        <mu2>0.1</mu2>
      </ode>
    </friction>
  </surface>
</gazebo>
```

### Dynamic Object Properties

For objects the humanoid might interact with:

```xml
<!-- Example: Physics properties for furniture -->
<gazebo reference="coffee_table">
  <static>false</static>  <!-- Make the table movable -->
  <turning_bias>1.0</turning_bias>
  <max_vel>1.0</max_vel>
  <mu1>0.5</mu1>
  <mu2>0.5</mu2>
  <kp>1000000.0</kp>
  <kd>100.0</kd>
  
  <!-- Higher density for stability -->
  <material>Gazebo/Wood</material>
  <gravity>true</gravity>
</gazebo>
```

## Lighting and Visual Elements

Proper lighting is important for humanoid robots that use vision-based perception:

### Light Configuration

```xml
<!-- Example: Advanced lighting setup -->
<!-- Main room lighting -->
<light name="room_light_1" type="point">
  <pose>2 0 2.5 0 0 0</pose>
  <diffuse>0.9 0.9 0.9 1</diffuse>
  <specular>0.9 0.9 0.9 1</specular>
  <attenuation>
    <range>8</range>
    <linear>0.15</linear>
    <constant>0.2</constant>
  </attenuation>
</light>

<light name="room_light_2" type="point">
  <pose>-2 0 2.5 0 0 0</pose>
  <diffuse>0.9 0.9 0.9 1</diffuse>
  <specular>0.9 0.9 0.9 1</specular>
  <attenuation>
    <range>8</range>
    <linear>0.15</linear>
    <constant>0.2</constant>
  </attenuation>
</light>

<!-- Task lighting over kitchen area -->
<light name="kitchen_spotlight" type="spot">
  <pose>-4 -2.5 2.0 0 0 0</pose>
  <diffuse>1.0 1.0 1.0 1</diffuse>
  <specular>1.0 1.0 1.0 1</specular>
  <direction>0 0 -1</direction>
  <attenuation>
    <range>5</range>
    <linear>0.2</linear>
    <constant>0.3</constant>
  </attenuation>
  <spot>
    <inner_angle>0.3</inner_angle>
    <outer_angle>0.5</outer_angle>
    <falloff>1</falloff>
  </spot>
</light>
```

### Visual Materials and Textures

Adding visual detail to improve simulation appearance:

```xml
<!-- Example: Material definitions -->
<model name="detailed_room">
  <static>true</static>
  
  <!-- Textured floor -->
  <link name="floor">
    <collision name="floor_collision">
      <geometry>
        <box>
          <size>12 10 0.1</size>
        </box>
      </geometry>
    </collision>
    <visual name="floor_visual">
      <geometry>
        <box>
          <size>12 10 0.1</size>
        </box>
      </geometry>
      <material>
        <script>
          <uri>file://media/materials/scripts/gazebo.material</uri>
          <name>Gazebo/FlatShade</name>
        </script>
        <!-- For more complex textures, use -->
        <!-- <ambient>0.8 0.7 0.5 1</ambient> -->
        <!-- <diffuse>0.8 0.7 0.5 1</diffuse> -->
      </material>
    </visual>
  </link>
  
  <!-- Wall with window -->
  <link name="wall_with_window">
    <collision name="wall_collision">
      <geometry>
        <box>
          <size>0.2 6 3</size>
        </box>
      </geometry>
    </collision>
    <visual name="wall_visual">
      <geometry>
        <box>
          <size>0.2 6 3</size>
        </box>
      </geometry>
      <material>
        <ambient>0.8 0.8 0.8 1</ambient>
        <diffuse>0.8 0.8 0.8 1</diffuse>
      </material>
    </visual>
    
    <!-- Window as separate visual element -->
    <visual name="window_visual">
      <pose>0 0 1.5 0 0 0</pose>
      <geometry>
        <box>
          <size>0.22 2 1.5</size>
        </box>
      </geometry>
      <material>
        <ambient>0.9 0.9 1.0 0.3</ambient>
        <diffuse>0.9 0.9 1.0 0.3</diffuse>
        <specular>1.0 1.0 1.0 0.3</specular>
      </material>
    </visual>
  </link>
</model>
```

## Multi-Story Buildings

Creating environments with multiple floors for humanoid navigation:

### Two-Story House Example

```xml
<?xml version="1.0" ?>
<sdf version="1.7">
  <world name="two_story_house">
    <physics type="ode">
      <gravity>0 0 -9.8</gravity>
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1</real_time_factor>
      <real_time_update_rate>1000</real_time_update_rate>
    </physics>

    <!-- Ground floor -->
    <model name="ground_floor">
      <static>true</static>
      <pose>0 0 0 0 0 0</pose>
      <link name="ground_structure">
        <collision name="ground_collision">
          <geometry>
            <box>
              <size>12 10 0.3</size>
            </box>
          </geometry>
        </collision>
        <visual name="ground_visual">
          <geometry>
            <box>
              <size>12 10 0.3</size>
            </box>
          </geometry>
        </visual>
      </link>
    </model>

    <!-- Main walls -->
    <model name="outer_walls">
      <static>true</static>
      <pose>0 0 1.5 0 0 0</pose>
      <link name="walls">
        <!-- Front wall -->
        <collision name="front_wall">
          <pose>0 -5 0 0 0 0</pose>
          <geometry>
            <box>
              <size>12 0.3 3</size>
            </box>
          </geometry>
        </collision>
        <visual name="front_wall_visual">
          <pose>0 -5 0 0 0 0</pose>
          <geometry>
            <box>
              <size>12 0.3 3</size>
            </box>
          </geometry>
        </visual>

        <!-- Back wall -->
        <collision name="back_wall">
          <pose>0 5 0 0 0 0</pose>
          <geometry>
            <box>
              <size>12 0.3 3</size>
            </box>
          </geometry>
        </collision>
        <visual name="back_wall_visual">
          <pose>0 5 0 0 0 0</pose>
          <geometry>
            <box>
              <size>12 0.3 3</size>
            </box>
          </geometry>
        </visual>

        <!-- Left wall -->
        <collision name="left_wall">
          <pose>-6 0 0 0 0 0</pose>
          <geometry>
            <box>
              <size>0.3 10 3</size>
            </box>
          </geometry>
        </collision>
        <visual name="left_wall_visual">
          <pose>-6 0 0 0 0 0</pose>
          <geometry>
            <box>
              <size>0.3 10 3</size>
            </box>
          </geometry>
        </visual>

        <!-- Right wall -->
        <collision name="right_wall">
          <pose>6 0 0 0 0 0</pose>
          <geometry>
            <box>
              <size>0.3 10 3</size>
            </box>
          </geometry>
        </collision>
        <visual name="right_wall_visual">
          <pose>6 0 0 0 0 0</pose>
          <geometry>
            <box>
              <size>0.3 10 3</size>
            </box>
          </geometry>
        </visual>
      </link>
    </model>

    <!-- Second floor -->
    <model name="second_floor">
      <static>true</static>
      <pose>0 0 3 0 0 0</pose>
      <link name="second_structure">
        <collision name="second_collision">
          <geometry>
            <box>
              <size>12 10 0.2</size>
            </box>
          </geometry>
        </collision>
        <visual name="second_visual">
          <geometry>
            <box>
              <size>12 10 0.2</size>
            </box>
          </geometry>
        </visual>
      </link>
    </model>

    <!-- Stairs -->
    <model name="stairs">
      <static>true</static>
      <pose>3 -3 0 0 0 0</pose>
      <link name="stairs_base">
        <collision name="step1_collision">
          <pose>0 0 0.15 0 0 0</pose>
          <geometry>
            <box>
              <size>2 1 0.3</size>
            </box>
          </geometry>
        </collision>
        <visual name="step1_visual">
          <pose>0 0 0.15 0 0 0</pose>
          <geometry>
            <box>
              <size>2 1 0.3</size>
            </box>
          </geometry>
          <material>
            <ambient>0.6 0.6 0.6 1</ambient>
          </material>
        </visual>

        <collision name="step2_collision">
          <pose>0 0 0.45 0 0 0</pose>
          <geometry>
            <box>
              <size>2 1 0.3</size>
            </box>
          </geometry>
        </collision>
        <visual name="step2_visual">
          <pose>0 0 0.45 0 0 0</pose>
          <geometry>
            <box>
              <size>2 1 0.3</size>
            </box>
          </geometry>
          <material>
            <ambient>0.6 0.6 0.6 1</ambient>
          </material>
        </visual>

        <collision name="step3_collision">
          <pose>0 0 0.75 0 0 0</pose>
          <geometry>
            <box>
              <size>2 1 0.3</size>
            </box>
          </geometry>
        </collision>
        <visual name="step3_visual">
          <pose>0 0 0.75 0 0 0</pose>
          <geometry>
            <box>
              <size>2 1 0.3</size>
            </box>
          </geometry>
          <material>
            <ambient>0.6 0.6 0.6 1</ambient>
          </material>
        </visual>
      </link>
    </model>

    <!-- Balustrade for safety -->
    <model name="balustrade">
      <static>true</static>
      <pose>5 0 3.5 0 0 0</pose>
      <link name="balustrade_link">
        <collision name="railing_collision">
          <geometry>
            <box>
              <size>2 0.1 0.8</size>
            </box>
          </geometry>
        </collision>
        <visual name="railing_visual">
          <geometry>
            <box>
              <size>2 0.1 0.8</size>
            </box>
          </geometry>
          <material>
            <ambient>0.9 0.9 0.9 1</ambient>
          </material>
        </visual>
      </link>
    </model>

    <!-- Ground plane and lights -->
    <include>
      <uri>model://ground_plane</uri>
    </include>
    <include>
      <uri>model://sun</uri>
    </include>

    <light name="main_light" type="point">
      <pose>0 0 2.5 0 0 0</pose>
      <diffuse>0.8 0.8 0.8 1</diffuse>
      <attenuation>
        <range>15</range>
        <linear>0.1</linear>
        <constant>0.3</constant>
      </attenuation>
    </light>
  </world>
</sdf>
```

## Performance Optimization

For complex worlds with humanoid robots, optimization is crucial for maintaining simulation stability:

### Simplified Collision Models

```xml
<!-- Use simpler collision geometries for performance -->
<gazebo reference="complex_furniture">
  <!-- Instead of detailed meshes for collision, use simple boxes -->
  <collision name="simplified_collision">
    <geometry>
      <box>
        <size>1.2 0.8 0.8</size>  <!-- Bounding box instead of complex mesh -->
      </box>
    </geometry>
  </collision>
  
  <!-- Keep detailed visual mesh for appearance -->
  <visual name="detailed_visual">
    <geometry>
      <mesh>
        <uri>model://furniture.dae</uri>
      </mesh>
    </geometry>
  </visual>
</gazebo>
```

### Physics Optimization Parameters

```xml
<!-- Optimized physics settings for humanoid simulation -->
<physics type="ode">
  <gravity>0 0 -9.8</gravity>
  <max_step_size>0.002</max_step_size>  <!-- Slightly larger for performance -->
  <real_time_factor>1</real_time_factor>
  <real_time_update_rate>500</real_time_update_rate>  <!-- Reduced from 1000 -->
  
  <ode>
    <solver>
      <type>quick</type>  <!-- Fast solver for real-time simulation -->
      <iters>20</iters>   <!-- Balance between accuracy and speed -->
      <sor>1.3</sor>
    </solver>
    
    <constraints>
      <cfm>0.0001</cfm>   <!-- Constraint force mixing -->
      <erp>0.2</erp>     <!-- Error reduction parameter -->
      <contact_max_correcting_vel>10.0</contact_max_correcting_vel>
      <contact_surface_layer>0.002</contact_surface_layer>
    </constraints>
  </ode>
</physics>
```

## Advanced World Building Techniques

### Procedural Environment Generation

For creating varied testing environments:

```xml
<!-- Example: Scripted world generation concept -->
<!-- This would typically be done programmatically with a world generation tool -->
<!-- But here's an example of a modular world system -->

<!-- Define modules that can be combined -->
<include filename="modules/living_room.model">
  <position>0 0 0</position>
  <rotation>0 0 0</rotation>
</include>

<include filename="modules/kitchen.model">
  <position>4 0 0</position>
  <rotation>0 0 0</rotation>
</include>

<include filename="modules/bedroom.model">
  <position>-4 0 0</position>
  <rotation>0 0 0</rotation>
</include>
```

### Conditional Elements

Adding elements based on simulation requirements:

```xml
<!-- Example: Toggleable elements for different test scenarios -->
<model name="movable_table">
  <static>false</static>  <!-- Make it moveable for testing -->
  <link name="table">
    <inertial>
      <mass>10.0</mass>  <!-- Realistic mass for humanoid interaction -->
      <inertia ixx="1" ixy="0" ixz="0" iyy="1" iyz="0" izz="1"/>
    </inertial>
    <collision name="collision">
      <geometry>
        <box>
          <size>1.0 0.7 0.8</size>
        </box>
      </geometry>
    </collision>
    <visual name="visual">
      <geometry>
        <box>
          <size>1.0 0.7 0.8</size>
        </box>
      </geometry>
    </visual>
  </link>
  
  <!-- Add grippable handles for humanoid manipulation -->
  <joint name="handle_joint" type="fixed">
    <parent>table</parent>
    <child>handle</child>
  </joint>
  
  <link name="handle">
    <collision name="handle_collision">
      <geometry>
        <cylinder>
          <radius>0.02</radius>
          <length>0.1</length>
        </cylinder>
      </geometry>
    </collision>
  </link>
</model>
```

## Humanoid-Specific Considerations

When building worlds for humanoid robots, consider:

- **Navigation Space**: Ensure corridors and doorways are wide enough for the robot
- **Step Height**: Keep level changes within the robot's capabilities
- **Furniture Height**: Position obstacles at appropriate heights for visibility
- **Surface Properties**: Create varied surfaces to test locomotion algorithms

## Summary

World building in Gazebo for humanoid robots requires careful attention to:

1. **Structural Design**: Creating realistic indoor/outdoor environments with proper scale
2. **Physics Configuration**: Setting appropriate friction, restitution, and contact properties
3. **Visual Elements**: Adding lighting and materials for sensor simulation
4. **Performance Optimization**: Balancing detail with simulation speed
5. **Humanoid Considerations**: Ensuring the environment is appropriate for humanoid navigation and interaction

These techniques form the foundation for creating sophisticated simulation environments where humanoid robots can be safely tested and validated. In the next section, we'll explore how to import and configure URDF models in Gazebo for realistic humanoid simulation.