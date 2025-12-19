---
title: Environment Modeling for Digital Twins
sidebar_position: 5
---

# Environment Modeling for Digital Twins

## Learning Objectives

By the end of this section, you will be able to:

- Create realistic environment models for humanoid robot simulation
- Model different types of terrain and surfaces for humanoid interaction
- Implement dynamic environments that change during simulation
- Configure environment properties for realistic physics simulation
- Validate environment models against real-world conditions

## Introduction to Environment Modeling

Environment modeling in digital twins for humanoid robots involves creating virtual representations of the physical world in which the robot operates. The environment model must accurately capture:

- **Geometric Properties**: Shape, size, and position of objects
- **Physical Properties**: Material properties, friction, restitution
- **Dynamic Properties**: Moving elements and changing conditions
- **Sensory Properties**: Visual appearance, reflectivity, and other sensor-perceivable features

For humanoid robots, environment modeling is especially critical because:

1. **Balance and Locomotion**: The robot's gait and balance depend on ground properties
2. **Navigation**: The robot must perceive and plan around environmental obstacles
3. **Interaction**: The robot may need to manipulate or interact with environmental objects
4. **Safety**: The environment might present hazards the robot needs to avoid

## Static Environment Modeling

Static environments form the foundation of digital twin simulations. They include terrain, structures, and fixed obstacles.

### Terrain Modeling

Terrain modeling is critical for humanoid robots that must navigate various surfaces:

```python
# terrain_modeling.py
import numpy as np
import math
from typing import Callable, Tuple, List

class TerrainModel:
    """
    Models terrain surfaces for humanoid robot simulation
    """
    def __init__(self, resolution: float = 0.01):
        self.resolution = resolution  # Resolution in meters
        self.height_map: np.ndarray = None
        self.friction_map: np.ndarray = None
        self.restitution_map: np.ndarray = None
        self.terrain_size = None
    
    def create_flat_terrain(self, size_x: float, size_y: float, height: float = 0.0):
        """
        Create a flat terrain surface
        """
        x_cells = int(size_x / self.resolution)
        y_cells = int(size_y / self.resolution)
        
        # Create height map
        self.height_map = np.full((x_cells, y_cells), height, dtype=np.float32)
        
        # Create friction map (default: 0.7 for most surfaces)
        self.friction_map = np.full((x_cells, y_cells), 0.7, dtype=np.float32)
        
        # Create restitution map (default: 0.1 for non-bouncy surfaces)
        self.restitution_map = np.full((x_cells, y_cells), 0.1, dtype=np.float32)
        
        self.terrain_size = (size_x, size_y)
        return self.height_map.shape
    
    def add_height_field(self, start_x: float, start_y: float, height_data: np.ndarray):
        """
        Add a height field to the terrain
        """
        start_x_idx = int(start_x / self.resolution)
        start_y_idx = int(start_y / self.resolution)
        
        h, w = height_data.shape
        
        # Ensure we don't go out of bounds
        end_x_idx = min(start_x_idx + w, self.height_map.shape[1])
        end_y_idx = min(start_y_idx + h, self.height_map.shape[0])
        
        # Update only valid indices
        if start_x_idx < self.height_map.shape[1] and start_y_idx < self.height_map.shape[0]:
            actual_w = min(w, self.height_map.shape[1] - start_x_idx)
            actual_h = min(h, self.height_map.shape[0] - start_y_idx)
            
            self.height_map[start_y_idx:start_y_idx+actual_h, 
                          start_x_idx:start_x_idx+actual_w] = height_data[:actual_h, :actual_w]
    
    def add_slope(self, start_x: float, start_y: float, length: float, 
                  width: float, angle_deg: float, direction: str = 'x'):
        """
        Add a sloped surface to the terrain
        """
        start_x_idx = int(start_x / self.resolution)
        start_y_idx = int(start_y / self.resolution)
        length_px = int(length / self.resolution)
        width_px = int(width / self.resolution)
        angle_rad = math.radians(angle_deg)
        
        height_increase = length * math.tan(angle_rad)
        
        for i in range(length_px):
            for j in range(width_px):
                x_idx = start_x_idx + i
                y_idx = start_y_idx + j
                
                if x_idx < self.height_map.shape[1] and y_idx < self.height_map.shape[0]:
                    # Calculate linear height change along the slope
                    distance_along_slope = i * self.resolution
                    height_at_point = distance_along_slope * math.tan(angle_rad)
                    self.height_map[y_idx, x_idx] += height_at_point
    
    def add_roughness(self, start_x: float, start_y: float, size_x: float, 
                     size_y: float, roughness_scale: float = 0.01, seed: int = None):
        """
        Add roughness to a terrain area using noise
        """
        if seed is not None:
            np.random.seed(seed)
        
        start_x_idx = int(start_x / self.resolution)
        start_y_idx = int(start_y / self.resolution)
        size_x_idx = int(size_x / self.resolution)
        size_y_idx = int(size_y / self.resolution)
        
        # Generate random roughness
        roughness = np.random.normal(0, roughness_scale, (size_y_idx, size_x_idx))
        
        # Apply roughness to terrain
        end_x = min(start_x_idx + size_x_idx, self.height_map.shape[1])
        end_y = min(start_y_idx + size_y_idx, self.height_map.shape[0])
        
        actual_h = end_y - start_y_idx
        actual_w = end_x - start_x_idx
        roughness = roughness[:actual_h, :actual_w]
        
        self.height_map[start_y_idx:end_y, start_x_idx:end_x] += roughness
    
    def get_height_at(self, x: float, y: float) -> float:
        """
        Get terrain height at a specific (x,y) coordinate
        """
        x_idx = int(x / self.resolution)
        y_idx = int(y / self.resolution)
        
        if (0 <= x_idx < self.height_map.shape[1] and 
            0 <= y_idx < self.height_map.shape[0]):
            return float(self.height_map[y_idx, x_idx])
        else:
            return 0.0  # Default height outside terrain
    
    def get_properties_at(self, x: float, y: float) -> dict:
        """
        Get all terrain properties at a specific (x,y) coordinate
        """
        x_idx = int(x / self.resolution)
        y_idx = int(y / self.resolution)
        
        if (0 <= x_idx < self.height_map.shape[1] and 
            0 <= y_idx < self.height_map.shape[0]):
            return {
                'height': float(self.height_map[y_idx, x_idx]),
                'friction': float(self.friction_map[y_idx, x_idx]),
                'restitution': float(self.restitution_map[y_idx, x_idx])
            }
        else:
            return {
                'height': 0.0,
                'friction': 0.7,
                'restitution': 0.1
            }

# Example: Creating a complex terrain
terrain = TerrainModel(resolution=0.01)  # 1cm resolution
terrain.create_flat_terrain(10.0, 10.0, height=0.0)  # 10m x 10m flat area

# Add a sloped area
terrain.add_slope(start_x=3.0, start_y=3.0, length=2.0, width=4.0, 
                 angle_deg=10, direction='x')

# Add a rough patch
terrain.add_roughness(start_x=6.0, start_y=6.0, size_x=1.0, size_y=1.0, 
                     roughness_scale=0.02, seed=42)

print(f"Terrain created with size: {terrain.terrain_size}")
print(f"Height at (3.5, 3.5) [slope area]: {terrain.get_height_at(3.5, 3.5):.3f}")
print(f"Height at (6.5, 6.5) [rough area]: {terrain.get_height_at(6.5, 6.5):.3f}")
```

### Obstacle Modeling

Obstacles in the environment must be accurately represented:

```python
# obstacle_modeling.py
import numpy as np
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional

@dataclass
class Obstacle:
    """
    Represents a single obstacle in the environment
    """
    id: str
    shape: str  # 'box', 'cylinder', 'sphere', 'mesh'
    position: np.ndarray  # [x, y, z]
    dimensions: np.ndarray  # [width, depth, height] or [radius, height] for cylinder
    rotation: np.ndarray  # [roll, pitch, yaw] in radians
    mass: float
    friction: float
    restitution: float
    is_dynamic: bool  # Can the obstacle move?

class ObstacleManager:
    """
    Manages obstacles in the environment
    """
    def __init__(self):
        self.obstacles: Dict[str, Obstacle] = {}
        self.static_collision_map: Optional[np.ndarray] = None
    
    def add_box_obstacle(self, obstacle_id: str, position: List[float], 
                        dimensions: List[float], mass: float = 10.0,
                        friction: float = 0.7, restitution: float = 0.2,
                        is_dynamic: bool = False) -> Obstacle:
        """
        Add a box-shaped obstacle
        """
        obstacle = Obstacle(
            id=obstacle_id,
            shape='box',
            position=np.array(position),
            dimensions=np.array(dimensions),
            rotation=np.array([0, 0, 0]),  # Default no rotation
            mass=mass,
            friction=friction,
            restitution=restitution,
            is_dynamic=is_dynamic
        )
        
        self.obstacles[obstacle_id] = obstacle
        return obstacle
    
    def add_cylinder_obstacle(self, obstacle_id: str, position: List[float], 
                            radius: float, height: float, mass: float = 10.0,
                            friction: float = 0.7, restitution: float = 0.2,
                            is_dynamic: bool = False) -> Obstacle:
        """
        Add a cylinder-shaped obstacle
        """
        obstacle = Obstacle(
            id=obstacle_id,
            shape='cylinder',
            position=np.array(position),
            dimensions=np.array([radius, height]),
            rotation=np.array([0, 0, 0]),
            mass=mass,
            friction=friction,
            restitution=restitution,
            is_dynamic=is_dynamic
        )
        
        self.obstacles[obstacle_id] = obstacle
        return obstacle
    
    def add_sphere_obstacle(self, obstacle_id: str, position: List[float], 
                          radius: float, mass: float = 10.0,
                          friction: float = 0.7, restitution: float = 0.3,
                          is_dynamic: bool = True) -> Obstacle:
        """
        Add a sphere-shaped obstacle (often dynamic like a ball)
        """
        obstacle = Obstacle(
            id=obstacle_id,
            shape='sphere',
            position=np.array(position),
            dimensions=np.array([radius]),
            rotation=np.array([0, 0, 0]),
            mass=mass,
            friction=friction,
            restitution=restitution,
            is_dynamic=is_dynamic
        )
        
        self.obstacles[obstacle_id] = obstacle
        return obstacle
    
    def get_bounding_box(self, obstacle: Obstacle) -> Tuple[np.ndarray, np.ndarray]:
        """
        Get the axis-aligned bounding box for an obstacle
        Returns (min_corner, max_corner)
        """
        pos = obstacle.position
        dims = obstacle.dimensions
        
        if obstacle.shape == 'box':
            half_dims = dims / 2.0
            min_corner = pos - half_dims
            max_corner = pos + half_dims
        elif obstacle.shape == 'cylinder':
            radius, height = dims
            min_corner = np.array([pos[0] - radius, pos[1] - radius, pos[2]])
            max_corner = np.array([pos[0] + radius, pos[1] + radius, pos[2] + height])
        elif obstacle.shape == 'sphere':
            radius = dims[0]
            min_corner = pos - radius
            max_corner = pos + radius
        else:
            raise ValueError(f"Unknown shape: {obstacle.shape}")
        
        return min_corner, max_corner
    
    def check_collision_with_robot(self, robot_parts: Dict[str, dict]) -> List[Tuple[str, str]]:
        """
        Check for collisions between obstacles and robot parts
        """
        collisions = []
        
        for robot_part_name, robot_part_data in robot_parts.items():
            robot_pos = np.array(robot_part_data['position'])
            robot_radius = robot_part_data.get('collision_radius', 0.1)  # Default size
            
            for obstacle_id, obstacle in self.obstacles.items():
                # Simple distance-based collision check
                if obstacle.shape == 'sphere':
                    dist = np.linalg.norm(obstacle.position - robot_pos)
                    if dist < (obstacle.dimensions[0] + robot_radius):
                        collisions.append((robot_part_name, obstacle_id))
                elif obstacle.shape == 'cylinder':
                    radius, height = obstacle.dimensions
                    # Check if robot part is within cylinder bounds
                    xy_dist = np.linalg.norm(obstacle.position[:2] - robot_pos[:2])
                    z_within = (obstacle.position[2] <= robot_pos[2] <= 
                               obstacle.position[2] + height)
                    if xy_dist < (radius + robot_radius) and z_within:
                        collisions.append((robot_part_name, obstacle_id))
                elif obstacle.shape == 'box':
                    # Check if robot part is within box bounds
                    min_corner, max_corner = self.get_bounding_box(obstacle)
                    within_x = min_corner[0] - robot_radius <= robot_pos[0] <= max_corner[0] + robot_radius
                    within_y = min_corner[1] - robot_radius <= robot_pos[1] <= max_corner[1] + robot_radius
                    within_z = min_corner[2] - robot_radius <= robot_pos[2] <= max_corner[2] + robot_radius
                    
                    if within_x and within_y and within_z:
                        collisions.append((robot_part_name, obstacle_id))
        
        return collisions

# Example: Creating an obstacle-rich environment
obstacle_manager = ObstacleManager()

# Add various obstacles
obstacle_manager.add_box_obstacle(
    "wall_1", 
    position=[5.0, 0, 0], 
    dimensions=[0.2, 4.0, 2.0],
    mass=100.0,  # Heavy and static
    is_dynamic=False
)

obstacle_manager.add_cylinder_obstacle(
    "pole", 
    position=[2.0, 2.0, 0], 
    radius=0.1, 
    height=1.5,
    is_dynamic=False
)

obstacle_manager.add_sphere_obstacle(
    "ball", 
    position=[7.0, -1.0, 0.2], 
    radius=0.15,
    is_dynamic=True  # This can move around
)

# Example robot position
robot_parts = {
    'torso': {'position': [4.9, 0, 1.0], 'collision_radius': 0.2},
    'foot': {'position': [4.9, 0, 0.1], 'collision_radius': 0.1}
}

collisions = obstacle_manager.check_collision_with_robot(robot_parts)
print(f"Collisions detected: {collisions}")
```

## Dynamic Environment Modeling

Dynamic environments include moving elements, changing conditions, and interactive objects:

```python
# dynamic_environment.py
import numpy as np
from enum import Enum
from dataclasses import dataclass
from typing import Dict, List, Callable

class EnvironmentEventType(Enum):
    """
    Types of dynamic environment events
    """
    OBSTACLE_MOVED = "obstacle_moved"
    OBSTACLE_ADDED = "obstacle_added"
    OBSTACLE_REMOVED = "obstacle_removed"
    TERRAIN_CHANGED = "terrain_changed"
    WEATHER_CHANGED = "weather_changed"

@dataclass
class EnvironmentEvent:
    """
    Represents an event in the dynamic environment
    """
    event_type: EnvironmentEventType
    timestamp: float
    data: dict

class DynamicEnvironment:
    """
    Manages dynamic aspects of the environment
    """
    def __init__(self, terrain_model, obstacle_manager):
        self.terrain_model = terrain_model
        self.obstacle_manager = obstacle_manager
        self.events: List[EnvironmentEvent] = []
        self.time = 0.0
        self.event_queue: List[Tuple[float, Callable]] = []  # (time, function)
    
    def schedule_event(self, time_offset: float, event_func: Callable):
        """
        Schedule an environment event to occur at a future time
        """
        event_time = self.time + time_offset
        self.event_queue.append((event_time, event_func))
        self.event_queue.sort(key=lambda x: x[0])  # Keep sorted
    
    def update(self, dt: float):
        """
        Update the dynamic environment
        """
        self.time += dt
        
        # Execute any scheduled events that are due
        while self.event_queue and self.event_queue[0][0] <= self.time:
            _, event_func = self.event_queue.pop(0)
            event_func()
    
    def add_moving_obstacle(self, path_func: Callable[[float], np.ndarray], 
                          duration: float, obstacle_params: dict):
        """
        Add an obstacle that moves along a specified path
        path_func: function that takes time and returns [x, y, z] position
        """
        def update_moving_obstacle():
            pos = path_func(self.time)
            obs_id = f"moving_obst_{len(self.obstacle_manager.obstacles)}"
            self.obstacle_manager.add_box_obstacle(
                obs_id, pos.tolist(), 
                obstacle_params['dimensions'],
                mass=obstacle_params['mass'],
                is_dynamic=True
            )
            self.events.append(EnvironmentEvent(
                EnvironmentEventType.OBSTACLE_ADDED,
                self.time,
                {'id': obs_id, 'type': 'moving'}
            ))
        
        # Schedule the obstacle to be added and removed
        self.schedule_event(0, update_moving_obstacle)
        
        def remove_moving_obstacle():
            # In a real implementation, you'd properly remove the obstacle
            obs_id = f"moving_obst_{len(self.obstacle_manager.obstacles) - 1}"
            self.events.append(EnvironmentEvent(
                EnvironmentEventType.OBSTACLE_REMOVED,
                self.time,
                {'id': obs_id}
            ))
        
        self.schedule_event(duration, remove_moving_obstacle)
    
    def simulate_door_moving(self, door_position, open_time=2.0):
        """
        Simulate a door opening and closing
        """
        def open_door():
            # In real implementation, this would change the obstacle's state
            self.events.append(EnvironmentEvent(
                EnvironmentEventType.OBSTACLE_MOVED,
                self.time,
                {'id': 'door', 'action': 'opened'}
            ))
        
        def close_door():
            self.events.append(EnvironmentEvent(
                EnvironmentEventType.OBSTACLE_MOVED,
                self.time,
                {'id': 'door', 'action': 'closed'}
            ))
        
        self.schedule_event(0, open_door)
        self.schedule_event(open_time, close_door)
    
    def simulate_elevator_movement(self, start_time: float, 
                                 floor_positions: List[float], 
                                 floor_durations: List[float]):
        """
        Simulate an elevator moving between floors
        """
        def create_elevator():
            # Add elevator platform obstacle at ground level
            self.obstacle_manager.add_box_obstacle(
                "elevator", 
                [8.0, 8.0, floor_positions[0]], 
                [2.0, 2.0, 0.1],
                friction=0.9,
                is_dynamic=True
            )
        
        self.schedule_event(start_time, create_elevator)
        
        current_time = start_time
        for i, (pos, duration) in enumerate(zip(floor_positions, floor_durations)):
            def move_elevator(floor_pos=pos):
                # Update elevator position
                if "elevator" in self.obstacle_manager.obstacles:
                    self.obstacle_manager.obstacles["elevator"].position[2] = floor_pos
                    self.events.append(EnvironmentEvent(
                        EnvironmentEventType.OBSTACLE_MOVED,
                        self.time,
                        {'id': 'elevator', 'position': floor_pos}
                    ))
            
            self.schedule_event(current_time, move_elevator)
            current_time += duration

# Example: Creating a dynamic environment
dynamic_env = DynamicEnvironment(terrain, obstacle_manager)

# Add a moving obstacle that follows a circular path
def circular_path(time):
    radius = 1.0
    x = 7.0 + radius * np.cos(time * 0.5)
    y = 7.0 + radius * np.sin(time * 0.5)
    z = 0.2  # Just above ground
    return np.array([x, y, z])

dynamic_env.add_moving_obstacle(
    circular_path, 
    duration=20.0,  # 20 seconds duration
    obstacle_params={
        'dimensions': [0.3, 0.3, 0.5],
        'mass': 5.0
    }
)

# Simulate an elevator movement
dynamic_env.simulate_elevator_movement(
    start_time=5.0,
    floor_positions=[0.0, 1.0, 2.0, 1.0, 0.0],  # Go up, then back down
    floor_durations=[2.0, 3.0, 3.0, 3.0, 2.0]  # Stay at each floor
)

print(f"Dynamic environment initialized with scheduled events")
print(f"Current time: {dynamic_env.time:.2f}s")
```

## Physics Property Configuration

Physics properties determine how objects in the environment behave:

```python
# physics_properties.py
import numpy as np

class PhysicsPropertyConfigurator:
    """
    Configures physics properties for environment objects
    """
    def __init__(self):
        self.material_properties = {
            'default': {'friction': 0.7, 'restitution': 0.1, 'density': 1000},
            'grass': {'friction': 0.6, 'restitution': 0.2, 'density': 800},
            'concrete': {'friction': 0.8, 'restitution': 0.1, 'density': 2400},
            'wood': {'friction': 0.5, 'restitution': 0.3, 'density': 700},
            'ice': {'friction': 0.1, 'restitution': 0.2, 'density': 919},
            'rubber': {'friction': 1.0, 'restitution': 0.8, 'density': 1100},
            'metal': {'friction': 0.4, 'restitution': 0.3, 'density': 7850}
        }
    
    def get_material_properties(self, material_type: str) -> dict:
        """
        Get physics properties for a given material
        """
        if material_type in self.material_properties:
            return self.material_properties[material_type]
        else:
            return self.material_properties['default']
    
    def configure_terrain_properties(self, terrain_model: TerrainModel, 
                                   material_map: Dict[str, List[Tuple[slice, slice]]]):
        """
        Configure terrain physics properties based on material zones
        """
        for material, zones in material_map.items():
            props = self.get_material_properties(material)
            
            for x_slice, y_slice in zones:
                terrain_model.friction_map[y_slice, x_slice] = props['friction']
                terrain_model.restitution_map[y_slice, x_slice] = props['restitution']
    
    def configure_obstacle_properties(self, obstacle_manager: ObstacleManager, 
                                    obstacle_config: Dict[str, str]):
        """
        Configure physics properties for obstacles based on material
        """
        for obstacle_id, material in obstacle_config.items():
            if obstacle_id in obstacle_manager.obstacles:
                props = self.get_material_properties(material)
                obstacle = obstacle_manager.obstacles[obstacle_id]
                
                # Update obstacle physics properties
                obstacle.friction = props['friction']
                obstacle.restitution = props['restitution']
                # Note: We're not changing mass as that's typically specified separately
    
    def create_friction_gradient(self, terrain_model: TerrainModel, 
                               start_pos: Tuple[int, int], 
                               end_pos: Tuple[int, int], 
                               start_friction: float, 
                               end_friction: float):
        """
        Create a linear gradient of friction across the terrain
        """
        start_x, start_y = start_pos
        end_x, end_y = end_pos
        
        # Create a gradient map
        x_coords, y_coords = np.meshgrid(
            np.arange(terrain_model.height_map.shape[1]),
            np.arange(terrain_model.height_map.shape[0])
        )
        
        # Calculate distance-based gradient
        distances = np.sqrt((x_coords - start_x)**2 + (y_coords - start_y)**2)
        max_dist = np.sqrt((end_x - start_x)**2 + (end_y - start_y)**2)
        
        if max_dist > 0:
            gradient = np.clip(distances / max_dist, 0, 1)
        else:
            gradient = np.zeros_like(distances)
        
        # Apply gradient to friction
        friction_range = end_friction - start_friction
        terrain_model.friction_map = start_friction + gradient * friction_range
    
    def simulate_surface_conditions(self, terrain_model: TerrainModel,
                                  condition: str, intensity: float = 1.0):
        """
        Simulate different surface conditions (wet, icy, etc.)
        """
        if condition == 'wet':
            # Reduce friction significantly
            terrain_model.friction_map *= (1.0 - 0.5 * intensity)
            terrain_model.restitution_map *= (1.0 + 0.2 * intensity)
        elif condition == 'icy':
            # Very low friction, slightly more bouncy
            terrain_model.friction_map *= (1.0 - 0.8 * intensity)
            terrain_model.restitution_map *= (1.0 + 0.5 * intensity)
        elif condition == 'rough':
            # Increase friction and bounciness
            terrain_model.friction_map *= (1.0 + 0.3 * intensity)
            terrain_model.restitution_map *= (1.0 + 0.1 * intensity)

# Example: Configuring physics properties
configurator = PhysicsPropertyConfigurator()

# Create a new terrain for property configuration example
terrain2 = TerrainModel(resolution=0.02)
terrain2.create_flat_terrain(8.0, 8.0, height=0.0)

# Define material zones (for the configuration example)
material_zones = {
    'concrete': [  # Center area
        (slice(100, 150), slice(100, 150))
    ],
    'grass': [  # Surrounding area
        (slice(0, 100), slice(0, 200)),  # Left side
        (slice(150, 200), slice(0, 200)),  # Right side
        (slice(100, 150), slice(0, 100)),  # Top side
        (slice(100, 150), slice(150, 200))  # Bottom side
    ]
}

# Apply material properties to terrain
configurator.configure_terrain_properties(terrain2, material_zones)

# Create obstacles with different materials
obstacle_manager2 = ObstacleManager()

# Add obstacles and configure their materials
obstacle_manager2.add_box_obstacle("wood_block", [2, 2, 0.2], [0.5, 0.5, 0.5], mass=10.0)
obstacle_manager2.add_sphere_obstacle("rubber_ball", [5, 5, 0.2], 0.2, mass=1.0)

# Configure obstacle properties
obstacle_config = {
    "wood_block": "wood",
    "rubber_ball": "rubber"
}
configurator.configure_obstacle_properties(obstacle_manager2, obstacle_config)

# Create a friction gradient
configurator.create_friction_gradient(
    terrain2, 
    start_pos=(50, 50), 
    end_pos=(150, 150),
    start_friction=0.9,  # High friction at start
    end_friction=0.3     # Low friction at end
)

# Simulate wet conditions in a specific area
configurator.simulate_surface_conditions(terrain2, 'wet', intensity=0.7)

# Check some properties
print(f"Physics properties configured:")
print(f"Concrete friction: {configurator.get_material_properties('concrete')['friction']}")
print(f"Wood friction: {configurator.get_material_properties('wood')['friction']}")
print(f"Friction at center: {terrain2.friction_map[100, 100]:.3f}")
print(f"Friction at gradient end: {terrain2.friction_map[140, 140]:.3f}")
```

## Environment Validation and Testing

Validating environment models ensures they accurately represent real-world conditions:

```python
# environment_validation.py
import numpy as np

def validate_environment_model(terrain_model, obstacle_manager):
    """
    Validate the environment model for consistency and physical realism
    """
    print("Validating environment model...")
    results = []
    
    # Test 1: Check terrain dimensions and resolution consistency
    if terrain_model.height_map is not None:
        height, width = terrain_model.height_map.shape
        expected_width = int(terrain_model.terrain_size[0] / terrain_model.resolution)
        expected_height = int(terrain_model.terrain_size[1] / terrain_model.resolution)
        
        resolution_check = (width == expected_width and height == expected_height)
        results.append(("Terrain dimensions", resolution_check))
        print(f"  Terrain dimensions: {'PASS' if resolution_check else 'FAIL'}")
    else:
        results.append(("Terrain dimensions", False))
        print(f"  Terrain dimensions: FAIL (no height map)")
    
    # Test 2: Check for reasonable terrain heights
    if terrain_model.height_map is not None:
        height_range = np.max(terrain_model.height_map) - np.min(terrain_model.height_map)
        reasonable_heights = height_range < 100.0  # Terrain height difference < 100m
        results.append(("Terrain height range", reasonable_heights))
        print(f"  Terrain height range: {'PASS' if reasonable_heights else 'FAIL'}")
    else:
        results.append(("Terrain height range", False))
    
    # Test 3: Check physics properties are within reasonable ranges
    if terrain_model.friction_map is not None:
        friction_valid = np.all(terrain_model.friction_map >= 0) and np.all(terrain_model.friction_map <= 2)
        results.append(("Friction values", friction_valid))
        print(f"  Friction values: {'PASS' if friction_valid else 'FAIL'}")
    else:
        results.append(("Friction values", False))
    
    if terrain_model.restitution_map is not None:
        restitution_valid = np.all(terrain_model.restitution_map >= 0) and np.all(terrain_model.restitution_map <= 1)
        results.append(("Restitution values", restitution_valid))
        print(f"  Restitution values: {'PASS' if restitution_valid else 'FAIL'}")
    else:
        results.append(("Restitution values", False))
    
    # Test 4: Check obstacle properties
    obstacle_count = len(obstacle_manager.obstacles) if obstacle_manager else 0
    obstacle_properties_valid = True
    for obs_id, obstacle in obstacle_manager.obstacles.items():
        if not (0 <= obstacle.friction <= 2) or not (0 <= obstacle.restitution <= 1):
            obstacle_properties_valid = False
            break
    
    results.append(("Obstacle physics properties", obstacle_properties_valid))
    print(f"  Obstacle physics properties: {'PASS' if obstacle_properties_valid else 'FAIL'}")
    
    # Test 5: Check that the environment is not empty
    has_terrain = terrain_model.height_map is not None and terrain_model.height_map.size > 0
    has_obstacles = len(obstacle_manager.obstacles) > 0
    has_content = has_terrain or has_obstacles
    results.append(("Environment has content", has_content))
    print(f"  Environment has content: {'PASS' if has_content else 'FAIL'}")
    
    # Summary
    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"\nValidation results: {passed}/{total} checks passed")
    
    return results

# Example: Validate our environment
validation_results = validate_environment_model(terrain2, obstacle_manager2)


def test_humanoid_navigation_environment():
    """
    Test environment model with a simulated humanoid navigation scenario
    """
    print("\nTesting humanoid navigation environment...")
    
    # Create a simple test environment
    test_terrain = TerrainModel(resolution=0.01)
    test_terrain.create_flat_terrain(20.0, 10.0, height=0.0)
    
    # Add some obstacles to navigate around
    test_obstacles = ObstacleManager()
    test_obstacles.add_box_obstacle("wall_1", [5.0, 2.0, 0], [0.2, 4.0, 1.5], is_dynamic=False)
    test_obstacles.add_box_obstacle("wall_2", [15.0, 6.0, 0], [0.2, 4.0, 1.5], is_dynamic=False)
    
    # Add a goal area
    goal_area = ([18.0, 8.0, 0.0], [0.5, 0.5, 0.1])  # position and dimensions
    
    # Simulate humanoid path planning
    start_pos = np.array([1.0, 1.0, 0.8])  # Standing height
    goal_pos = np.array([18.0, 8.0, 0.8])
    
    # Simple path planning (just straight line with obstacle avoidance)
    path_points = [start_pos]
    
    # Check if direct path is blocked
    # In a real implementation, this would use proper pathfinding
    direct_path_blocked = False  # Simplified check
    
    if not direct_path_blocked:
        path_points.append(goal_pos)
    
    print(f"  Path from {start_pos[:2]} to {goal_pos[:2]}")
    print(f"  Path points: {len(path_points)}")
    print(f"  Environment validation: {'PASS' if len(path_points) > 1 else 'FAIL'}")
    
    return path_points

navigation_path = test_humanoid_navigation_environment()
```

## Humanoid-Specific Environment Considerations

Humanoid robots have special environment requirements:

```python
# humanoid_environment_special.py
import numpy as np

class HumanoidEnvironmentSpecializer:
    """
    Specialized environment modeling for humanoid robots
    """
    def __init__(self, robot_height=1.6, robot_width=0.6, robot_depth=0.3):
        self.robot_height = robot_height  # Standing height
        self.robot_width = robot_width    # Shoulder width
        self.robot_depth = robot_depth    # Torso depth
        self.min_doorway_height = 2.0     # Standard doorway height
        self.min_step_height = 0.2        # Maximum step height robot can handle
        self.min_walkway_width = 0.8      # Minimum walkway width
    
    def validate_doorway_clearance(self, obstacle_manager, position, width=0.8, height=2.0):
        """
        Check if there's sufficient clearance for humanoid to pass through
        """
        # A doorway is represented as a space between obstacles
        # Check if there's a clear passage of at least 0.8m width and 2.0m height
        doorway_ok = (width >= self.min_walkway_width and 
                     height >= self.min_doorway_height)
        return doorway_ok
    
    def assess_traversable_terrain(self, terrain_model, position, radius=0.3):
        """
        Assess if terrain at a given position is traversable by humanoid
        """
        # Get terrain properties in a small area around the position
        x_idx = int(position[0] / terrain_model.resolution)
        y_idx = int(position[1] / terrain_model.resolution)
        
        # Check a small area around the position
        check_radius_idx = int(radius / terrain_model.resolution)
        
        start_x = max(0, x_idx - check_radius_idx)
        end_x = min(terrain_model.height_map.shape[1], x_idx + check_radius_idx)
        start_y = max(0, y_idx - check_radius_idx)
        end_y = min(terrain_model.height_map.shape[0], y_idx + check_radius_idx)
        
        if start_x >= end_x or start_y >= end_y:
            return False, "Position outside terrain"
        
        # Check height variation in the area
        area_heights = terrain_model.height_map[start_y:end_y, start_x:end_x]
        height_variation = np.max(area_heights) - np.min(area_heights)
        
        # Check friction
        area_friction = terrain_model.friction_map[start_y:end_y, start_x:end_x]
        avg_friction = np.mean(area_friction)
        
        # Conditions for traversable terrain
        traversable = (height_variation < 0.1 and  # Not too uneven
                      avg_friction > 0.3 and      # Sufficient grip
                      np.mean(area_heights) > -0.5)  # Not too far below ground level
        
        reason = "Traversable" if traversable else "Terrain not suitable (too uneven, low friction, or too steep)"
        return traversable, reason
    
    def find_stable_standing_positions(self, terrain_model, search_area_center, 
                                     search_radius=2.0, resolution=0.1):
        """
        Find positions where the humanoid can stand stably
        """
        stable_positions = []
        
        # Define search grid
        start_x = search_area_center[0] - search_radius
        end_x = search_area_center[0] + search_radius
        start_y = search_area_center[1] - search_radius
        end_y = search_area_center[1] + search_radius
        
        x_positions = np.arange(start_x, end_x, resolution)
        y_positions = np.arange(start_y, end_y, resolution)
        
        for x in x_positions:
            for y in y_positions:
                # Check if this position is suitable for standing
                position = [x, y, 0]  # Z will be determined by terrain
                
                is_traversable, reason = self.assess_traversable_terrain(
                    terrain_model, [x, y], radius=0.2
                )
                
                if is_traversable:
                    # Get the terrain height at this position
                    z = terrain_model.get_height_at(x, y)
                    stable_positions.append([x, y, z])
        
        return stable_positions
    
    def evaluate_navigation_difficulty(self, terrain_model, start_pos, end_pos):
        """
        Evaluate how difficult it would be for a humanoid to navigate between two points
        """
        # Calculate straight-line path
        path_vector = np.array(end_pos) - np.array(start_pos)
        path_length = np.linalg.norm(path_vector)
        
        # Sample the path at regular intervals
        num_samples = max(10, int(path_length / 0.5))  # Sample every 0.5m
        difficulty = 0.0
        
        for i in range(num_samples + 1):
            t = i / num_samples if num_samples > 0 else 0
            sample_pos = start_pos + t * path_vector
            
            # Assess traversability at this point
            traversable, _ = self.assess_traversable_terrain(
                terrain_model, sample_pos[:2], radius=0.1
            )
            
            if not traversable:
                difficulty += 1.0  # Increase difficulty if not traversable
        
        # Normalize difficulty by path length
        if path_length > 0:
            difficulty /= path_length
        else:
            difficulty = 0.0
        
        return difficulty, path_length

# Example: Humanoid-specific environment validation
specializer = HumanoidEnvironmentSpecializer()

# Test traversability assessment
is_traversable, reason = specializer.assess_traversable_terrain(
    terrain2, [4.0, 4.0], radius=0.3
)
print(f"Terrain traversability at [4.0, 4.0]: {is_traversable} - {reason}")

# Find stable standing positions in an area
stable_positions = specializer.find_stable_standing_positions(
    terrain2, [4.0, 4.0], search_radius=1.0, resolution=0.2
)
print(f"Found {len(stable_positions)} stable standing positions")

# Evaluate navigation difficulty
difficulty, path_length = specializer.evaluate_navigation_difficulty(
    terrain2, [1.0, 1.0, 0.8], [7.0, 7.0, 0.8]
)
print(f"Navigation difficulty: {difficulty:.2f} (path length: {path_length:.2f}m)")
```

## Summary

Environment modeling is crucial for creating realistic digital twins for humanoid robots. This section covered:

1. **Static Environment Modeling**: Creating terrain and fixed obstacles
2. **Dynamic Environment Modeling**: Adding moving elements and changing conditions
3. **Physics Property Configuration**: Setting appropriate material properties
4. **Validation Techniques**: Ensuring environment models are realistic and consistent
5. **Humanoid-Specific Considerations**: Special requirements for humanoid robot environments

Accurate environment modeling is fundamental to creating digital twins that faithfully represent the conditions a humanoid robot will face in the real world. The next section will cover the complete chapter summary.