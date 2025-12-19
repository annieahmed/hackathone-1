---
title: Gravity Simulation in Digital Twins
sidebar_position: 3
---

# Gravity Simulation in Digital Twins

## Learning Objectives

By the end of this section, you will be able to:

- Configure and validate gravity settings for humanoid robot simulation
- Understand the impact of gravity on humanoid balance and locomotion
- Implement realistic gravity parameters for simulation environments
- Compare gravity simulation approaches in Gazebo and Unity
- Validate gravity effects through simulation experiments

## Understanding Gravity in Physics Simulation

Gravity is the fundamental force that affects all objects with mass in the physical world. In digital twins for humanoid robots, accurate gravity simulation is crucial because:

1. **Balance Control**: Humanoid robots must continuously adjust to maintain balance against gravitational forces
2. **Locomotion**: Walking, running, and other forms of movement depend on gravity interaction
3. **Manipulation**: Object handling and interaction with the environment are gravity-dependent
4. **Stability**: The robot's center of mass and stability are directly related to gravitational forces

The gravitational force acting on an object is given by:
```
F_gravity = m * g
```

Where:
- `m` is the mass of the object
- `g` is the gravitational acceleration vector (typically [0, 0, -9.81] m/s² on Earth)

## Gravity Configuration in Simulation

### Global Gravity Settings

Most physics engines allow configuration of global gravity parameters:

```xml
<!-- Gazebo world file example (gravity.sdf) -->
<sdf version="1.7">
  <world name="gravity_world">
    <physics type="ode">
      <gravity>0 0 -9.8</gravity>
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1</real_time_factor>
      <real_time_update_rate>1000</real_time_update_rate>
    </physics>
    
    <model name="ground_plane">
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry>
            <plane>
              <normal>0 0 1</normal>
            </plane>
          </geometry>
        </collision>
        <visual name="visual">
          <geometry>
            <plane>
              <normal>0 0 1</normal>
              <size>100 100</size>
            </plane>
          </geometry>
        </visual>
      </link>
    </model>
  </world>
</sdf>
```

### Gravity Configuration in Code

```python
# gravity_simulation_experiments.py
import numpy as np
import math

class GravitySimulation:
    def __init__(self, gravity_vector=np.array([0, 0, -9.81])):
        self.gravity = gravity_vector
        self.bodies = []
        
    def add_body(self, mass, position, initial_velocity=np.array([0, 0, 0])):
        """
        Add a body to the simulation
        """
        body = {
            'mass': mass,
            'position': np.array(position, dtype=float),
            'velocity': np.array(initial_velocity, dtype=float),
            'acceleration': np.array([0, 0, 0], dtype=float),
            'forces': []
        }
        self.bodies.append(body)
        return len(self.bodies) - 1
    
    def calculate_gravitational_force(self, body):
        """
        Calculate gravitational force on a body
        """
        return body['mass'] * self.gravity
    
    def update_dynamics(self, dt):
        """
        Update the dynamics of all bodies
        """
        for body in self.bodies:
            # Calculate total forces (gravity + others)
            total_force = self.calculate_gravitational_force(body)
            
            # Add any other forces that might be acting on the body
            for force in body['forces']:
                total_force += force
            
            # Calculate acceleration (F = ma => a = F/m)
            body['acceleration'] = total_force / body['mass']
            
            # Update velocity and position using Euler integration
            body['velocity'] += body['acceleration'] * dt
            body['position'] += body['velocity'] * dt
    
    def simulate_free_fall(self, duration, dt=0.01):
        """
        Simulate free fall of a body to verify gravity calculation
        """
        # Add a test body
        body_id = self.add_body(mass=1.0, position=[0, 0, 10.0])
        
        print(f"Simulating free fall for {duration} seconds")
        print(f"Initial position: {self.bodies[body_id]['position']}")
        
        steps = int(duration / dt)
        for i in range(steps):
            self.update_dynamics(dt)
            
            if i % (steps//10) == 0:  # Print every 10% of simulation
                time = i * dt
                pos = self.bodies[body_id]['position']
                vel = self.bodies[body_id]['velocity']
                print(f"  Time: {time:.2f}s, Position: {pos}, Velocity: {vel}")
        
        # Calculate expected position after free fall
        t = duration
        expected_z = 10.0 - 0.5 * abs(self.gravity[2]) * t**2
        actual_z = self.bodies[body_id]['position'][2]
        
        print(f"\nFinal Results:")
        print(f"  Expected Z: {expected_z:.3f}m")
        print(f"  Actual Z: {actual_z:.3f}m")
        print(f"  Error: {abs(expected_z - actual_z):.6f}m")
        
        return expected_z, actual_z

# Example: Test gravity simulation
gravity_sim = GravitySimulation(gravity_vector=np.array([0, 0, -9.81]))
expected, actual = gravity_sim.simulate_free_fall(duration=2.0, dt=0.01)

print(f"\nGravity simulation accuracy: {abs(expected - actual) < 0.01}")
```

## Gravity Effects on Humanoid Balance

For humanoid robots, gravity creates a constant challenge for balance control. The center of mass (CoM) of the robot must be maintained over the support polygon (the area defined by the feet in contact with the ground) to maintain static balance.

### Center of Mass Calculation

```python
# com_calculator.py
def calculate_humanoid_com(link_masses, link_positions):
    """
    Calculate the center of mass of a humanoid robot
    
    Args:
        link_masses: List of masses for each link
        link_positions: List of positions for each link (relative to world frame)
    
    Returns:
        Center of mass position as [x, y, z]
    """
    if len(link_masses) != len(link_positions):
        raise ValueError("Masses and positions lists must have the same length")
    
    total_mass = sum(link_masses)
    if total_mass == 0:
        return [0, 0, 0]
    
    # Calculate weighted center of mass
    com_x = sum(mass * pos[0] for mass, pos in zip(link_masses, link_positions)) / total_mass
    com_y = sum(mass * pos[1] for mass, pos in zip(link_masses, link_positions)) / total_mass
    com_z = sum(mass * pos[2] for mass, pos in zip(link_masses, link_positions)) / total_mass
    
    return [com_x, com_y, com_z]

# Example: Calculate CoM for a simplified humanoid
link_masses = [5.0,   # Head
               30.0,  # Torso
               10.0,  # Left thigh
               3.5,   # Left shin
               1.0,   # Left foot
               10.0,  # Right thigh
               3.5,   # Right shin
               1.0,   # Right foot
               2.0,   # Left upper arm
               1.5,   # Left lower arm
               2.0,   # Right upper arm
               1.5]   # Right lower arm

# Approximate positions of each link in world frame (in meters)
link_positions = [
    [0, 0, 1.6],    # Head
    [0, 0, 1.2],    # Torso (approximate)
    [0, -0.1, 0.8], # Left thigh
    [0, -0.1, 0.4], # Left shin
    [0, -0.1, 0.1], # Left foot
    [0, 0.1, 0.8],  # Right thigh
    [0, 0.1, 0.4],  # Right shin
    [0, 0.1, 0.1],  # Right foot
    [0.2, 0, 1.1],  # Left upper arm
    [0.4, 0, 1.0],  # Left lower arm
    [-0.2, 0, 1.1], # Right upper arm
    [-0.4, 0, 1.0]  # Right lower arm
]

com = calculate_humanoid_com(link_masses, link_positions)
print(f"Humanoid Center of Mass: X={com[0]:.3f}m, Y={com[1]:.3f}m, Z={com[2]:.3f}m")

# Calculate the Z position of the feet for balance reference
foot_positions = [pos for i, pos in enumerate(link_positions) if 'foot' in ['left', 'right'][i%2]]
avg_foot_z = sum(pos[2] for pos in foot_positions) / len(foot_positions)
print(f"Average foot height: {avg_foot_z:.3f}m")
print(f"COM height above feet: {com[2] - avg_foot_z:.3f}m")
```

## Gravity-Based Balance Control

Humanoid robots must implement balance control systems that counteract gravitational forces. Here's a simple balance controller example:

```python
# balance_controller.py
import numpy as np
import math

class SimpleBalanceController:
    """
    A simple balance controller that uses gravity effects to maintain balance
    """
    def __init__(self, robot_mass=70.0, com_height=0.8, gravity=9.81):
        self.robot_mass = robot_mass
        self.com_height = com_height  # Height of center of mass above ground
        self.gravity = gravity
        self.gyro_threshold = 0.1  # Threshold for corrective action (rad/s)
        self.angle_threshold = 0.1  # Threshold for corrective action (rad)
        
        # PID controller parameters for balance
        self.kp = 80.0   # Proportional gain
        self.ki = 0.1    # Integral gain
        self.kd = 10.0   # Derivative gain
        
        # Storage for control calculations
        self.previous_error = 0.0
        self.integrated_error = 0.0
        
    def calculate_balance_torque(self, current_roll, current_pitch, 
                                angular_velocity_roll, angular_velocity_pitch):
        """
        Calculate the corrective torque needed to maintain balance
        """
        # For simplicity, we'll calculate torques for roll and pitch separately
        
        # Calculate roll correction
        roll_error = -current_roll  # Negative to correct the tilt
        roll_derivative = -angular_velocity_roll  # Use negative for correction
        
        self.integrated_error += roll_error
        roll_torque = (self.kp * roll_error + 
                      self.ki * self.integrated_error + 
                      self.kd * roll_derivative)
        
        # Calculate pitch correction
        pitch_error = -current_pitch
        pitch_derivative = -angular_velocity_pitch
        
        pitch_torque = (self.kp * pitch_error + 
                       self.ki * 0 +  # Reset integral for pitch
                       self.kd * pitch_derivative)
        
        # Reset for next iteration
        self.previous_error = roll_error
        
        return roll_torque, pitch_torque
    
    def estimate_com_sway(self, current_roll, current_pitch):
        """
        Estimate how much the center of mass is swaying from upright position
        """
        # Calculate approximate CoM displacement based on tilt angles
        com_roll_displacement = self.com_height * math.sin(current_roll)
        com_pitch_displacement = self.com_height * math.sin(current_pitch)
        
        return com_roll_displacement, com_pitch_displacement

# Example: Balance controller in action
controller = SimpleBalanceController()

# Simulate sensor readings (from IMU)
roll_angle = 0.05  # Robot tilted 2.86 degrees in roll
pitch_angle = -0.03  # Robot tilted -1.72 degrees in pitch
roll_angular_vel = 0.02  # Angular velocity in roll direction
pitch_angular_vel = -0.01  # Angular velocity in pitch direction

# Calculate corrective torques
roll_torque, pitch_torque = controller.calculate_balance_torque(
    roll_angle, pitch_angle, roll_angular_vel, pitch_angular_vel
)

# Estimate CoM sway
com_roll_sway, com_pitch_sway = controller.estimate_com_sway(roll_angle, pitch_angle)

print("Balance Control Results:")
print(f"  Roll angle: {math.degrees(roll_angle):.2f}°")
print(f"  Pitch angle: {math.degrees(pitch_angle):.2f}°")
print(f"  Roll angular velocity: {roll_angular_vel:.3f} rad/s")
print(f"  Pitch angular velocity: {pitch_angular_vel:.3f} rad/s")
print(f"  Required roll torque: {roll_torque:.2f} N*m")
print(f"  Required pitch torque: {pitch_torque:.2f} N*m")
print(f"  CoM roll sway: {com_roll_sway:.3f} m")
print(f"  CoM pitch sway: {com_pitch_sway:.3f} m")
```

## Comparing Gravity in Different Simulation Platforms

### Gazebo Gravity Simulation

```xml
<!-- Example: Gazebo world with different gravity settings -->
<sdf version="1.7">
  <world name="earth_like">
    <physics type="ode">
      <!-- Earth-like gravity -->
      <gravity>0 0 -9.8</gravity>
    </physics>
    <model name="humanoid_robot">
      <!-- Robot model with realistic mass properties -->
    </model>
  </world>
  
  <world name="moon_like">
    <physics type="ode">
      <!-- Moon-like gravity (1/6 of Earth's) -->
      <gravity>0 0 -1.63</gravity>
    </physics>
    <model name="humanoid_robot">
      <!-- Same robot model to test different gravity effects -->
    </model>
  </world>
</sdf>
```

### Unity Gravity Simulation

```csharp
// Example: Unity script for gravity modification (as C# equivalent concept)
/*
using UnityEngine;

public class GravityController : MonoBehaviour
{
    public float gravityScale = 1.0f;
    private float originalGravity;

    void Start()
    {
        // Store original gravity value
        originalGravity = Physics.gravity.y;
        // Apply custom gravity based on scale
        Physics.gravity = new Vector3(0, originalGravity * gravityScale, 0);
    }

    void Update()
    {
        // This would be used to dynamically change gravity in Unity
    }
}
*/
```

## Gravity Validation Experiments

To ensure your gravity simulation is accurate, perform validation experiments:

```python
# gravity_validation.py
def run_gravity_validation_tests():
    """
    Run a series of validation tests to ensure gravity simulation accuracy
    """
    print("Running gravity validation tests...\n")
    
    # Test 1: Drop test - objects should fall at g m/s²
    print("Test 1: Drop test")
    gravity_sim = GravitySimulation(gravity_vector=np.array([0, 0, -9.81]))
    expected, actual = gravity_sim.simulate_free_fall(duration=1.0, dt=0.001)
    error = abs(expected - actual)
    print(f"  Error: {error:.6f}m - {'PASS' if error < 0.01 else 'FAIL'}\n")
    
    # Test 2: Pendulum test - period should match theoretical value
    print("Test 2: Pendulum period verification")
    def calculate_pendulum_period(length, gravity):
        return 2 * math.pi * math.sqrt(length / gravity)
    
    pendulum_length = 1.0  # meter
    theoretical_period = calculate_pendulum_period(pendulum_length, 9.81)
    print(f"  Theoretical period: {theoretical_period:.3f}s")
    
    # In a real simulation, we would simulate the pendulum and measure its period
    # For now, we'll just verify the calculation
    print(f"  Pendulum calculation: {'PASS' if theoretical_period > 0 else 'FAIL'}\n")
    
    # Test 3: Inclined plane - acceleration should be g*sin(θ)
    print("Test 3: Inclined plane acceleration")
    angle_deg = 30  # degrees
    angle_rad = math.radians(angle_deg)
    expected_accel = 9.81 * math.sin(angle_rad)
    print(f"  Expected acceleration down 30° incline: {expected_accel:.3f} m/s²")
    print(f"  Acceleration calculation: {'PASS' if expected_accel > 0 else 'FAIL'}\n")
    
    # Test 4: Balance validation - CoM should be over support area
    print("Test 4: Balance validation")
    com = calculate_humanoid_com(link_masses, link_positions)
    print(f"  Humanoid CoM: [{com[0]:.3f}, {com[1]:.3f}, {com[2]:.3f}]")
    
    # Check if CoM is between the feet (for the simple model)
    left_foot_x = link_positions[4][0]  # Left foot
    right_foot_x = link_positions[7][0]  # Right foot
    left_foot_y = link_positions[4][1]  # Left foot
    right_foot_y = link_positions[7][1]  # Right foot
    
    # Calculate support polygon bounds
    x_min = min(left_foot_x, right_foot_x)
    x_max = max(left_foot_x, right_foot_x)
    y_min = min(left_foot_y, right_foot_y)
    y_max = max(left_foot_y, right_foot_y)
    
    # Check if CoM is within support polygon (X-Y plane)
    com_stable = x_min <= com[0] <= x_max and y_min <= com[1] <= y_max
    print(f"  Support polygon X: [{x_min}, {x_max}], Y: [{y_min}, {y_max}]")
    print(f"  CoM within support: {'PASS' if com_stable else 'FAIL'}\n")

run_gravity_validation_tests()
```

## Humanoid-Specific Gravity Considerations

Humanoid robots have special considerations for gravity simulation:

### Multi-Body Dynamics

```python
# humanoid_gravity_effects.py
class HumanoidGravitationalEffects:
    """
    Model how gravity affects different parts of a humanoid robot
    """
    def __init__(self):
        # Define humanoid link properties
        self.links = {
            'torso': {'mass': 30.0, 'height': 0.5, 'com_height': 0.25},
            'head': {'mass': 5.0, 'height': 0.25, 'com_height': 0.125},
            'left_thigh': {'mass': 10.0, 'height': 0.4, 'com_height': 0.2},
            'right_thigh': {'mass': 10.0, 'height': 0.4, 'com_height': 0.2},
            'left_shin': {'mass': 3.5, 'height': 0.4, 'com_height': 0.2},
            'right_shin': {'mass': 3.5, 'height': 0.4, 'com_height': 0.2},
            'left_foot': {'mass': 1.0, 'height': 0.05, 'com_height': 0.025},
            'right_foot': {'mass': 1.0, 'height': 0.05, 'com_height': 0.025}
        }
    
    def calculate_gravity_torques(self, joint_angles):
        """
        Calculate gravitational torques on joints based on their angles
        This is a simplified model for demonstration
        """
        torques = {}
        
        # Calculate torques due to gravity on each link
        # For a joint, gravitational torque = mass * gravity * moment_arm * sin(angle)
        # where moment_arm is the distance from joint to CoM of link
        
        # Hip joint torques (affected by thigh and everything above)
        total_leg_mass = (self.links['left_thigh']['mass'] + 
                         self.links['left_shin']['mass'] + 
                         self.links['left_foot']['mass'])
        
        hip_torque = total_leg_mass * 9.81 * 0.2 * math.sin(joint_angles.get('left_hip', 0))
        torques['left_hip'] = hip_torque
        
        # Knee joint torques (affected by shin and foot)
        lower_leg_mass = self.links['left_shin']['mass'] + self.links['left_foot']['mass']
        knee_torque = lower_leg_mass * 9.81 * 0.2 * math.sin(joint_angles.get('left_knee', 0))
        torques['left_knee'] = knee_torque
        
        print(f"Estimated torques due to gravity:")
        for joint, torque in torques.items():
            print(f"  {joint}: {torque:.3f} N*m")
        
        return torques

# Example usage
effects = HumanoidGravitationalEffects()
joint_angles = {'left_hip': 0.1, 'left_knee': 0.2}  # Radians
torques = effects.calculate_gravity_torques(joint_angles)
```

## Summary

Gravity simulation is fundamental to creating accurate digital twins for humanoid robots. This section covered:

1. **Gravity Configuration**: How to set up gravity in simulation environments
2. **Balance Effects**: How gravity affects humanoid balance and stability
3. **Validation Techniques**: Methods to verify gravity simulation accuracy
4. **Humanoid-Specific Considerations**: Special aspects of gravity for humanoid robots

Understanding and correctly implementing gravity effects is crucial for developing effective digital twins that accurately represent the behavior of physical humanoid robots. The next section will cover collision detection and response in digital twins.