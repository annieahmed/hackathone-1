---
title: Physics Parameter Configuration for Humanoid Simulation
sidebar_position: 10
---

# Physics Parameter Configuration for Humanoid Simulation

## Learning Objectives

By the end of this section, you will be able to:

- Configure physics parameters for realistic humanoid locomotion
- Set appropriate joint dynamics and constraints
- Optimize mass and inertia properties for stable simulation
- Configure ground contact and friction parameters
- Troubleshoot common physics-related simulation issues

## Understanding Physics in Gazebo

Gazebo uses a physics engine (typically ODE, Bullet, or Dart) to simulate real-world physics. For humanoid robots, accurate physics simulation is crucial for:

- **Balance Control**: The robot must be able to maintain stability
- **Locomotion**: Walking, running, and other forms of movement
- **Interaction**: Manipulation of objects and environment interaction
- **Control Validation**: Testing controllers in realistic conditions

### Physics Engine Configuration

The global physics parameters in Gazebo affect how all objects interact:

```xml
<!-- Example: Physics configuration optimized for humanoid simulation -->
<physics type="ode">
  <gravity>0 0 -9.8</gravity>  <!-- Standard Earth gravity -->
  <max_step_size>0.001</max_step_size>  <!-- Small step for accuracy -->
  <real_time_factor>1</real_time_factor>  <!-- Real-time simulation -->
  <real_time_update_rate>1000</real_time_update_rate>  <!-- High update rate -->
  
  <ode>
    <solver>
      <type>quick</type>  <!-- Fast but stable solver -->
      <iters>100</iters>  <!-- More iterations for accuracy -->
      <sor>1.3</sor>      <!-- Successive over-relaxation parameter -->
    </solver>
    
    <constraints>
      <cfm>0.000001</cfm>    <!-- Constraint Force Mixing -->
      <erp>0.2</erp>        <!-- Error Reduction Parameter -->
      <contact_max_correcting_vel>100.0</contact_max_correcting_vel>
      <contact_surface_layer>0.001</contact_surface_layer>
    </constraints>
  </ode>
</physics>
```

### Key Physics Parameters for Humanoid Robots

1. **Time Step**: Smaller time steps provide more accurate simulation but require more computation
2. **Solver Iterations**: More iterations lead to more stable constraints but greater computational cost
3. **CFM (Constraint Force Mixing)**: Lower values provide more accurate constraints
4. **ERP (Error Reduction Parameter)**: Controls how quickly constraint errors are corrected

## Mass and Inertia Configuration

### Understanding Mass Properties

For humanoid robots, accurate mass distribution is critical for realistic dynamics:

```xml
<!-- Example: Mass properties for different humanoid body parts -->
<link name="torso">
  <inertial>
    <mass value="15.0"/>  <!-- Realistic mass for torso -->
    <!-- Inertia tensor for a box-like torso -->
    <inertia 
      ixx="0.2" ixy="0.0" ixz="0.0" 
      iyy="0.4" iyz="0.0" 
      izz="0.3"/>
  </inertial>
</link>

<link name="head">
  <inertial>
    <mass value="3.0"/>  <!-- Realistic head mass -->
    <!-- Inertia tensor for a spherical head -->
    <inertia 
      ixx="0.01" ixy="0.0" ixz="0.0" 
      iyy="0.01" iyz="0.0" 
      izz="0.01"/>
  </inertial>
</link>

<link name="upper_arm">
  <inertial>
    <mass value="2.0"/>  <!-- Realistic arm mass -->
    <!-- Inertia tensor for a cylindrical arm -->
    <inertia 
      ixx="0.02" ixy="0.0" ixz="0.0" 
      iyy="0.02" iyz="0.0" 
      izz="0.002"/>
  </inertial>
</link>

<link name="thigh">
  <inertial>
    <mass value="5.0"/>  <!-- Realistic leg mass -->
    <!-- Inertia tensor for a cylindrical thigh -->
    <inertia 
      ixx="0.08" ixy="0.0" ixz="0.0" 
      iyy="0.08" iyz="0.0" 
      izz="0.01"/>
  </inertial>
</link>
```

### Calculating Inertias

For different geometric shapes, you can calculate inertias using standard formulas:

```python
# Example: Calculating inertia tensors for different shapes
import math

def calculate_box_inertia(mass, width, height, depth):
    """
    Calculate inertia tensor for a box
    Ixx = 1/12 * m * (h² + d²)
    Iyy = 1/12 * m * (w² + d²)
    Izz = 1/12 * m * (w² + h²)
    """
    ixx = (1/12) * mass * (height**2 + depth**2)
    iyy = (1/12) * mass * (width**2 + depth**2)
    izz = (1/12) * mass * (width**2 + height**2)
    
    return ixx, iyy, izz

def calculate_cylinder_inertia(mass, radius, length):
    """
    Calculate inertia tensor for a cylinder
    Ixx = Iyy = 1/12 * m * (3*r² + h²)
    Izz = 1/2 * m * r²
    """
    ixx = (1/12) * mass * (3 * radius**2 + length**2)
    iyy = ixx  # Symmetric about x and y
    izz = (1/2) * mass * radius**2
    
    return ixx, iyy, izz

def calculate_sphere_inertia(mass, radius):
    """
    Calculate inertia tensor for a sphere
    Ixx = Iyy = Izz = 2/5 * m * r²
    """
    ixx = (2/5) * mass * radius**2
    iyy = ixx
    izz = ixx
    
    return ixx, iyy, izz

# Example calculations for humanoid parts
torso_mass = 15.0
torso_dims = [0.3, 0.2, 0.5]  # width, depth, height
torso_inertias = calculate_box_inertia(torso_mass, *torso_dims)
print(f"Torso inertias: Ixx={torso_inertias[0]:.3f}, Iyy={torso_inertias[1]:.3f}, Izz={torso_inertias[2]:.3f}")

thigh_mass = 5.0
thigh_radius = 0.06
thigh_length = 0.4
thigh_inertias = calculate_cylinder_inertia(thigh_mass, thigh_radius, thigh_length)
print(f"Thigh inertias: Ixx={thigh_inertias[0]:.3f}, Iyy={thigh_inertias[1]:.3f}, Izz={thigh_inertias[2]:.3f}")

head_mass = 3.0
head_radius = 0.1
head_inertias = calculate_sphere_inertia(head_mass, head_radius)
print(f"Head inertias: Ixx={head_inertias[0]:.3f}, Iyy={head_inertias[1]:.3f}, Izz={head_inertias[2]:.3f}")
```

## Joint Dynamics Configuration

### Joint Damping and Friction

Proper joint dynamics are essential for realistic humanoid movement:

```xml
<!-- Example: Different joint dynamics for various humanoid joints -->
<joint name="hip_joint" type="revolute">
  <parent link="torso"/>
  <child link="thigh"/>
  <origin xyz="0 -0.1 -0.2" rpy="0 0 0"/>
  <axis xyz="0 0 1"/>
  <limit lower="-1.57" upper="1.57" effort="100.0" velocity="1.0"/>
  <!-- Higher damping for larger joints to prevent oscillation -->
  <dynamics damping="2.0" friction="0.5"/>
</joint>

<joint name="knee_joint" type="revolute">
  <parent link="thigh"/>
  <child link="shin"/>
  <origin xyz="0 0 -0.4" rpy="0 0 0"/>
  <axis xyz="0 1 0"/>
  <limit lower="0" upper="2.35" effort="100.0" velocity="1.0"/>
  <!-- Moderate damping -->
  <dynamics damping="1.5" friction="0.3"/>
</joint>

<joint name="ankle_joint" type="revolute">
  <parent link="shin"/>
  <child link="foot"/>
  <origin xyz="0 0 -0.4" rpy="0 0 0"/>
  <axis xyz="0 0 1"/>
  <limit lower="-0.78" upper="0.78" effort="50.0" velocity="1.0"/>
  <!-- Lower damping for more responsive movement -->
  <dynamics damping="0.8" friction="0.2"/>
</joint>

<joint name="shoulder_joint" type="revolute">
  <parent link="torso"/>
  <child link="upper_arm"/>
  <origin xyz="0.2 0.1 0.3" rpy="0 0 0"/>
  <axis xyz="0 1 0"/>
  <limit lower="-1.57" upper="1.57" effort="50.0" velocity="1.0"/>
  <!-- Appropriate damping for arm joints -->
  <dynamics damping="1.2" friction="0.4"/>
</joint>

<joint name="elbow_joint" type="revolute">
  <parent link="upper_arm"/>
  <child link="forearm"/>
  <origin xyz="0 0 -0.3" rpy="0 0 0"/>
  <axis xyz="0 0 1"/>
  <limit lower="-2.0" upper="0.0" effort="30.0" velocity="1.0"/>
  <!-- Lower damping for more flexible arm movement -->
  <dynamics damping="0.5" friction="0.1"/>
</joint>
```

### Joint Limits and Safety

Proper joint limits prevent destructive movements:

```xml
<!-- Example: Safe joint limits considering humanoid anatomy -->
<joint name="hip_yaw_joint" type="revolute">
  <parent link="torso"/>
  <child link="thigh"/>
  <origin xyz="0 -0.1 -0.2" rpy="0 0 0"/>
  <axis xyz="0 0 1"/>
  <!-- Conservative limits based on human hip range -->
  <limit lower="-0.78" upper="0.78" effort="100.0" velocity="1.0"/>
  <dynamics damping="2.0" friction="0.5"/>
</joint>

<joint name="knee_joint" type="revolute">
  <parent link="thigh"/>
  <child link="shin"/>
  <origin xyz="0 0 -0.4" rpy="0 0 0"/>
  <axis xyz="0 1 0"/>
  <!-- Human-like knee limits (only flexion, no extension) -->
  <limit lower="0" upper="2.35" effort="100.0" velocity="1.0"/>
  <dynamics damping="1.5" friction="0.3"/>
</joint>

<joint name="shoulder_pitch_joint" type="revolute">
  <parent link="torso"/>
  <child link="upper_arm"/>
  <origin xyz="0.2 0.1 0.3" rpy="0 0 0"/>
  <axis xyz="1 0 0"/>
  <!-- Human-like shoulder limits -->
  <limit lower="-2.0" upper="1.5" effort="50.0" velocity="1.0"/>
  <dynamics damping="1.0" friction="0.2"/>
</joint>
```

## Ground Contact Configuration

### Contact Parameters for Stability

Ground contact parameters are critical for humanoid balance:

```xml
<!-- Example: Ground plane contact properties optimized for humanoid walking -->
<gazebo reference="ground_plane">
  <surface>
    <friction>
      <ode>
        <!-- High friction coefficient for stable walking -->
        <mu>0.8</mu>
        <mu2>0.8</mu2>
        <fdir1>0 0 0</fdir1>  <!-- Friction direction (0 0 0 means isotropic) -->
        <slip1>0.0</slip1>    <!-- Primary slip coefficient -->
        <slip2>0.0</slip2>    <!-- Secondary slip coefficient -->
      </ode>
      <torsional>
        <!-- Torsional friction properties -->
        <coefficient>1.0</coefficient>
        <patch_radius>0.01</patch_radius>
        <surface_radius>0.01</surface_radius>
        <use_patch_radius>false</use_patch_radius>
        <ode>
          <slip>0.0</slip>
        </ode>
      </torsional>
    </friction>
    
    <bounce>
      <!-- Low restitution for minimal bouncing -->
      <restitution_coefficient>0.1</restitution_coefficient>
      <threshold>10000</threshold>
    </bounce>
    
    <contact>
      <ode>
        <!-- Contact parameters for stable contact -->
        <soft_cfm>0.0</soft_cfm>      <!-- Contact constraint force mixing -->
        <soft_erp>0.2</soft_erp>      <!-- Contact error reduction parameter -->
        <kp>100000000.0</kp>          <!-- Contact stiffness -->
        <kd>100.0</kd>                <!-- Contact damping -->
        <max_vel>100.0</max_vel>      <!-- Maximum contact velocity -->
        <min_depth>0.001</min_depth>  <!-- Minimum contact depth -->
      </ode>
    </contact>
  </surface>
</gazebo>
```

### Foot Contact Configuration

Proper foot contact parameters help with walking stability:

```xml
<!-- Example: Foot contact configuration -->
<gazebo reference="left_foot">
  <surface>
    <friction>
      <ode>
        <!-- High friction for good grip -->
        <mu>0.9</mu>
        <mu2>0.9</mu2>
      </ode>
    </friction>
    
    <contact>
      <ode>
        <!-- Firm contact for stable stance -->
        <soft_cfm>0.0</soft_cfm>
        <soft_erp>0.1</soft_erp>  <!-- Slightly lower ERP for feet -->
        <kp>10000000.0</kp>       <!-- High stiffness for solid contact -->
        <kd>100.0</kd>
        <max_vel>10.0</max_vel>   <!-- Lower max velocity to prevent sliding -->
        <min_depth>0.001</min_depth>
      </ode>
    </contact>
  </surface>
  
  <!-- Add contact sensor to detect ground contact -->
  <sensor name="left_foot_contact" type="contact">
    <always_on>true</always_on>
    <update_rate>100</update_rate>
    <contact>
      <collision>left_foot_collision</collision>
    </contact>
    <plugin name="left_foot_contact_plugin" filename="libgazebo_ros_bumper.so">
      <alwaysOn>true</alwaysOn>
      <topicName>/simple_humanoid/left_foot/contacts</topicName>
      <frameName>left_foot</frameName>
    </plugin>
  </sensor>
</gazebo>

<gazebo reference="right_foot">
  <surface>
    <friction>
      <ode>
        <mu>0.9</mu>
        <mu2>0.9</mu2>
      </ode>
    </friction>
    
    <contact>
      <ode>
        <soft_cfm>0.0</soft_cfm>
        <soft_erp>0.1</soft_erp>
        <kp>10000000.0</kp>
        <kd>100.0</kd>
        <max_vel>10.0</max_vel>
        <min_depth>0.001</min_depth>
      </ode>
    </contact>
  </surface>
  
  <!-- Add contact sensor to detect ground contact -->
  <sensor name="right_foot_contact" type="contact">
    <always_on>true</always_on>
    <update_rate>100</update_rate>
    <contact>
      <collision>right_foot_collision</collision>
    </contact>
    <plugin name="right_foot_contact_plugin" filename="libgazebo_ros_bumper.so">
      <alwaysOn>true</alwaysOn>
      <topicName>/simple_humanoid/right_foot/contacts</topicName>
      <frameName>right_foot</frameName>
    </plugin>
  </sensor>
</gazebo>
```

## Controller Integration with Physics

### PID Controller Parameters

Properly tuned PID controllers work with physics simulation:

```xml
<!-- Example: Controller configuration for humanoid joints -->
<!-- This would typically be in a separate YAML file -->
<!--
simple_humanoid:
  # Joint state controller
  joint_state_controller:
    type: joint_state_controller/JointStateController
    publish_rate: 50
  
  # Position controllers for each joint group
  left_leg_controller:
    type: position_controllers/JointTrajectoryController
    joints:
      - left_hip_joint
      - left_knee_joint
      - left_ankle_joint
    constraints:
      goal_time: 0.6
      stopped_velocity_tolerance: 0.05
      left_hip_joint: {trajectory: 0.05, goal: 0.02}
      left_knee_joint: {trajectory: 0.05, goal: 0.02}
      left_ankle_joint: {trajectory: 0.05, goal: 0.02}
    stop_trajectory_duration: 0.5
    state_publish_rate:  25
    action_monitor_rate: 10

  right_leg_controller:
    type: position_controllers/JointTrajectoryController
    joints:
      - right_hip_joint
      - right_knee_joint
      - right_ankle_joint
    constraints:
      goal_time: 0.6
      stopped_velocity_tolerance: 0.05
      right_hip_joint: {trajectory: 0.05, goal: 0.02}
      right_knee_joint: {trajectory: 0.05, goal: 0.02}
      right_ankle_joint: {trajectory: 0.05, goal: 0.02}
    stop_trajectory_duration: 0.5
    state_publish_rate:  25
    action_monitor_rate: 10

  torso_controller:
    type: position_controllers/JointTrajectoryController
    joints:
      - neck_joint
    constraints:
      goal_time: 0.6
      stopped_velocity_tolerance: 0.05
      neck_joint: {trajectory: 0.05, goal: 0.02}
    stop_trajectory_duration: 0.5
    state_publish_rate:  25
    action_monitor_rate: 10
-->
```

### Physics-Controller Coordination

The physics simulation and controllers must be coordinated:

```xml
<!-- Ensure the physics update rate matches controller expectations -->
<physics type="ode">
  <max_step_size>0.001</max_step_size>  <!-- 1ms physics step -->
  <real_time_update_rate>1000</real_time_update_rate>
  <!-- Other physics parameters -->
</physics>

<!-- In controller YAML, set appropriate rates -->
<!-- publish_rate: 50  (20ms updates) -->
<!-- action_monitor_rate: 10 -->
```

## Performance Optimization

### Physics Parameter Tuning

Finding the right balance between accuracy and performance:

```xml
<!-- Performance-optimized physics configuration -->
<physics type="ode">
  <gravity>0 0 -9.8</gravity>
  <!-- Slightly larger time step for performance -->
  <max_step_size>0.002</max_step_size>  
  <real_time_factor>1</real_time_factor>
  <!-- Balance update rate with complexity -->
  <real_time_update_rate>500</real_time_update_rate>
  
  <ode>
    <solver>
      <type>quick</type>
      <!-- Balance iterations between stability and speed -->
      <iters>20</iters>
      <sor>1.3</sor>
    </solver>
    
    <constraints>
      <!-- Slightly higher CFM for better performance -->
      <cfm>0.0001</cfm>
      <!-- Standard ERP value -->
      <erp>0.2</erp>
      <contact_max_correcting_vel>100.0</contact_max_correcting_vel>
      <!-- Appropriate surface layer for contact stability -->
      <contact_surface_layer>0.002</contact_surface_layer>
    </constraints>
  </ode>
</physics>
```

### Simplified Collision Models

Use simplified models for better performance:

```xml
<!-- Use primitive shapes for collision instead of complex meshes -->
<link name="complex_visual_element">
  <visual>
    <!-- Detailed visual model -->
    <geometry>
      <mesh>
        <uri>model://detailed_geometry.dae</uri>
      </mesh>
    </geometry>
  </visual>
  <collision>
    <!-- Simplified collision model -->
    <geometry>
      <box>
        <size>0.3 0.2 0.4</size>
      </box>
    </geometry>
  </collision>
  <inertial>
    <!-- Inertia based on simplified geometry -->
    <mass value="1.0"/>
    <inertia ixx="0.02" ixy="0.0" ixz="0.0" iyy="0.03" iyz="0.0" izz="0.01"/>
  </inertial>
</link>
```

## Troubleshooting Physics Issues

### Common Problems and Solutions

#### Problem 1: Robot Falls Over Immediately

```xml
<!-- PROBLEM: Robot is unstable -->
<link name="unstable_part">
  <inertial>
    <mass value="0.01"/>  <!-- Too small mass -->
    <inertia ixx="0.00001" ixy="0" ixz="0" iyy="0.00001" iyz="0" izz="0.00001"/>  <!-- Too small inertia -->
  </inertial>
</link>

<!-- SOLUTION: Use appropriate mass and inertia -->
<link name="stable_part">
  <inertial>
    <mass value="2.0"/>  <!-- Realistic mass -->
    <!-- Properly calculated inertia tensor -->
    <inertia 
      ixx="0.05" ixy="0.0" ixz="0.0" 
      iyy="0.05" iyz="0.0" 
      izz="0.01"/>
  </inertial>
</link>
```

#### Problem 2: Joints Oscillate Violently

```xml
<!-- PROBLEM: Insufficient damping causes oscillation -->
<joint name="oscillating_joint" type="revolute">
  <dynamics damping="0.0" friction="0.0"/>  <!-- No damping -->
</joint>

<!-- SOLUTION: Add appropriate damping -->
<joint name="stable_joint" type="revolute">
  <dynamics damping="2.0" friction="0.5"/>  <!-- Appropriate damping -->
</joint>
```

#### Problem 3: Robot Sinks into Ground or Bounces Excessively

```xml
<!-- PROBLEM: Poor ground contact settings -->
<gazebo reference="ground_plane">
  <surface>
    <contact>
      <ode>
        <soft_erp>0.9</soft_erp>  <!-- Too high ERP causes bouncing -->
        <kp>100000.0</kp>         <!-- Too low stiffness causes sinking -->
      </ode>
    </contact>
  </surface>
</gazebo>

<!-- SOLUTION: Proper contact parameters -->
<gazebo reference="ground_plane">
  <surface>
    <contact>
      <ode>
        <soft_erp>0.2</soft_erp>   <!-- Balanced ERP -->
        <kp>100000000.0</kp>       <!-- High stiffness for solid contact -->
        <kd>100.0</kd>             <!-- Appropriate damping -->
        <max_vel>100.0</max_vel>
        <min_depth>0.001</min_depth>
      </ode>
    </contact>
  </surface>
</gazebo>
```

## Validation and Testing

### Physics Validation Checklist

```python
# Example: Physics validation script
def validate_physics_model(robot_urdf):
    """
    Validate physics properties of a humanoid model
    """
    checks = []
    
    # Check 1: Mass distribution
    print("Checking mass distribution...")
    for link in robot_urdf.links:
        mass = link.mass
        if mass <= 0:
            checks.append((f"Link {link.name}", "FAIL", "Mass <= 0"))
        elif mass < 0.01:
            checks.append((f"Link {link.name}", "WARNING", f"Very low mass: {mass}"))
        else:
            checks.append((f"Link {link.name}", "PASS", f"Mass: {mass}"))
    
    # Check 2: Inertia validity
    print("Checking inertia tensors...")
    for link in robot_urdf.links:
        inertia = link.inertia
        # Check if diagonal elements are positive
        if inertia.ixx <= 0 or inertia.iyy <= 0 or inertia.izz <= 0:
            checks.append((f"Link {link.name}", "FAIL", "Inertia diagonal elements <= 0"))
        # Check if diagonal elements satisfy triangle inequality
        elif not (inertia.ixx + inertia.iyy >= inertia.izz and
                  inertia.iyy + inertia.izz >= inertia.ixx and
                  inertia.izz + inertia.ixx >= inertia.iyy):
            checks.append((f"Link {link.name}", "FAIL", "Inertia doesn't satisfy triangle inequality"))
        else:
            checks.append((f"Link {link.name}", "PASS", "Valid inertia"))
    
    # Check 3: Joint limits
    print("Checking joint limits...")
    for joint in robot_urdf.joints:
        limit = joint.limit
        if limit is not None:
            if limit.lower >= limit.upper:
                checks.append((f"Joint {joint.name}", "FAIL", "Invalid joint limits"))
            elif limit.effort == 0:
                checks.append((f"Joint {joint.name}", "WARNING", "Joint effort limit = 0"))
            elif limit.velocity == 0:
                checks.append((f"Joint {joint.name}", "WARNING", "Joint velocity limit = 0"))
            else:
                checks.append((f"Joint {joint.name}", "PASS", "Valid limits"))
        else:
            checks.append((f"Joint {joint.name}", "WARNING", "No limits defined"))
    
    return checks

# Usage example:
# validation_results = validate_physics_model(your_robot_urdf)
# for item, status, message in validation_results:
#     print(f"{item}: {status} - {message}")
```

## Advanced Physics Configuration

### Custom Contact Materials

For specialized surface interactions:

```xml
<!-- Example: Custom material for special surface -->
<gazebo reference="special_surface">
  <surface>
    <friction>
      <ode>
        <mu>0.1</mu>   <!-- Low friction for ice-like surface -->
        <mu2>0.1</mu2>
      </ode>
    </friction>
    <bounce>
      <restitution_coefficient>0.8</restitution_coefficient>  <!-- Bouncy surface -->
      <threshold>10</threshold>
    </bounce>
  </surface>
</gazebo>
```

### Aerodynamic Effects (Optional)

For high-speed motion simulation:

```xml
<!-- Example: Add aerodynamic properties (not standard in Gazebo) -->
<!-- This would require a custom plugin -->
<gazebo reference="torso">
  <plugin name="aerodynamics" filename="lib_aerodynamics.so">
    <drag_coefficient>1.2</drag_coefficient>
    <reference_area>0.5</reference_area>
  </plugin>
</gazebo>
```

## Summary

Proper physics parameter configuration is essential for realistic humanoid simulation:

1. **Mass and Inertia**: Accurate values based on real-world properties
2. **Joint Dynamics**: Appropriate damping and friction values
3. **Ground Contact**: Proper friction and contact parameters for stable walking
4. **Performance**: Balance between accuracy and computational efficiency
5. **Validation**: Regular checks to ensure model stability and realism

With properly configured physics parameters, your humanoid robot will behave in a realistic and predictable manner in simulation, making it a valuable tool for control development and validation.

In the next section, we'll explore how to configure LiDAR, depth cameras, and IMU sensors in Gazebo for humanoid robots.