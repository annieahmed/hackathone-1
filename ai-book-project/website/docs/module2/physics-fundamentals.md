---
title: Physics Simulation Fundamentals for Digital Twins
sidebar_position: 2
---

# Physics Simulation Fundamentals for Digital Twins

## Learning Objectives

By the end of this section, you will be able to:

- Understand the core principles of physics simulation in digital twins
- Implement gravity simulation for humanoid robots
- Configure collision detection and response parameters
- Model environmental physics for humanoid interaction
- Validate physics simulation accuracy in both Gazebo and Unity

## Core Principles of Physics Simulation

Physics simulation in digital twins relies on mathematical models that approximate real-world physics. For humanoid robots, the simulation must accurately represent:

### Rigid Body Dynamics

Rigid body dynamics describe the motion of solid objects under the influence of forces and torques. The core equations are:

```
F = m * a    (Force equals mass times acceleration)
τ = I * α    (Torque equals moment of inertia times angular acceleration)
```

For humanoid robots, each link (limb segment) is treated as a rigid body with mass, center of mass, and inertia properties.

### Integration Methods

Physics simulations update the state of objects over time using numerical integration. Common methods include:

- **Euler Integration**: Simple but can be unstable for complex systems
- **Runge-Kutta (RK4)**: More accurate but computationally expensive
- **Semi-implicit Euler**: Balance between stability and speed, often used in game physics

## Gravity Simulation Implementation

Gravity simulation is fundamental for humanoid robots. Let's look at how to implement and configure gravity in simulation:

```python
# gravity_simulation.py - Example physics simulation setup
import numpy as np
import math

class PhysicsSimulator:
    def __init__(self, gravity=9.81):
        self.gravity = gravity  # m/s^2
        self.objects = []  # List of simulated objects
        self.time_step = 0.001  # 1ms time step

    def add_rigid_body(self, mass, position, velocity, inertia_tensor):
        """
        Add a rigid body to the simulation
        """
        body = {
            'mass': mass,
            'position': np.array(position, dtype=float),
            'velocity': np.array(velocity, dtype=float),
            'inertia_tensor': np.array(inertia_tensor, dtype=float),
            'forces': np.array([0.0, 0.0, 0.0], dtype=float),
            'torques': np.array([0.0, 0.0, 0.0], dtype=float)
        }
        self.objects.append(body)
        return len(self.objects) - 1

    def apply_gravity(self):
        """
        Apply gravitational force to all objects
        """
        for obj in self.objects:
            # F_gravity = m * g (applied in negative Z direction)
            gravity_force = np.array([0.0, 0.0, -obj['mass'] * self.gravity])
            obj['forces'] += gravity_force

    def update_physics(self):
        """
        Update all objects using physics integration
        """
        self.apply_gravity()
        
        for obj in self.objects:
            # Apply forces to update velocity and position
            acceleration = obj['forces'] / obj['mass']
            obj['velocity'] += acceleration * self.time_step
            obj['position'] += obj['velocity'] * self.time_step
            
            # Reset forces for next iteration
            obj['forces'] = np.array([0.0, 0.0, 0.0])

# Example usage for a humanoid leg segment
sim = PhysicsSimulator(gravity=9.81)

# Add a humanoid thigh segment (approximate mass: 5kg, length: 0.4m)
thigh_mass = 5.0  # kg
thigh_position = [0, 0, 0.8]  # Position in world frame
thigh_velocity = [0, 0, 0]    # Initial velocity

# Approximate inertia tensor for a cylinder (thigh approximated as cylinder)
thigh_length = 0.4  # m
thigh_radius = 0.05  # m
ixx = (1/12) * thigh_mass * (3 * thigh_radius**2 + thigh_length**2)
iyy = ixx
izz = 0.5 * thigh_mass * thigh_radius**2
thigh_inertia = np.diag([ixx, iyy, izz])

thigh_id = sim.add_rigid_body(thigh_mass, thigh_position, thigh_velocity, thigh_inertia)

print(f"Thigh added with ID: {thigh_id}")
print(f"Initial position: {sim.objects[thigh_id]['position']}")
print(f"Initial velocity: {sim.objects[thigh_id]['velocity']}")

# Simulate for 1 second
for i in range(1000):  # 1000 steps * 0.001s = 1 second
    sim.update_physics()

print(f"Final position after 1 second: {sim.objects[thigh_id]['position']}")
print(f"Final velocity after 1 second: {sim.objects[thigh_id]['velocity']}")
```

## Collision Detection and Response

Collision detection is critical for humanoid robots to interact realistically with the environment. There are two main phases:

### Broad Phase
Quickly identifies potential collisions by checking bounding volumes (boxes, spheres, etc.)

### Narrow Phase
Performs precise collision detection between potentially colliding objects

```python
# collision_detection.py
import numpy as np
from scipy.spatial.transform import Rotation as R

class CollisionDetector:
    def __init__(self):
        self.objects = []  # Objects with collision geometries

    def add_sphere(self, center, radius, object_id):
        """
        Add a sphere collision shape
        """
        sphere = {
            'type': 'sphere',
            'center': np.array(center),
            'radius': radius,
            'object_id': object_id
        }
        self.objects.append(sphere)
        return len(self.objects) - 1

    def add_box(self, center, dimensions, orientation, object_id):
        """
        Add a box collision shape
        """
        box = {
            'type': 'box',
            'center': np.array(center),
            'dimensions': np.array(dimensions),
            'orientation': R.from_euler('xyz', orientation) if isinstance(orientation, (list, tuple)) else orientation,
            'object_id': object_id
        }
        self.objects.append(box)
        return len(self.objects) - 1

    def sphere_sphere_collision(self, sphere1, sphere2):
        """
        Detect collision between two spheres
        """
        distance = np.linalg.norm(sphere1['center'] - sphere2['center'])
        return distance < (sphere1['radius'] + sphere2['radius'])

    def sphere_box_collision(self, sphere, box):
        """
        Detect collision between a sphere and a box
        Simplified algorithm for axis-aligned box
        """
        # Transform sphere center to box's local coordinate system
        box_center = box['center']
        box_half_extents = box['dimensions'] / 2.0

        # Calculate closest point on box to sphere center
        closest_point = np.clip(sphere['center'], 
                               box_center - box_half_extents, 
                               box_center + box_half_extents)

        # Calculate distance from sphere center to closest point
        distance = np.linalg.norm(sphere['center'] - closest_point)

        return distance < sphere['radius']

    def check_collisions(self):
        """
        Check for collisions between all objects
        """
        collisions = []
        
        for i in range(len(self.objects)):
            for j in range(i + 1, len(self.objects)):
                obj1 = self.objects[i]
                obj2 = self.objects[j]

                if obj1['type'] == 'sphere' and obj2['type'] == 'sphere':
                    if self.sphere_sphere_collision(obj1, obj2):
                        collisions.append((obj1['object_id'], obj2['object_id']))
                elif obj1['type'] == 'sphere' and obj2['type'] == 'box':
                    if self.sphere_box_collision(obj1, obj2):
                        collisions.append((obj1['object_id'], obj2['object_id']))
                elif obj1['type'] == 'box' and obj2['type'] == 'sphere':
                    if self.sphere_box_collision(obj2, obj1):
                        collisions.append((obj1['object_id'], obj2['object_id']))

        return collisions

# Example: Simple humanoid collision detection
detector = CollisionDetector()

# Add humanoid torso (approximated as a box)
torso = detector.add_box(
    center=[0, 0, 0.5], 
    dimensions=[0.3, 0.2, 0.5], 
    orientation=[0, 0, 0], 
    object_id='torso'
)

# Add a sphere (like a ball the humanoid might interact with)
ball = detector.add_sphere(
    center=[0.2, 0, 0.5], 
    radius=0.1, 
    object_id='ball'
)

# Check for collisions
collisions = detector.check_collisions()
print(f"Collisions detected: {collisions}")
```

## Environmental Physics Modeling

For humanoid robots, environmental physics include:

### Terrain Modeling
```python
# terrain_modeling.py
import numpy as np

class TerrainModel:
    def __init__(self, resolution=0.01):
        self.resolution = resolution
        self.heightmap = None
        self.friction_map = None
        self.restitution_map = None

    def create_flat_terrain(self, size_x, size_y, height=0.0):
        """
        Create a flat terrain surface
        """
        x_range = int(size_x / self.resolution)
        y_range = int(size_y / self.resolution)
        
        self.heightmap = np.full((x_range, y_range), height, dtype=float)
        self.friction_map = np.full((x_range, y_range), 0.7, dtype=float)  # Default friction
        self.restitution_map = np.full((x_range, y_range), 0.1, dtype=float)  # Default restitution
        return self.heightmap.shape

    def add_slope(self, start_x, start_y, length, angle_deg):
        """
        Add a sloped surface to the terrain
        """
        if self.heightmap is None:
            raise ValueError("Terrain not initialized. Call create_flat_terrain first.")
        
        angle_rad = np.deg2rad(angle_deg)
        length_px = int(length / self.resolution)
        
        start_idx_x = int(start_x / self.resolution)
        start_idx_y = int(start_y / self.resolution)
        
        # Calculate height increase over the slope
        height_increase = length * np.tan(angle_rad)
        
        for i in range(length_px):
            if start_idx_x + i < self.heightmap.shape[0]:
                # Apply linear slope
                height_change = (i / length_px) * height_increase
                for j in range(self.heightmap.shape[1]):
                    self.heightmap[start_idx_x + i, j] += height_change

    def get_height_at(self, x, y):
        """
        Get the terrain height at a specific (x,y) coordinate
        """
        if self.heightmap is None:
            return 0.0
            
        x_idx = int(x / self.resolution)
        y_idx = int(y / self.resolution)
        
        if 0 <= x_idx < self.heightmap.shape[0] and 0 <= y_idx < self.heightmap.shape[1]:
            return self.heightmap[x_idx, y_idx]
        else:
            return 0.0  # Default height if out of bounds

# Example: Create terrain for humanoid training
terrain = TerrainModel(resolution=0.01)  # 1cm resolution
shape = terrain.create_flat_terrain(4.0, 4.0, height=0.0)  # 4m x 4m flat area
print(f"Created terrain with shape: {shape}")

# Add a gentle slope (15 degrees over 1 meter)
terrain.add_slope(start_x=1.0, start_y=0.0, length=1.0, angle_deg=15)
print(f"Height at (1.5, 0): {terrain.get_height_at(1.5, 0):.3f}")
print(f"Height at (2.0, 0): {terrain.get_height_at(2.0, 0):.3f}")
```

## Physics Parameter Configuration

For realistic humanoid simulation, it's essential to configure physics parameters that match the physical robot:

### Mass Properties
```python
# mass_properties.py
def calculate_humanoid_mass_properties():
    """
    Calculate mass properties for a simplified humanoid model
    Based on typical human body segment data
    """
    segments = {
        'head': {'mass': 5.0, 'length': 0.25, 'radius': 0.1},  # kg, m, m
        'torso': {'mass': 30.0, 'length': 0.5, 'width': 0.3, 'depth': 0.2},
        'upper_arm_left': {'mass': 2.0, 'length': 0.3, 'radius': 0.03},
        'upper_arm_right': {'mass': 2.0, 'length': 0.3, 'radius': 0.03},
        'lower_arm_left': {'mass': 1.5, 'length': 0.25, 'radius': 0.025},
        'lower_arm_right': {'mass': 1.5, 'length': 0.25, 'radius': 0.025},
        'thigh_left': {'mass': 10.0, 'length': 0.4, 'radius': 0.06},
        'thigh_right': {'mass': 10.0, 'length': 0.4, 'radius': 0.06},
        'shin_left': {'mass': 3.5, 'length': 0.4, 'radius': 0.04},
        'shin_right': {'mass': 3.5, 'length': 0.4, 'radius': 0.04},
        'foot_left': {'mass': 1.0, 'length': 0.25, 'width': 0.1, 'depth': 0.05},
        'foot_right': {'mass': 1.0, 'length': 0.25, 'width': 0.1, 'depth': 0.05}
    }

    # Calculate moments of inertia for each segment
    # Using simplified formulas for cylinders and rectangular boxes
    for name, data in segments.items():
        if 'radius' in data:  # Cylindrical segment
            if 'length' in data:
                # Cylinder: Ixx = Iyy = (1/12)*m*(3*r² + h²), Izz = (1/2)*m*r²
                length = data['length']
                radius = data['radius']
                mass = data['mass']
                
                ixx = (1/12) * mass * (3 * radius**2 + length**2)
                iyy = ixx  # Same as Ixx for symmetrical cylinder
                izz = (1/2) * mass * radius**2
                
                data['inertia'] = [ixx, iyy, izz]
        else:  # Rectangular segment
            if all(dim in data for dim in ['length', 'width', 'depth']):
                length = data['length']
                width = data['width']
                depth = data['depth']
                mass = data['mass']
                
                # Rectangular box: Ixx = (1/12)*m*(h² + d²), etc.
                ixx = (1/12) * mass * (width**2 + depth**2)
                iyy = (1/12) * mass * (length**2 + depth**2)
                izz = (1/12) * mass * (length**2 + width**2)
                
                data['inertia'] = [ixx, iyy, izz]

    return segments

# Calculate properties for simulation
humanoid_mass_props = calculate_humanoid_mass_properties()

print("Humanoid Mass Properties:")
for name, props in humanoid_mass_props.items():
    print(f"  {name}: mass={props['mass']:.1f}kg, inertia={props['inertia']}")
```

## Validation of Physics Simulation

Validating that your physics simulation behaves realistically is crucial:

```python
# validation.py
def validate_physics_simulation():
    """
    Validate physics simulation by comparing to real-world expectations
    """
    print("Validating physics simulation...")
    
    # Test 1: Free fall acceleration should match gravity
    sim = PhysicsSimulator(gravity=9.81)
    obj_id = sim.add_rigid_body(
        mass=1.0, 
        position=[0, 0, 1.0],  # Start 1m above ground
        velocity=[0, 0, 0],
        inertia_tensor=np.eye(3)
    )
    
    # Simulate for 1 second of free fall
    for i in range(1000):  # 1000 steps * 0.001s = 1 second
        sim.update_physics()
    
    expected_z = 1.0 - 0.5 * 9.81 * 1.0**2  # z = z0 - 0.5*g*t^2
    actual_z = sim.objects[obj_id]['position'][2]
    
    print(f"Free fall test:")
    print(f"  Expected Z after 1s: {expected_z:.3f}m")
    print(f"  Actual Z after 1s: {actual_z:.3f}m")
    print(f"  Error: {abs(expected_z - actual_z):.6f}m")
    print(f"  Status: {'PASS' if abs(expected_z - actual_z) < 0.01 else 'FAIL'}")
    
    # Additional validation tests would go here
    # For example: collision response, conservation of momentum, etc.

validate_physics_simulation()
```

## Summary

This section covered the fundamental concepts of physics simulation that underpin digital twin technology for humanoid robots:

1. **Rigid Body Dynamics**: The mathematical foundation for simulating object motion
2. **Gravity Simulation**: How to correctly implement gravitational forces
3. **Collision Detection and Response**: Techniques for handling object interactions
4. **Environmental Physics**: Modeling terrain and environmental interactions
5. **Parameter Configuration**: Setting realistic physics properties for humanoid robots
6. **Validation Techniques**: Methods to ensure simulation accuracy

These fundamentals are essential for creating accurate and useful digital twins. The next section will focus on implementing these concepts in Gazebo, the ROS-native simulation environment.