---
title: Collision Detection and Response in Digital Twins
sidebar_position: 4
---

# Collision Detection and Response in Digital Twins

## Learning Objectives

By the end of this section, you will be able to:

- Implement collision detection algorithms for humanoid robot simulation
- Configure collision properties for realistic interaction responses
- Handle self-collision detection in multi-link humanoid robots
- Implement environment collision detection and response
- Validate collision detection accuracy in simulation

## Collision Detection Fundamentals

Collision detection is a critical component in digital twin simulations for humanoid robots. It ensures that the virtual robot interacts realistically with its environment and with itself. The process typically involves two stages:

1. **Broad Phase**: Quickly eliminate pairs of objects that are definitely not colliding using bounding volumes
2. **Narrow Phase**: Perform precise collision detection between potentially colliding objects

### Collision Detection in Humanoid Robots

For humanoid robots, collision detection must handle several complex scenarios:
- Robot-to-environment collisions
- Self-collision (limbs colliding with each other)
- Multi-link interactions during movement
- Dynamic collisions during locomotion

## Broad Phase Collision Detection

The broad phase quickly reduces the number of potential collision pairs to check in the narrow phase:

```python
# broad_phase_collision.py
import numpy as np
from typing import List, Tuple

class BoundingBox:
    """
    Axis-aligned bounding box for broad phase collision detection
    """
    def __init__(self, min_corner, max_corner):
        self.min_corner = np.array(min_corner)
        self.max_corner = np.array(max_corner)
    
    def intersects(self, other):
        """
        Check if this bounding box intersects with another
        """
        return (np.all(self.min_corner <= other.max_corner) and 
                np.all(self.max_corner >= other.min_corner))

class BroadPhaseCollisionManager:
    """
    Manages broad phase collision detection using bounding boxes
    """
    def __init__(self):
        self.objects = []  # List of (object_id, BoundingBox) tuples
    
    def add_object(self, object_id, min_corner, max_corner):
        """
        Add an object with its bounding box to the manager
        """
        bbox = BoundingBox(min_corner, max_corner)
        self.objects.append((object_id, bbox))
    
    def get_potential_collisions(self):
        """
        Get all pairs of objects that might be colliding
        """
        potential_collisions = []
        
        for i in range(len(self.objects)):
            for j in range(i + 1, len(self.objects)):
                obj1_id, obj1_bbox = self.objects[i]
                obj2_id, obj2_bbox = self.objects[j]
                
                if obj1_bbox.intersects(obj2_bbox):
                    potential_collisions.append((obj1_id, obj2_id))
        
        return potential_collisions

# Example: Simple humanoid collision setup
broad_phase = BroadPhaseCollisionManager()

# Add humanoid torso (approximated as box)
broad_phase.add_object(
    "torso",
    min_corner=[-0.15, -0.1, 0.0],   # width: 0.3, depth: 0.2, height: from ground up
    max_corner=[0.15, 0.1, 0.8]      # height: 0.8m tall
)

# Add left thigh
broad_phase.add_object(
    "left_thigh",
    min_corner=[-0.05, -0.15, 0.0],  # radius approx: 0.05, slight outward from torso
    max_corner=[0.05, -0.05, 0.4]    # height: 0.4m long
)

# Add a static obstacle (like a wall)
broad_phase.add_object(
    "wall",
    min_corner=[0.9, -1.0, 0.0],
    max_corner=[1.0, 1.0, 2.0]
)

potential_collisions = broad_phase.get_potential_collisions()
print(f"Potential collisions: {potential_collisions}")
```

## Narrow Phase Collision Detection

Once potential collisions are identified, the narrow phase performs precise collision detection:

```python
# narrow_phase_collision.py
import numpy as np
from scipy.spatial.transform import Rotation as R

class NarrowPhaseCollisionDetector:
    """
    Performs precise collision detection between objects
    """
    def __init__(self):
        self.objects = {}  # Dictionary of object properties
        
    def add_sphere(self, object_id, center, radius):
        """
        Add a spherical object
        """
        self.objects[object_id] = {
            'type': 'sphere',
            'center': np.array(center),
            'radius': radius
        }
    
    def add_box(self, object_id, center, dimensions, orientation=None):
        """
        Add a box-shaped object
        """
        self.objects[object_id] = {
            'type': 'box',
            'center': np.array(center),
            'dimensions': np.array(dimensions),
            'rotation': R.from_euler('xyz', orientation) if orientation else R.from_quat([0, 0, 0, 1])
        }
    
    def sphere_sphere_collision(self, sphere1, sphere2):
        """
        Detect collision between two spheres
        """
        distance = np.linalg.norm(sphere1['center'] - sphere2['center'])
        return distance < (sphere1['radius'] + sphere2['radius'])
    
    def sphere_box_collision(self, sphere, box):
        """
        Detect collision between a sphere and an axis-aligned box
        """
        # Transform sphere center to box's local coordinate system if rotated
        if hasattr(box['rotation'], 'apply'):
            transformed_center = box['rotation'].apply(sphere['center'] - box['center'])
        else:
            transformed_center = sphere['center'] - box['center']
        
        # Calculate closest point on box to sphere center
        half_extents = box['dimensions'] / 2.0
        closest_point = np.clip(transformed_center, -half_extents, half_extents)
        
        # Calculate distance from sphere center to closest point
        distance = np.linalg.norm(transformed_center - closest_point)
        
        return distance < sphere['radius']
    
    def box_box_collision(self, box1, box2):
        """
        Detect collision between two axis-aligned boxes using separating axis theorem
        """
        # For axis-aligned boxes, check overlap on each axis
        box1_min = box1['center'] - (box1['dimensions'] / 2.0)
        box1_max = box1['center'] + (box1['dimensions'] / 2.0)
        
        box2_min = box2['center'] - (box2['dimensions'] / 2.0)
        box2_max = box2['center'] + (box2['dimensions'] / 2.0)
        
        # Check for overlap in each dimension
        x_overlap = (box1_max[0] >= box2_min[0]) and (box1_min[0] <= box2_max[0])
        y_overlap = (box1_max[1] >= box2_min[1]) and (box1_min[1] <= box2_max[1])
        z_overlap = (box1_max[2] >= box2_min[2]) and (box1_min[2] <= box2_max[2])
        
        return x_overlap and y_overlap and z_overlap
    
    def detect_collision(self, object1_id, object2_id):
        """
        Detect collision between two specified objects
        """
        if object1_id not in self.objects or object2_id not in self.objects:
            return False
        
        obj1 = self.objects[object1_id]
        obj2 = self.objects[object2_id]
        
        # Determine appropriate collision function based on shapes
        if obj1['type'] == 'sphere' and obj2['type'] == 'sphere':
            return self.sphere_sphere_collision(obj1, obj2)
        elif obj1['type'] == 'sphere' and obj2['type'] == 'box':
            return self.sphere_box_collision(obj1, obj2)
        elif obj1['type'] == 'box' and obj2['type'] == 'sphere':
            return self.sphere_box_collision(obj2, obj1)
        elif obj1['type'] == 'box' and obj2['type'] == 'box':
            return self.box_box_collision(obj1, obj2)
        
        return False

# Example: Humanoid collision detection
detector = NarrowPhaseCollisionDetector()

# Add humanoid components as spheres and boxes
detector.add_sphere("head", [0, 0, 1.6], 0.1)
detector.add_box("torso", [0, 0, 1.1], [0.3, 0.2, 0.8])
detector.add_box("left_thigh", [0, -0.125, 0.6], [0.08, 0.08, 0.4])
detector.add_box("right_thigh", [0, 0.125, 0.6], [0.08, 0.08, 0.4])

# Add an obstacle
detector.add_box("wall", [0.9, 0, 1.0], [0.1, 2.0, 2.0])

# Check for collisions
collisions = []
for obj1_id in detector.objects.keys():
    for obj2_id in detector.objects.keys():
        if obj1_id != obj2_id and obj1_id < obj2_id:  # Avoid duplicate checks
            if detector.detect_collision(obj1_id, obj2_id):
                collisions.append((obj1_id, obj2_id))

print(f"Detected collisions: {collisions}")
```

## Self-Collision Detection in Humanoid Robots

Self-collision detection is particularly important for humanoid robots with multiple interconnected links:

```python
# self_collision_detection.py
class HumanoidSelfCollisionDetector:
    """
    Handles self-collision detection for humanoid robots
    """
    def __init__(self):
        self.links = {}  # Link information
        self.collision_exempt_pairs = set()  # Pairs that should not be checked
    
    def add_link(self, link_name, shape_type, parameters):
        """
        Add a link to the robot model
        """
        self.links[link_name] = {
            'shape_type': shape_type,
            'params': parameters
        }
    
    def add_collision_exempt_pair(self, link1, link2):
        """
        Add a pair of links that should not be checked for collision
        (e.g., directly connected joints)
        """
        pair = tuple(sorted([link1, link2]))
        self.collision_exempt_pairs.add(pair)
    
    def setup_humanoid_collision_map(self):
        """
        Set up the collision exemption map for a typical humanoid
        """
        # Add exempt pairs for directly connected links
        connected_pairs = [
            ('torso', 'head'),
            ('torso', 'left_shoulder'),
            ('torso', 'right_shoulder'),
            ('torso', 'left_hip'),
            ('torso', 'right_hip'),
            ('left_shoulder', 'left_upper_arm'),
            ('left_upper_arm', 'left_lower_arm'),
            ('left_lower_arm', 'left_hand'),
            ('right_shoulder', 'right_upper_arm'),
            ('right_upper_arm', 'right_lower_arm'),
            ('right_lower_arm', 'right_hand'),
            ('left_hip', 'left_thigh'),
            ('left_thigh', 'left_shin'),
            ('left_shin', 'left_foot'),
            ('right_hip', 'right_thigh'),
            ('right_thigh', 'right_shin'),
            ('right_shin', 'right_foot')
        ]
        
        for pair in connected_pairs:
            self.add_collision_exempt_pair(pair[0], pair[1])
    
    def check_self_collision(self, link_positions, link_orientations=None):
        """
        Check for self-collisions given current link positions
        """
        if link_orientations is None:
            link_orientations = {}
        
        collisions = []
        
        # Get all possible pairs of links
        link_names = list(self.links.keys())
        for i in range(len(link_names)):
            for j in range(i + 1, len(link_names)):
                link1 = link_names[i]
                link2 = link_names[j]
                
                # Skip if this pair is exempt from collision checking
                pair = tuple(sorted([link1, link2]))
                if pair in self.collision_exempt_pairs:
                    continue
                
                # Check collision between the two links
                if self._check_link_collision(link1, link2, 
                                           link_positions, link_orientations):
                    collisions.append((link1, link2))
        
        return collisions
    
    def _check_link_collision(self, link1, link2, positions, orientations):
        """
        Check collision between two specific links
        This is a simplified implementation
        """
        # For this example, we'll use sphere approximations for each link
        # In a real system, more complex geometries would be used
        
        # Get position and size for each link
        pos1 = np.array(positions.get(link1, [0, 0, 0]))
        pos2 = np.array(positions.get(link2, [0, 0, 0]))
        
        # Get collision radii (approximated)
        radius1 = self.links[link1]['params'].get('radius', 0.1)
        radius2 = self.links[link2]['params'].get('radius', 0.1)
        
        # Check if spheres are close enough to collide
        distance = np.linalg.norm(pos1 - pos2)
        return distance < (radius1 + radius2)

# Example: Humanoid self-collision detection
self_collision_detector = HumanoidSelfCollisionDetector()
self_collision_detector.setup_humanoid_collision_map()

# Add simplified link models
links_params = {
    'torso': {'radius': 0.15},
    'head': {'radius': 0.1},
    'left_shoulder': {'radius': 0.08},
    'right_shoulder': {'radius': 0.08},
    'left_upper_arm': {'radius': 0.06},
    'right_upper_arm': {'radius': 0.06},
    'left_lower_arm': {'radius': 0.05},
    'right_lower_arm': {'radius': 0.05},
    'left_hand': {'radius': 0.05},
    'right_hand': {'radius': 0.05},
    'left_hip': {'radius': 0.08},
    'right_hip': {'radius': 0.08},
    'left_thigh': {'radius': 0.07},
    'right_thigh': {'radius': 0.07},
    'left_shin': {'radius': 0.06},
    'right_shin': {'radius': 0.06},
    'left_foot': {'radius': 0.08},
    'right_foot': {'radius': 0.08}
}

for link_name, params in links_params.items():
    self_collision_detector.add_link(link_name, 'sphere', params)

# Example: Check for collisions with a specific pose
current_positions = {
    'torso': [0, 0, 1.0],
    'head': [0, 0, 1.7],
    'left_upper_arm': [0.3, 0.2, 1.4],  # Extended arm
    'right_upper_arm': [-0.3, 0.2, 1.4],  # Extended arm
    'left_lower_arm': [0.5, 0.2, 1.2],
    'right_lower_arm': [-0.5, 0.2, 1.2],
    # ... add more positions as needed
}

self_collisions = self_collision_detector.check_self_collision(current_positions)
print(f"Self-collisions detected: {self_collisions}")
```

## Collision Response Implementation

Once a collision is detected, the simulation must respond appropriately:

```python
# collision_response.py
import numpy as np

class CollisionResponse:
    """
    Handles the physical response to collisions
    """
    def __init__(self, default_restitution=0.2, default_friction=0.7):
        self.default_restitution = default_restitution  # Bounciness (0-1)
        self.default_friction = default_friction        # Friction coefficient
    
    def calculate_collision_impulse(self, obj1, obj2, collision_normal):
        """
        Calculate the impulse needed to resolve a collision
        Based on conservation of momentum and coefficient of restitution
        """
        # Calculate relative velocity at contact point
        rel_vel = obj2['velocity'] - obj1['velocity']
        
        # Calculate velocity along normal
        vel_along_normal = np.dot(rel_vel, collision_normal)
        
        # Don't resolve if objects are moving away from each other
        if vel_along_normal > 0:
            return np.array([0.0, 0.0, 0.0])
        
        # Calculate impulse magnitude
        e = min(obj1.get('restitution', self.default_restitution),
                obj2.get('restitution', self.default_restitution))
        
        # Calculate impulse scalar
        j = -(1 + e) * vel_along_normal
        j /= (1/obj1['mass'] + 1/obj2['mass'])
        
        # Apply impulse to objects
        impulse = j * collision_normal
        
        # Calculate change in velocities
        dv1 = -impulse / obj1['mass']
        dv2 = impulse / obj2['mass']
        
        return impulse, dv1, dv2
    
    def calculate_friction_impulse(self, obj1, obj2, collision_normal, impulse_normal):
        """
        Calculate the friction component of collision response
        """
        # Calculate relative velocity
        rel_vel = obj2['velocity'] - obj1['velocity']
        
        # Calculate tangent velocity (velocity perpendicular to normal)
        tangent_vel = rel_vel - np.dot(rel_vel, collision_normal) * collision_normal
        
        # If tangent velocity is very small, no friction needed
        tangent_speed = np.linalg.norm(tangent_vel)
        if tangent_speed < 0.01:
            return np.array([0.0, 0.0, 0.0])
        
        # Calculate tangent direction
        tangent = tangent_vel / tangent_speed if tangent_speed > 0 else np.array([0, 0, 0])
        
        # Calculate friction impulse magnitude
        friction_coeff = min(obj1.get('friction', self.default_friction),
                            obj2.get('friction', self.default_friction))
        
        # Friction impulse magnitude is limited by normal impulse
        friction_impulse_magnitude = friction_coeff * np.linalg.norm(impulse_normal)
        
        # Calculate impulse needed to stop tangent motion
        rel_tangent_vel = np.dot(rel_vel, tangent)
        impulse_magnitude = -(1 + 0.0) * rel_tangent_vel  # No restitution for friction
        impulse_magnitude /= (1/obj1['mass'] + 1/obj2['mass'])  # Simplified
        
        # Apply the minimum of friction limit and required impulse
        actual_impulse_magnitude = max(-friction_impulse_magnitude, 
                                      min(friction_impulse_magnitude, impulse_magnitude))
        
        return actual_impulse_magnitude * tangent

# Example collision resolution
collision_response = CollisionResponse()

# Define two colliding objects
obj1 = {
    'mass': 5.0,
    'velocity': np.array([1.0, 0.0, 0.0]),
    'position': np.array([0.0, 0.0, 0.0]),
    'restitution': 0.3,
    'friction': 0.7
}

obj2 = {
    'mass': 3.0,
    'velocity': np.array([-0.5, 0.0, 0.0]),
    'position': np.array([0.5, 0.0, 0.0]),
    'restitution': 0.2,
    'friction': 0.8
}

# Collision normal (direction of collision, from obj1 to obj2)
collision_normal = np.array([1.0, 0.0, 0.0])  # Along x-axis

# Calculate collision response
impulse, dv1, dv2 = collision_response.calculate_collision_impulse(
    obj1, obj2, collision_normal
)

print(f"Collision Response:")
print(f"  Original velocities: obj1={obj1['velocity']}, obj2={obj2['velocity']}")
print(f"  Impulse: {impulse}")
print(f"  Velocity changes: obj1={dv1}, obj2={dv2}")

# Update velocities
obj1['velocity'] += dv1
obj2['velocity'] += dv2

print(f"  Final velocities: obj1={obj1['velocity']}, obj2={obj2['velocity']}")
```

## Environment Collision Handling

For humanoid robots, environment collisions include terrain, obstacles, and other static or dynamic objects:

```python
# environment_collision.py
class EnvironmentCollisionHandler:
    """
    Handles collisions between robot and environment
    """
    def __init__(self, terrain_resolution=0.01):
        self.terrain_height = 0.0  # Ground level
        self.obstacles = []  # List of obstacle definitions
        self.terrain_resolution = terrain_resolution
    
    def add_terrain(self, height_map_func=None):
        """
        Add terrain to the environment
        height_map_func: function(x, y) -> z that returns terrain height at (x,y)
        """
        if height_map_func is None:
            height_map_func = lambda x, y: 0.0  # Flat ground
        self.terrain_height = height_map_func
        return True
    
    def add_obstacle(self, position, dimensions, shape='box'):
        """
        Add an obstacle to the environment
        """
        obstacle = {
            'position': np.array(position),
            'dimensions': np.array(dimensions),
            'shape': shape
        }
        self.obstacles.append(obstacle)
        return len(self.obstacles) - 1
    
    def detect_terrain_collision(self, object_position, object_size):
        """
        Detect collision with terrain
        """
        # Get terrain height at object's x,y coordinates
        terrain_z = self.terrain_height(object_position[0], object_position[1])
        
        # Calculate object's bottom position
        object_bottom = object_position[2] - object_size[2]/2
        
        # Check if object is below terrain
        return object_bottom <= terrain_z
    
    def handle_terrain_collision(self, robot_part, contact_point=None):
        """
        Handle collision with terrain (e.g., feet contacting ground)
        """
        # For humanoid feet, this would trigger ground contact forces
        # This is where balance control would respond to ground contact
        
        contact_info = {
            'type': 'ground_contact',
            'position': contact_point if contact_point else robot_part['position'],
            'normal': np.array([0, 0, 1]),  # Normal points up from ground
            'force_magnitude': robot_part['mass'] * 9.81  # Weight of the part
        }
        
        return contact_info
    
    def check_all_environment_collisions(self, robot_parts):
        """
        Check for collisions between robot parts and environment
        """
        collisions = []
        
        for part_name, part_data in robot_parts.items():
            # Check terrain collision
            if self.detect_terrain_collision(part_data['position'], part_data['size']):
                contact_info = self.handle_terrain_collision(part_data, part_data['position'])
                collisions.append({
                    'object': part_name,
                    'type': 'terrain',
                    'contact_info': contact_info
                })
            
            # Check obstacle collisions
            for i, obstacle in enumerate(self.obstacles):
                if self._check_obstacle_collision(part_data, obstacle):
                    collisions.append({
                        'object': part_name,
                        'obstacle_id': i,
                        'type': 'obstacle',
                        'obstacle_data': obstacle
                    })
        
        return collisions
    
    def _check_obstacle_collision(self, part_data, obstacle):
        """
        Check if a robot part collides with an obstacle
        """
        # Simplified box-box collision check
        part_pos = part_data['position']
        part_size = part_data['size']
        obs_pos = obstacle['position']
        obs_size = obstacle['dimensions']
        
        # Check for overlap in all dimensions
        x_overlap = (part_pos[0] - part_size[0]/2 <= obs_pos[0] + obs_size[0]/2 and
                     part_pos[0] + part_size[0]/2 >= obs_pos[0] - obs_size[0]/2)
        
        y_overlap = (part_pos[1] - part_size[1]/2 <= obs_pos[1] + obs_size[1]/2 and
                     part_pos[1] + part_size[1]/2 >= obs_pos[1] - obs_size[1]/2)
        
        z_overlap = (part_pos[2] - part_size[2]/2 <= obs_pos[2] + obs_size[2]/2 and
                     part_pos[2] + part_size[2]/2 >= obs_pos[2] - obs_size[2]/2)
        
        return x_overlap and y_overlap and z_overlap

# Example: Environment collision handling
env_handler = EnvironmentCollisionHandler()

# Add flat terrain
env_handler.add_terrain()

# Add an obstacle
env_handler.add_obstacle(position=[1.0, 0, 0.2], dimensions=[0.2, 2.0, 0.4])

# Example robot parts
robot_parts = {
    'left_foot': {
        'position': np.array([0.9, -0.1, 0.05]),  # Close to obstacle
        'size': np.array([0.25, 0.1, 0.1]),      # Length, width, height
        'mass': 1.0
    },
    'right_foot': {
        'position': np.array([0, 0.1, 0.05]),
        'size': np.array([0.25, 0.1, 0.1]),
        'mass': 1.0
    }
}

# Check for environment collisions
env_collisions = env_handler.check_all_environment_collisions(robot_parts)
print(f"Environment collisions detected: {len(env_collisions)}")
for collision in env_collisions:
    print(f"  - {collision}")
```

## Validation of Collision Detection

Validating collision detection accuracy is essential for reliable digital twins:

```python
# collision_validation.py
def validate_collision_detection():
    """
    Run validation tests for collision detection
    """
    print("Running collision detection validation tests...\n")
    
    # Test 1: Sphere-sphere collisions at known distances
    print("Test 1: Sphere-sphere collision validation")
    detector = NarrowPhaseCollisionDetector()
    
    # Add two spheres that should collide
    detector.add_sphere("sphere1", [0, 0, 0], 1.0)
    detector.add_sphere("sphere2", [1.5, 0, 0], 1.0)  # Distance is 1.5, sum of radii is 2.0
    
    collision_exists = detector.detect_collision("sphere1", "sphere2")
    print(f"  Spheres at distance 1.5 (sum of radii: 2.0) - Collision: {collision_exists} - {'PASS' if collision_exists else 'FAIL'}")
    
    # Move spheres apart so they shouldn't collide
    detector.objects["sphere2"]['center'] = np.array([3.0, 0, 0])
    collision_exists = detector.detect_collision("sphere1", "sphere2")
    print(f"  Spheres at distance 3.0 (sum of radii: 2.0) - Collision: {collision_exists} - {'PASS' if not collision_exists else 'FAIL'}")
    print()
    
    # Test 2: Box-box collision validation
    print("Test 2: Box-box collision validation")
    detector2 = NarrowPhaseCollisionDetector()
    detector2.add_box("box1", [0, 0, 0], [1, 1, 1])
    detector2.add_box("box2", [1.1, 0, 0], [1, 1, 1])  # Boxes barely not touching
    
    collision_exists = detector2.detect_collision("box1", "box2")
    print(f"  Boxes at distance 0.1 (should be touching) - Collision: {collision_exists} - {'PASS' if collision_exists else 'FAIL'}")
    
    # Move boxes apart
    detector2.objects["box2"]['center'] = np.array([2.1, 0, 0])
    collision_exists = detector2.detect_collision("box1", "box2")
    print(f"  Boxes at distance 1.1 (should not touch) - Collision: {collision_exists} - {'PASS' if not collision_exists else 'FAIL'}")
    print()
    
    # Test 3: Self-collision validation
    print("Test 3: Self-collision detection validation")
    self_detector = HumanoidSelfCollisionDetector()
    self_detector.setup_humanoid_collision_map()
    
    # Add simple links
    for link in ['torso', 'head', 'left_arm', 'right_arm', 'left_leg', 'right_leg']:
        self_detector.add_link(link, 'sphere', {'radius': 0.1})
    
    # Set positions that should cause self-collision
    test_positions = {
        'torso': [0, 0, 1.0],
        'head': [0, 0, 1.7],  # Above torso
        'left_arm': [0.3, 0, 1.3],  # Extended to side
        'right_arm': [0.2, 0, 1.3],  # Close to left_arm
        'left_leg': [0, -0.1, 0.5],  # Below torso
        'right_leg': [0, 0.1, 0.5]   # Below torso
    }
    
    collisions = self_detector.check_self_collision(test_positions)
    print(f"  Self-collisions detected: {len(collisions)}")
    print(f"  Note: Some collisions are expected between nearby limbs like left_arm/right_arm")
    
    # Test 4: Environment collision validation
    print("\nTest 4: Environment collision validation")
    env_handler = EnvironmentCollisionHandler()
    env_handler.add_terrain()
    
    # Test ground collision
    test_parts = {
        'foot': {
            'position': np.array([0, 0, -0.05]),  # Below ground level
            'size': np.array([0.2, 0.1, 0.1]),
            'mass': 1.0
        }
    }
    
    env_collisions = env_handler.check_all_environment_collisions(test_parts)
    ground_collision = any(c['type'] == 'terrain' for c in env_collisions)
    print(f"  Object below ground level - Ground collision detected: {ground_collision} - {'PASS' if ground_collision else 'FAIL'}")
    
    print("\nCollision detection validation complete!")

validate_collision_detection()
```

## Humanoid-Specific Collision Considerations

Humanoid robots have special collision requirements:

```python
# humanoid_collision_special.py
class HumanoidCollisionSpecializer:
    """
    Specialized collision handling for humanoid robots
    """
    def __init__(self):
        self.foot_collision_threshold = 0.01  # 1cm threshold for ground contact
        self.stability_margin = 0.05  # 5cm margin for stable stance
    
    def detect_ground_contact(self, foot_positions, terrain_height_func, tolerance=0.01):
        """
        Detect when feet are in contact with the ground
        """
        contacts = []
        
        for foot_name, position in foot_positions.items():
            terrain_z = terrain_height_func(position[0], position[1])
            foot_bottom = position[2] - 0.05  # Approximate foot height
            
            if (terrain_z - foot_bottom) < tolerance:
                contacts.append({
                    'foot': foot_name,
                    'position': position,
                    'contact_point': [position[0], position[1], terrain_z],
                    'pressure': terrain_z - foot_bottom + tolerance  # Relative pressure indicator
                })
        
        return contacts
    
    def calculate_support_polygon(self, ground_contacts):
        """
        Calculate the support polygon from ground contact points
        """
        if not ground_contacts:
            return None
        
        contact_points = [contact['contact_point'] for contact in ground_contacts]
        
        if len(contact_points) == 1:
            # Single point of contact - minimal support area
            return {
                'type': 'point',
                'points': contact_points[:1],
                'area': 0.0,
                'center': contact_points[0]
            }
        elif len(contact_points) == 2:
            # Line segment (like when walking)
            p1, p2 = contact_points[0], contact_points[1]
            center = [(p1[0] + p2[0])/2, (p1[1] + p2[1])/2, (p1[2] + p2[2])/2]
            return {
                'type': 'line',
                'points': [p1, p2],
                'length': np.linalg.norm(np.array(p2[:2]) - np.array(p1[:2])),
                'center': center
            }
        else:
            # Polygon with 3 or more points - full support area
            # For simplification, we'll just calculate the center
            avg_x = sum(p[0] for p in contact_points) / len(contact_points)
            avg_y = sum(p[1] for p in contact_points) / len(contact_points)
            avg_z = sum(p[2] for p in contact_points) / len(contact_points)
            
            return {
                'type': 'polygon',
                'points': contact_points,
                'center': [avg_x, avg_y, avg_z]
            }
    
    def check_balance_stability(self, com_position, support_polygon):
        """
        Check if the center of mass is within the support polygon
        """
        if not support_polygon or not com_position:
            return False
        
        if support_polygon['type'] == 'point':
            # For single point support, check if COM is approximately over the point
            tolerance = 0.1  # 10cm tolerance
            dx = abs(com_position[0] - support_polygon['center'][0])
            dy = abs(com_position[1] - support_polygon['center'][1])
            return dx < tolerance and dy < tolerance
        
        elif support_polygon['type'] == 'line':
            # For line support, check if COM is approximately over the line
            # Simplified check: project COM to line and check distance
            p1, p2 = support_polygon['points'][0], support_polygon['points'][1]
            line_vec = np.array(p2[:2]) - np.array(p1[:2])
            line_length = np.linalg.norm(line_vec)
            
            if line_length == 0:
                return False
                
            line_unit = line_vec / line_length
            com_vec = np.array(com_position[:2]) - np.array(p1[:2])
            
            projection = np.dot(com_vec, line_unit)
            projection = max(0, min(line_length, projection))
            closest_point = np.array(p1[:2]) + projection * line_unit
            
            distance = np.linalg.norm(np.array(com_position[:2]) - closest_point)
            return distance < self.stability_margin
        
        else:  # polygon
            # For polygon support, check if 2D projection of COM is inside the polygon
            # This is a simplified point-in-polygon test
            com_x, com_y = com_position[0], com_position[1]
            
            # Get the polygon points
            poly_points = support_polygon['points']
            if len(poly_points) < 3:
                return False
            
            # Ray casting algorithm (simplified)
            inside = False
            j = len(poly_points) - 1
            
            for i in range(len(poly_points)):
                xi, yi = poly_points[i][0], poly_points[i][1]
                xj, yj = poly_points[j][0], poly_points[j][1]
                
                if ((yi > com_y) != (yj > com_y)) and (com_x < (xj - xi) * (com_y - yi) / (yj - yi) + xi):
                    inside = not inside
                
                j = i
            
            return inside

# Example: Humanoid-specific collision handling
specializer = HumanoidCollisionSpecializer()

# Simulated foot positions
foot_positions = {
    'left_foot': np.array([0.1, -0.1, 0.05]),
    'right_foot': np.array([-0.05, 0.1, 0.05])
}

# Simple flat terrain
terrain_height = lambda x, y: 0.0

# Detect ground contacts
contacts = specializer.detect_ground_contact(foot_positions, terrain_height)
print(f"Ground contacts detected: {len(contacts)}")

# Calculate support polygon
support_polygon = specializer.calculate_support_polygon(contacts)
print(f"Support polygon: {support_polygon['type'] if support_polygon else 'None'}")

# Check if a hypothetical COM is stable
hypothetical_com = np.array([0.03, 0.0, 0.8])  # X, Y, Z position
is_stable = specializer.check_balance_stability(hypothetical_com, support_polygon)
print(f"Center of mass stability: {'Stable' if is_stable else 'Unstable'}")
```

## Summary

Collision detection and response are essential components of accurate digital twins for humanoid robots. This section covered:

1. **Broad Phase Detection**: Efficient methods to identify potential collision pairs
2. **Narrow Phase Detection**: Precise collision detection algorithms
3. **Self-Collision Handling**: Managing collisions between robot components
4. **Environment Collisions**: Detecting and responding to environmental obstacles
5. **Collision Response**: Implementing physical responses to collisions
6. **Validation Techniques**: Methods to ensure collision detection accuracy
7. **Humanoid-Specific Considerations**: Special collision requirements for humanoid robots

These collision detection systems are fundamental to creating realistic digital twins that accurately simulate how humanoid robots interact with their environment. The next section will cover environment modeling in digital twins.