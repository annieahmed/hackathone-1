---
title: Perception & Navigation Systems for Humanoid Robots
sidebar_position: 4
---

# Perception & Navigation Systems for Humanoid Robots

## Learning Objectives

By the end of this section, you will be able to:

- Implement perception systems for humanoid robots in Isaac Sim
- Configure sensors for environment mapping and localization
- Set up navigation stack for humanoid robot path planning and obstacle avoidance
- Integrate perception data with navigation planning
- Implement human-aware navigation for social robotics applications
- Optimize perception and navigation pipelines for real-time performance

## Introduction to Humanoid Perception and Navigation

Humanoid robot perception and navigation presents unique challenges compared to wheeled robots:

1. **Bipedal Locomotion**: Requires balance-aware navigation planning
2. **Human-like Perspective**: Sensors positioned at human eye level
3. **Social Navigation**: Need to navigate safely around humans
4. **Complex Dynamics**: Balance and stability during motion
5. **Multi-modal Perception**: Integration of various sensors for full awareness

Isaac Sim provides the simulation environment necessary to develop and test these complex perception and navigation systems.

## Sensor Configuration for Humanoid Navigation

Humanoid robots require specific sensor configurations for effective perception and navigation:

```python
# humanoid_sensors.py
import omni
from pxr import Gf, Sdf, UsdGeom
from omni.isaac.core.utils.prims import create_prim
from omni.isaac.sensor import _sensor
import carb

class HumanoidPerceptionConfig:
    """
    Configure perception sensors for humanoid robot navigation
    """
    def __init__(self, stage):
        self.stage = stage
        self.sensor_configs = {}
        self.perception_nodes = []

    def add_head_mounted_camera(self, 
                               robot_path,
                               camera_name="head_camera",
                               position=(0.2, 0.0, 0.0),  # Relative to head/link
                               rotation=(0, 0, 0)):
        """
        Add head-mounted RGB-D camera for humanoid perception
        
        Args:
            robot_path: Path to the robot root
            camera_name: Name for the camera
            position: Position relative to the mount point
            rotation: Rotation relative to the mount point (in radians)
        """
        camera_path = f"{robot_path}/sensors/{camera_name}"
        
        # Create camera prim
        camera_prim = create_prim(
            prim_path=camera_path,
            prim_type="Camera",
            position=position,
            orientation=self._euler_to_quaternion(rotation)
        )
        
        # Configure camera properties
        camera = UsdGeom.Camera(camera_prim)
        camera.CreateFocalLengthAttr(24.0)
        camera.CreateHorizontalApertureAttr(36.0 / 1000.0)  # Convert to meters
        camera.CreateVerticalApertureAttr(24.0 / 1000.0)
        camera.CreateClippingRangeAttr((0.1, 100.0))  # Near and far clipping
        
        # Configure sensor with Isaac Sim
        try:
            # In Isaac Sim, we create the sensor using the sensor extension
            from omni.isaac.sensor import Camera
            camera_sensor = Camera(
                prim_path=camera_path,
                frequency=30,  # Hz
                resolution=(640, 480)  # Standard resolution
            )
            
            # Enable depth and segmentation if needed
            camera_sensor.add_data_type("depth")
            camera_sensor.add_data_type("instance_segmentation")
            
            self.perception_nodes.append(camera_sensor)
            carb.log_info(f"Head-mounted camera added: {camera_path}")
            
            return camera_path
            
        except Exception as e:
            carb.log_error(f"Failed to create camera sensor: {e}")
            return None

    def add_lidar_sensor(self, 
                        robot_path,
                        lidar_name="navigation_lidar",
                        position=(0.0, 0.0, 1.0),  # Positioned at torso level
                        rotation=(0, 0, 0),
                        lidar_params=None):
        """
        Add LiDAR sensor for environment mapping and obstacle detection
        
        Args:
            robot_path: Path to the robot root
            lidar_name: Name for the LiDAR sensor
            position: Position relative to robot
            rotation: Rotation relative to robot
            lidar_params: Dictionary with LiDAR parameters
        """
        if lidar_params is None:
            lidar_params = {
                "rotation_rate": 10,  # Hz
                "samples_per_ring": 640,
                "number_of_rings": 16,
                "horizontal_fov": 360,  # Degrees
                "vertical_fov": 30,     # Degrees
                "min_range": 0.1,       # Meters
                "max_range": 25.0       # Meters
            }
        
        lidar_path = f"{robot_path}/sensors/{lidar_name}"
        
        # In Isaac Sim, LiDAR is typically implemented as a rotating raycaster
        # For conceptual purposes, we'll create a placeholder
        lidar_prim = create_prim(
            prim_path=lidar_path,
            prim_type="Xform",  # Placeholder type
            position=position,
            orientation=self._euler_to_quaternion(rotation)
        )
        
        # Store configuration for later sensor creation
        self.sensor_configs[lidar_name] = {
            'path': lidar_path,
            'type': 'lidar',
            'params': lidar_params,
            'position': position,
            'rotation': rotation
        }
        
        carb.log_info(f"LiDAR sensor configured: {lidar_path}")
        return lidar_path

    def add_imu_sensor(self, 
                      robot_path,
                      link_name="torso",
                      imu_name="torso_imu",
                      noise_params=None):
        """
        Add IMU sensor for balance and orientation estimation
        """
        if noise_params is None:
            noise_params = {
                'linear_acceleration_noise_density': 0.0008,
                'linear_acceleration_random_walk': 0.00004,
                'angular_velocity_noise_density': 0.00014,
                'angular_velocity_random_walk': 0.000007
            }
        
        imu_path = f"{robot_path}/{link_name}/{imu_name}"
        
        # Create IMU prim (in real implementation, this would interface with Isaac Sim's IMU system)
        imu_prim = create_prim(
            prim_path=imu_path,
            prim_type="Xform"
        )
        
        self.sensor_configs[imu_name] = {
            'path': imu_path,
            'type': 'imu',
            'noise_params': noise_params,
            'mount_link': link_name
        }
        
        carb.log_info(f"IMU sensor configured: {imu_path}")
        return imu_path

    def add_foot_pressure_sensors(self, robot_path):
        """
        Add pressure sensors to feet for ground contact detection
        """
        foot_sensors = []
        
        # Add sensors to both feet
        for foot_name in ["left_foot", "right_foot"]:
            foot_sensor_path = f"{robot_path}/{foot_name}/contact_sensor"
            
            # Create contact sensor prim
            foot_prim = create_prim(
                prim_path=foot_sensor_path,
                prim_type="Xform"
            )
            
            # Configure contact sensor properties
            self.sensor_configs[f"{foot_name}_contact"] = {
                'path': foot_sensor_path,
                'type': 'contact',
                'mount_link': foot_name,
                'contact_threshold': 5.0  # Newtons
            }
            
            foot_sensors.append(foot_sensor_path)
        
        carb.log_info(f"Foot contact sensors configured: {foot_sensors}")
        return foot_sensors

    def _euler_to_quaternion(self, rotation):
        """
        Convert Euler rotation (radians) to quaternion
        """
        import math
        
        roll, pitch, yaw = rotation
        
        # Convert Euler to quaternion
        cy = math.cos(yaw * 0.5)
        sy = math.sin(yaw * 0.5)
        cp = math.cos(pitch * 0.5)
        sp = math.sin(pitch * 0.5)
        cr = math.cos(roll * 0.5)
        sr = math.sin(roll * 0.5)
        
        w = cr * cp * cy + sr * sp * sy
        x = sr * cp * cy - cr * sp * sy
        y = cr * sp * cy + sr * cp * sy
        z = cr * cp * sy - sr * sp * cy
        
        return Gf.Quatf(w, x, y, z)

    def setup_complete_perception_suite(self, robot_path):
        """
        Set up a complete perception suite for humanoid navigation
        """
        sensors = {}
        
        # Head-mounted RGB-D camera for environment perception
        sensors['head_camera'] = self.add_head_mounted_camera(
            robot_path=robot_path,
            camera_name="rgb_depth_camera",
            position=(0.2, 0.0, 0.1),  # 20cm forward, 10cm up from head
            rotation=(0, 0, 0)
        )
        
        # Torso-mounted LiDAR for 360° environment mapping
        sensors['navigation_lidar'] = self.add_lidar_sensor(
            robot_path=robot_path,
            lidar_name="navigation_lidar",
            position=(0.0, 0.0, 0.8),  # At torso level
            rotation=(0, 0, 0)
        )
        
        # IMU in torso for balance and orientation
        sensors['torso_imu'] = self.add_imu_sensor(
            robot_path=robot_path,
            link_name="torso",
            imu_name="torso_imu"
        )
        
        # Foot contact sensors for gait control
        foot_sensors = self.add_foot_pressure_sensors(robot_path)
        sensors['foot_contacts'] = foot_sensors
        
        # Arm-mounted cameras for manipulation perception (optional)
        sensors['left_hand_camera'] = self.add_head_mounted_camera(
            robot_path=robot_path,
            camera_name="left_hand_camera",
            position=(0.1, 0.05, 0.0),  # On left hand
            rotation=(1.57, 0, 1.57)  # Looking forward
        )
        
        sensors['right_hand_camera'] = self.add_head_mounted_camera(
            robot_path=robot_path,
            camera_name="right_hand_camera",
            position=(0.1, -0.05, 0.0),  # On right hand
            rotation=(1.57, 0, 1.57)  # Looking forward
        )
        
        carb.log_info("Complete humanoid perception suite configured")
        return sensors


# Example usage:
# stage = omni.usd.get_context().get_stage()
# perception_config = HumanoidPerceptionConfig(stage)
# sensors = perception_config.setup_complete_perception_suite("/World/HumanoidRobot")
```

### Environment Mapping and Localization

Humanoid robots need robust mapping and localization for effective navigation:

```python
# localization_mapping.py
import numpy as np
import omni
from pxr import Gf, Sdf
import carb
import asyncio
from typing import Dict, List, Tuple

class HumanoidMappingLocalization:
    """
    Mapping and localization system for humanoid robots in Isaac Sim
    """
    def __init__(self, stage):
        self.stage = stage
        self.map_resolution = 0.05  # 5cm per cell
        self.map_size = (20, 20)  # 20m x 20m map
        self.global_map = None
        self.robot_pose = np.array([0.0, 0.0, 0.0])  # x, y, theta
        self.local_maps = {}  # Maps for different floors/areas
        
        # Initialize occupancy grid
        self.initialize_occupancy_grid()
        
        # Sensor data buffers
        self.lidar_data_buffer = []
        self.camera_data_buffer = []
        self.imu_data_buffer = []
        
        # Localization parameters
        self.particle_filter_size = 1000
        self.particles = np.zeros((self.particle_filter_size, 3))  # x, y, theta for each particle
        self.weights = np.ones(self.particle_filter_size) / self.particle_filter_size

    def initialize_occupancy_grid(self):
        """
        Initialize the global occupancy grid map
        """
        width_cells = int(self.map_size[0] / self.map_resolution)
        height_cells = int(self.map_size[1] / self.map_resolution)
        
        # Create occupancy grid (values: -1=unknown, 0=free, 1=occupied)
        self.global_map = np.full((height_cells, width_cells), -1, dtype=np.int8)
        
        # Add robot starting position
        center_x = width_cells // 2
        center_y = height_cells // 2
        self.robot_pose = np.array([center_x * self.map_resolution, 
                                  center_y * self.map_resolution, 0.0])
        
        carb.log_info(f"Occupancy grid initialized: {width_cells}x{height_cells} at {self.map_resolution}m resolution")

    def process_lidar_scan(self, lidar_data):
        """
        Process LiDAR scan data to update occupancy grid
        
        Args:
            lidar_data: Raw LiDAR scan data
        """
        # Convert LiDAR data to 2D point cloud in robot frame
        # (In real implementation, lidar_data would have specific format)
        ranges = lidar_data.get('ranges', [])
        angles = lidar_data.get('angles', [])
        
        if len(ranges) != len(angles):
            carb.log_warn("Lidar ranges and angles have different lengths")
            return
        
        # Robot's current position and orientation
        robot_x, robot_y, robot_theta = self.robot_pose
        
        # Process each range reading
        for i, (angle_relative_to_robot, range_val) in enumerate(zip(angles, ranges)):
            if range_val > lidar_data.get('max_range', 25.0) or range_val < lidar_data.get('min_range', 0.1):
                continue  # Invalid reading
                
            # Convert to world coordinates
            angle_world = robot_theta + angle_relative_to_robot
            world_x = robot_x + range_val * np.cos(angle_world)
            world_y = robot_y + range_val * np.sin(angle_world)
            
            # Convert world coordinates to grid indices
            grid_x = int((world_x + self.map_size[0]/2) / self.map_resolution)
            grid_y = int((world_y + self.map_size[1]/2) / self.map_resolution)
            
            # Check bounds
            if (0 <= grid_x < self.global_map.shape[1] and 
                0 <= grid_y < self.global_map.shape[0]):
                # Mark as occupied
                self.global_map[grid_y, grid_x] = 1
                
                # Update along the ray from robot to detected obstacle
                # (Ray tracing to mark free space)
                self._update_ray(robot_x, robot_y, world_x, world_y)
        
        carb.log_debug(f"Lidar scan processed: {len(ranges)} points, map updated")

    def _update_ray(self, start_x, start_y, end_x, end_y):
        """
        Update grid cells along a ray from start to end
        Marks free space along the ray until the end point (occupied)
        """
        # Convert world coordinates to grid indices
        start_grid_x = int((start_x + self.map_size[0]/2) / self.map_resolution)
        start_grid_y = int((start_y + self.map_size[1]/2) / self.map_resolution)
        end_grid_x = int((end_x + self.map_size[0]/2) / self.map_resolution)
        end_grid_y = int((end_y + self.map_size[1]/2) / self.map_resolution)
        
        # Use Bresenham's line algorithm to trace ray
        dx = abs(end_grid_x - start_grid_x)
        dy = abs(end_grid_y - start_grid_y)
        x_step = 1 if end_grid_x > start_grid_x else -1
        y_step = 1 if end_grid_y > start_grid_y else -1
        
        error = dx - dy
        x, y = start_grid_x, start_grid_y
        
        while x != end_grid_x or y != end_grid_y:
            if (0 <= x < self.global_map.shape[1] and 
                0 <= y < self.global_map.shape[0] and 
                self.global_map[y, x] == -1):  # Only update unknown cells
                self.global_map[y, x] = 0  # Mark as free
            
            # Check if we're close to the end point
            if abs(x - end_grid_x) <= 1 and abs(y - end_grid_y) <= 1:
                break
                
            # Bresenham algorithm step
            error2 = 2 * error
            if error2 > -dy:
                error -= dy
                x += x_step
            if error2 < dx:
                error += dx
                y += y_step
        
        # Mark endpoint as occupied
        if (0 <= end_grid_x < self.global_map.shape[1] and 
            0 <= end_grid_y < self.global_map.shape[0]):
            self.global_map[end_grid_y, end_grid_x] = 1

    def process_camera_data(self, camera_data):
        """
        Process camera data for semantic mapping
        """
        # In a real system, this would perform semantic segmentation
        # and use the results to enhance the map with semantic information
        depth_image = camera_data.get('depth', None)
        rgb_image = camera_data.get('rgb', None)
        
        if depth_image is not None:
            # Convert depth image to point cloud and integrate into map
            self._integrate_depth_into_map(depth_image, camera_data.get('camera_params', {}))

    def _integrate_depth_into_map(self, depth_image, camera_params):
        """
        Integrate depth data into the 2D occupancy map
        """
        # For this simplified version, we'll just update the map based on obstacles
        # detected in the depth image
        
        # Get camera parameters
        fx = camera_params.get('fx', 600)  # Focal length x
        fy = camera_params.get('fy', 600)  # Focal length y
        cx = camera_params.get('cx', 320)  # Principal point x
        cy = camera_params.get('cy', 240)  # Principal point y
        
        height, width = depth_image.shape
        
        # Sample points from the depth image
        step = max(1, height // 20)  # Reduce computation by sampling every nth row/column
        
        for v in range(0, height, step):
            for u in range(0, width, step):
                depth_val = depth_image[v, u]
                
                if depth_val > 0 and depth_val < 5.0:  # Valid depth between 0 and 5m
                    # Convert pixel coordinates to 3D point in camera frame
                    x_cam = (u - cx) * depth_val / fx
                    y_cam = (v - cy) * depth_val / fy
                    z_cam = depth_val
                    
                    # Convert to world frame (simplified - assumes camera level with ground)
                    # In real implementation, need to account for camera extrinsics
                    world_x = self.robot_pose[0] + x_cam
                    world_y = self.robot_pose[1] + y_cam
                    
                    # Convert to grid coordinates
                    grid_x = int((world_x + self.map_size[0]/2) / self.map_resolution)
                    grid_y = int((world_y + self.map_size[1]/2) / self.map_resolution)
                    
                    # Update grid if valid
                    if (0 <= grid_x < self.global_map.shape[1] and 
                        0 <= grid_y < self.global_map.shape[0]):
                        # If depth is within walkable range, mark as potential obstacle
                        if 0.2 < z_cam < 1.0:  # Between 20cm and 1m (likely obstacles)
                            self.global_map[grid_y, grid_x] = 1

    def update_localization(self, sensor_data):
        """
        Update robot localization using particle filter
        """
        # Get sensor readings
        lidar_data = sensor_data.get('lidar', {})
        imu_data = sensor_data.get('imu', {})
        
        # Predict step: motion model based on control input and IMU
        self._prediction_step(imu_data, sensor_data.get('dt', 0.1))
        
        # Update step: weight particles based on observation likelihood
        self._update_step(lidar_data)
        
        # Resample particles based on weights
        self._resample_particles()
        
        # Estimate pose from particles
        self._estimate_pose_from_particles()

    def _prediction_step(self, imu_data, dt):
        """
        Prediction step of particle filter using motion model
        """
        # Simple motion model with IMU correction
        # In real implementation, this would use actual control commands
        # and IMU data to predict motion
        
        # For humanoid, we might have steps or smooth motion
        # Here we'll use a simple velocity model with IMU correction
        
        # Extract IMU data
        angular_velocity = np.array(imu_data.get('angular_velocity', [0, 0, 0]))
        linear_acceleration = np.array(imu_data.get('linear_acceleration', [0, 0, 9.81]))
        
        # Update robot orientation based on IMU gyroscope data
        delta_theta = angular_velocity[2] * dt  # Only consider yaw (around Z axis)
        
        for i in range(self.particle_filter_size):
            # Add noise to motion prediction
            noise_x = np.random.normal(0, 0.01)  # 1cm standard deviation
            noise_y = np.random.normal(0, 0.01)
            noise_theta = np.random.normal(0, 0.01)  # About 0.57 degrees
            
            # Update particle pose based on previous pose and motion
            # This is simplified - in reality, would use actual commanded motion
            self.particles[i, 0] += noise_x  # Add some forward motion
            self.particles[i, 1] += noise_y
            self.particles[i, 2] += delta_theta + noise_theta

    def _update_step(self, lidar_data):
        """
        Update step of particle filter using sensor likelihood
        """
        # Calculate likelihood of each particle based on LiDAR data
        for i in range(self.particles.size // 3):  # Number of particles
            particle_pose = self.particles[i]
            likelihood = self._calculate_particle_likelihood(particle_pose, lidar_data)
            self.weights[i] *= likelihood
        
        # Normalize weights
        total_weight = np.sum(self.weights)
        if total_weight > 0:
            self.weights /= total_weight
        else:
            # If all weights are zero, reset uniform weights
            self.weights.fill(1.0 / self.particle_filter_size)

    def _calculate_particle_likelihood(self, particle_pose, lidar_data):
        """
        Calculate the likelihood of a particle given sensor data
        """
        # Simplified likelihood calculation
        # In reality, this would compare expected vs observed LiDAR readings
        
        x, y, theta = particle_pose
        
        # Calculate how well the particle's predicted observations match actual observations
        # This is a simplified version - real implementation would compare
        # the expected LiDAR returns based on map at particle pose vs actual readings
        
        # For now, use a simple approach: particles near obstacles that don't see them are less likely
        grid_x = int((x + self.map_size[0]/2) / self.map_resolution)
        grid_y = int((y + self.map_size[1]/2) / self.map_resolution)
        
        if (0 <= grid_x < self.global_map.shape[1] and 
            0 <= grid_y < self.global_map.shape[0]):
            # If particle is in occupied space, reduce likelihood
            if self.global_map[grid_y, grid_x] == 1:
                return 0.1  # Low likelihood for particles in occupied space
            else:
                return 1.0  # Higher likelihood for particles in free space
        else:
            return 0.0  # Zero likelihood for particles outside map bounds

    def _resample_particles(self):
        """
        Resample particles based on their weights
        """
        # Resample particles using low-variance resampling
        new_particles = np.zeros_like(self.particles)
        
        # Calculate cumulative sum of weights
        cumulative_weights = np.cumsum(self.weights)
        
        # Generate random starting point
        r = np.random.random() / self.particle_filter_size
        
        i = 0
        for j in range(self.particle_filter_size):
            U = r + j / self.particle_filter_size
            
            while cumulative_weights[i] < U and i < self.particle_filter_size - 1:
                i += 1
            
            new_particles[j] = self.particles[i]
        
        # Reset weights
        self.particles = new_particles
        self.weights.fill(1.0 / self.particle_filter_size)

    def _estimate_pose_from_particles(self):
        """
        Estimate robot pose from particles
        """
        # Calculate weighted mean of particles
        weighted_sum = np.sum(self.particles.T * self.weights, axis=1)
        self.robot_pose[:2] = weighted_sum[:2]
        # For theta, use circular mean to handle angle wrapping
        exp_sum = np.sum(self.weights * np.exp(1j * self.particles[:, 2]))
        self.robot_pose[2] = np.angle(exp_sum)
        
        # Update map origin based on estimated pose for visualization
        carb.log_debug(f"Estimated pose: ({self.robot_pose[0]:.2f}, {self.robot_pose[1]:.2f}, {self.robot_pose[2]:.2f} rad)")

    def get_current_map(self):
        """
        Get the current map
        """
        return self.global_map.copy()

    def get_robot_pose(self):
        """
        Get the current estimated robot pose
        """
        return self.robot_pose.copy()

    def save_map(self, filename):
        """
        Save the current map to file
        """
        import pickle
        map_data = {
            'map': self.global_map,
            'resolution': self.map_resolution,
            'size': self.map_size,
            'robot_pose': self.robot_pose
        }
        
        with open(filename, 'wb') as f:
            pickle.dump(map_data, f)
        
        carb.log_info(f"Map saved to: {filename}")

    def load_map(self, filename):
        """
        Load a map from file
        """
        import pickle
        
        with open(filename, 'rb') as f:
            map_data = pickle.load(f)
        
        self.global_map = map_data['map']
        self.map_resolution = map_data['resolution']
        self.map_size = map_data['size']
        self.robot_pose = map_data['robot_pose']
        
        carb.log_info(f"Map loaded from: {filename}")


# Example usage:
# stage = omni.usd.get_context().get_stage()
# mapper = HumanoidMappingLocalization(stage)
# 
# # Process sensor data (in simulation loop)
# sensor_data = {
#     'lidar': {'ranges': [...], 'angles': [...]},
#     'imu': {'angular_velocity': [0, 0, 0.1], 'linear_acceleration': [0, 0, 9.8]},
#     'dt': 0.1
# }
# 
# mapper.process_lidar_scan(sensor_data['lidar'])
# mapper.update_localization(sensor_data)
# 
# current_map = mapper.get_current_map()
# estimated_pose = mapper.get_robot_pose()
```

### Navigation System Implementation

The navigation system for humanoid robots must handle the complexities of bipedal locomotion:

```python
# navigation_system.py
import numpy as np
import heapq
import carb
from typing import List, Tuple, Dict
from dataclasses import dataclass
import math

@dataclass
class Waypoint:
    """
    Navigation waypoint with additional humanoid-specific properties
    """
    x: float
    y: float
    z: float = 0.0  # Height (for multi-floor navigation)
    orientation: float = 0.0  # Heading direction in radians
    approach_radius: float = 0.5  # How close to consider as reached
    tolerance: float = 0.2  # Acceptable deviation
    action: str = "move"  # What to do at waypoint ("move", "pause", "manipulate")

class HumanoidNavigationPlanner:
    """
    Navigation planner optimized for humanoid robot characteristics
    """
    def __init__(self, mapping_system):
        self.mapping_system = mapping_system
        self.path = []
        self.current_waypoint_idx = 0
        self.global_plan_frequency = 1.0  # Hz
        self.local_plan_frequency = 10.0  # Hz
        self.last_global_plan_time = 0.0
        
        # Humanoid-specific parameters
        self.step_length = 0.3  # Maximum step length for bipedal walking
        self.max_turn_angle = 0.5  # Maximum turn in radians per step
        self.step_height = 0.05   # Typical step height for ground clearance
        self.com_height = 0.8     # Center of mass height
        self.base_radius = 0.2    # Radius of robot base for collision checking
        
        # Navigation parameters
        self.inflation_radius = 0.5  # For obstacle avoidance
        self.min_distance_to_obstacles = 0.4
        self.lookahead_distance = 1.0
        self.max_path_length = 1000  # Maximum path length in waypoints

    def plan_path(self, start_pos: Tuple[float, float], 
                  goal_pos: Tuple[float, float],
                  dynamic_obstacles: List = None) -> List[Tuple[float, float]]:
        """
        Plan a path from start to goal position
        
        Args:
            start_pos: Starting position (x, y)
            goal_pos: Goal position (x, y)
            dynamic_obstacles: List of dynamic obstacles with positions and velocities
            
        Returns:
            List of waypoints as (x, y) tuples
        """
        # First, check if goal is reachable
        start_cell = self._world_to_grid_coords(start_pos[0], start_pos[1])
        goal_cell = self._world_to_grid_coords(goal_pos[0], goal_pos[1])
        
        if not self._is_position_traversable(start_pos) or not self._is_position_traversable(goal_pos):
            carb.log_warn(f"Start {start_pos} or goal {goal_pos} is in occupied space")
            return []
        
        # Use A* path planning on the occupancy grid
        path_cells = self._astar_pathfinding(start_cell, goal_cell)
        
        if not path_cells:
            carb.log_warn("No path found with A*")
            return []
        
        # Convert path cells back to world coordinates
        world_path = [self._grid_to_world_coords(cell[0], cell[1]) for cell in path_cells]
        
        # Smooth the path considering humanoid capabilities
        smoothed_path = self._smooth_path_for_humanoid(world_path)
        
        # Add intermediate waypoints for humanoid gait
        detailed_path = self._add_gait_waypoints(smoothed_path)
        
        carb.log_info(f"Path planned: {len(detailed_path)} waypoints from {start_pos} to {goal_pos}")
        return detailed_path

    def _astar_pathfinding(self, start_cell: Tuple[int, int], 
                          goal_cell: Tuple[int, int]) -> List[Tuple[int, int]]:
        """
        A* pathfinding algorithm on the occupancy grid
        """
        map_data = self.mapping_system.get_current_map()
        
        rows, cols = map_data.shape
        
        # Check if start and goal are valid
        if (not (0 <= start_cell[0] < cols and 0 <= start_cell[1] < rows) or
            not (0 <= goal_cell[0] < cols and 0 <= goal_cell[1] < rows)):
            return []
        
        # Check if goal is traversable
        if map_data[goal_cell[1], goal_cell[0]] == 1:  # Occupied
            return []
        
        # Directions for 8-connectivity (including diagonals)
        directions = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        ]
        
        # Cost for each direction (diagonal vs orthogonal)
        direction_costs = [
            math.sqrt(2), 1.0, math.sqrt(2),
            1.0,          1.0,
            math.sqrt(2), 1.0, math.sqrt(2)
        ]
        
        # Initialize open and closed sets
        open_set = [(0, start_cell)]  # (f_score, (x, y))
        heapq.heapify(open_set)
        
        # Initialize sets for tracking
        came_from = {}  # For reconstructing path
        g_score = {start_cell: 0}
        f_score = {start_cell: self._heuristic(start_cell, goal_cell)}
        
        while open_set:
            current = heapq.heappop(open_set)[1]
            
            if current == goal_cell:
                # Reconstruct path
                path = []
                current = goal_cell
                while current in came_from:
                    path.append(current)
                    current = came_from[current]
                path.append(start_cell)
                path.reverse()
                return path
            
            # Consider neighbors
            for dir_idx, direction in enumerate(directions):
                neighbor = (current[0] + direction[0], current[1] + direction[1])
                
                # Check bounds
                if not (0 <= neighbor[0] < cols and 0 <= neighbor[1] < rows):
                    continue
                
                # Check if occupied or inflated obstacle
                if self._is_occupied_with_inflation(neighbor, self.inflation_radius):
                    continue
                
                # Calculate tentative g_score
                tentative_g_score = g_score[current] + direction_costs[dir_idx]
                
                # If this path to neighbor is better than any previous one
                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = g_score[neighbor] + self._heuristic(neighbor, goal_cell)
                    
                    # Add to open set if not already there
                    if neighbor not in [item[1] for item in open_set]:
                        heapq.heappush(open_set, (f_score[neighbor], neighbor))
        
        # No path found
        return []

    def _heuristic(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
        """
        Heuristic function for A* (Euclidean distance)
        """
        return math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)

    def _is_occupied_with_inflation(self, cell_pos: Tuple[int, int], inflation_radius: float) -> bool:
        """
        Check if a cell is occupied or within inflation radius of an obstacle
        """
        map_data = self.mapping_system.get_current_map()
        rows, cols = map_data.shape
        
        # Convert inflation radius to grid cells
        inflate_cells = int(inflation_radius / self.mapping_system.map_resolution)
        
        # Check cells in a square around the position
        for dx in range(-inflate_cells, inflate_cells + 1):
            for dy in range(-inflate_cells, inflate_cells + 1):
                check_x = cell_pos[0] + dx
                check_y = cell_pos[1] + dy
                
                if (0 <= check_x < cols and 0 <= check_y < rows and 
                    map_data[check_y, check_x] == 1):  # Occupied
                    return True
        
        return False

    def _smooth_path_for_humanoid(self, path: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """
        Smooth path to make it more suitable for humanoid navigation
        """
        if len(path) <= 2:
            return path
        
        # Use path smoothing technique (iterative smoothing)
        smoothed_path = path[:]
        
        # Apply smoothing iteratively
        for iteration in range(5):  # Maximum 5 smoothing iterations
            improved = False
            for i in range(1, len(smoothed_path) - 1):
                point_before = smoothed_path[i-1]
                point_after = smoothed_path[i+1]
                
                # Try shortcut: go directly from before to after
                if self._is_line_traversable(point_before, point_after):
                    # Replace current point with the shortcut
                    smoothed_path[i] = None  # Mark for removal
                    improved = True
            
            # Remove None entries
            smoothed_path = [p for p in smoothed_path if p is not None]
        
        return smoothed_path

    def _is_line_traversable(self, start_pos: Tuple[float, float], 
                           end_pos: Tuple[float, float]) -> bool:
        """
        Check if a straight line between two points is traversable
        """
        # Simple check: divide line into segments and check each
        steps = int(max(abs(end_pos[0]-start_pos[0]), abs(end_pos[1]-start_pos[1])) / 
                 self.mapping_system.map_resolution)
        steps = max(10, steps)  # Minimum number of steps to check
        
        step_x = (end_pos[0] - start_pos[0]) / steps
        step_y = (end_pos[1] - start_pos[1]) / steps
        
        for i in range(int(steps)):
            x = start_pos[0] + i * step_x
            y = start_pos[1] + i * step_y
            
            if not self._is_position_traversable((x, y)):
                return False
        
        return True

    def _add_gait_waypoints(self, path: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """
        Add additional waypoints to support humanoid gait patterns
        """
        if len(path) < 2:
            return path
        
        detailed_path = []
        
        for i in range(len(path) - 1):
            start_point = path[i]
            end_point = path[i + 1]
            
            # Calculate distance and add intermediate points based on step length
            dx = end_point[0] - start_point[0]
            dy = end_point[1] - start_point[1]
            distance = math.sqrt(dx*dx + dy*dy)
            
            # Add the start point
            if i == 0:
                detailed_path.append(start_point)
            
            # Add intermediate points if the segment is long enough
            if distance > self.step_length:
                num_steps = int(distance / self.step_length) + 1
                
                for step_idx in range(1, num_steps):
                    t = step_idx / num_steps
                    intermediate_x = start_point[0] + t * dx
                    intermediate_y = start_point[1] + t * dy
                    detailed_path.append((intermediate_x, intermediate_y))
            
            # Add the end point
            detailed_path.append(end_point)
        
        return detailed_path

    def _is_position_traversable(self, pos: Tuple[float, float]) -> bool:
        """
        Check if a world position is traversable by the humanoid robot
        """
        grid_pos = self._world_to_grid_coords(pos[0], pos[1])
        map_data = self.mapping_system.get_current_map()
        
        if (grid_pos[0] < 0 or grid_pos[0] >= map_data.shape[1] or 
            grid_pos[1] < 0 or grid_pos[1] >= map_data.shape[0]):
            return False  # Outside map
        
        # Check if the cell is free and not too close to obstacles
        return (map_data[grid_pos[1], grid_pos[0]] == 0 and  # Free space
                not self._is_occupied_with_inflation(grid_pos, self.min_distance_to_obstacles))

    def _world_to_grid_coords(self, x: float, y: float) -> Tuple[int, int]:
        """
        Convert world coordinates to grid coordinates
        """
        grid_x = int((x + self.mapping_system.map_size[0]/2) / self.mapping_system.map_resolution)
        grid_y = int((y + self.mapping_system.map_size[1]/2) / self.mapping_system.map_resolution)
        return (grid_x, grid_y)

    def _grid_to_world_coords(self, grid_x: int, grid_y: int) -> Tuple[float, float]:
        """
        Convert grid coordinates to world coordinates
        """
        x = (grid_x + 0.5) * self.mapping_system.map_resolution - self.mapping_system.map_size[0]/2
        y = (grid_y + 0.5) * self.mapping_system.map_resolution - self.mapping_system.map_size[1]/2
        return (x, y)

    def update_navigation_behavior(self, robot_pose, dynamic_obstacles=None):
        """
        Update navigation behavior based on current state
        """
        if not self.path or self.current_waypoint_idx >= len(self.path):
            return None  # No path to follow
        
        # Get current target waypoint
        target_waypoint = self.path[self.current_waypoint_idx]
        
        # Check if we've reached the current waypoint
        distance_to_waypoint = math.sqrt(
            (robot_pose[0] - target_waypoint[0])**2 + 
            (robot_pose[1] - target_waypoint[1])**2
        )
        
        if distance_to_waypoint < target_waypoint.approach_radius:
            # Move to next waypoint
            self.current_waypoint_idx += 1
            
            if self.current_waypoint_idx >= len(self.path):
                carb.log_info("Reached final destination")
                return None  # Path completed
        
        # Calculate navigation command
        target_waypoint = self.path[self.current_waypoint_idx]
        cmd = self._calculate_navigation_command(robot_pose, target_waypoint, dynamic_obstacles)
        
        return cmd

    def _calculate_navigation_command(self, robot_pose, target_waypoint, dynamic_obstacles=None):
        """
        Calculate navigation command for humanoid robot
        """
        # Calculate desired direction to target
        desired_dx = target_waypoint.x - robot_pose[0]
        desired_dy = target_waypoint.y - robot_pose[1]
        
        # Calculate distance and angle
        distance = math.sqrt(desired_dx**2 + desired_dy**2)
        desired_angle = math.atan2(desired_dy, desired_dx)
        
        # Calculate orientation error
        angle_error = desired_angle - robot_pose[2]  # robot_pose[2] is current heading
        
        # Normalize angle error to [-pi, pi]
        while angle_error > math.pi:
            angle_error -= 2 * math.pi
        while angle_error < -math.pi:
            angle_error += 2 * math.pi
        
        # Humanoid-specific navigation commands
        cmd = {
            'linear_velocity': 0.0,
            'angular_velocity': 0.0,
            'step_sequence': [],  # For bipedal locomotion
            'balance_adjustments': {}  # Balance compensation
        }
        
        # If sufficiently close to target, slow down
        if distance < 1.0:
            speed_factor = min(1.0, distance / 0.5)  # Slow down when close
        else:
            speed_factor = 1.0
        
        # Set forward velocity based on distance and angle error
        if abs(angle_error) > 0.2:  # Need to turn significantly
            cmd['angular_velocity'] = max(-self.max_turn_angle, min(self.max_turn_angle, angle_error * 0.5))
            cmd['linear_velocity'] = 0.0  # Stop forward motion while turning
        else:
            cmd['linear_velocity'] = min(0.3, distance * 0.5) * speed_factor  # Max 0.3 m/s
            cmd['angular_velocity'] = max(-self.max_turn_angle, min(self.max_turn_angle, angle_error * 0.8))
        
        # For bipedal locomotion, calculate step sequence
        if cmd['linear_velocity'] > 0.01 or abs(cmd['angular_velocity']) > 0.01:
            cmd['step_sequence'] = self._calculate_step_sequence(
                cmd['linear_velocity'], 
                cmd['angular_velocity']
            )
        
        # Calculate balance adjustments based on terrain slope (from map)
        cmd['balance_adjustments'] = self._calculate_balance_adjustments(robot_pose, target_waypoint)
        
        return cmd

    def _calculate_step_sequence(self, linear_velocity, angular_velocity):
        """
        Calculate step sequence for bipedal locomotion
        """
        # Simplified step sequence calculation
        # In a real implementation, this would interface with the robot's walking controller
        step_sequence = []
        
        # Calculate step parameters based on desired velocities
        step_length = min(self.step_length, linear_velocity * 0.8)  # Base step length on velocity
        
        # For turning, alternate steps to different sides
        if abs(angular_velocity) > 0.05:
            # Turning - adjust step pattern
            step_sequence.append({
                'type': 'turn_step',
                'direction': 'left' if angular_velocity > 0 else 'right',
                'step_length': step_length * 0.5,
                'step_height': self.step_height
            })
        elif linear_velocity > 0.01:
            # Forward walking
            step_sequence.append({
                'type': 'forward_step',
                'length': step_length,
                'height': self.step_height,
                'swing_time': 0.4  # Time for step swing phase
            })
        
        return step_sequence

    def _calculate_balance_adjustments(self, robot_pose, target_waypoint):
        """
        Calculate balance adjustments based on terrain and navigation
        """
        # Get map cell at robot position
        grid_coords = self._world_to_grid_coords(robot_pose[0], robot_pose[1])
        map_data = self.mapping_system.get_current_map()
        
        # Check for elevation changes in the vicinity
        # This is simplified - in reality, would use proper elevation data
        elevation_change = 0.0
        
        # Calculate balance adjustments based on navigation requirements
        adjustments = {
            'com_adjustment': 0.0,  # Adjustment to center of mass position
            'ankle_adjustments': {  # Adjustments to ankle positions for balance
                'left_ankle_roll': 0.0,
                'right_ankle_roll': 0.0,
                'left_ankle_pitch': 0.0,
                'right_ankle_pitch': 0.0
            },
            'arm_compensation': {  # Arm movements for balance
                'left_arm_angle': 0.0,
                'right_arm_angle': 0.0
            }
        }
        
        # Calculate adjustment based on angle error for balance
        desired_dx = target_waypoint.x - robot_pose[0]
        desired_dy = target_waypoint.y - robot_pose[1]
        desired_heading = math.atan2(desired_dy, desired_dx)
        heading_error = desired_heading - robot_pose[2]
        
        # Adjust ankle positions based on heading error for balance during turning
        adjustments['ankle_adjustments']['left_ankle_roll'] = -heading_error * 0.2
        adjustments['ankle_adjustments']['right_ankle_roll'] = heading_error * 0.2
        
        return adjustments

    def handle_dynamic_obstacle_avoidance(self, robot_pose, dynamic_obstacles, local_map):
        """
        Handle avoidance of dynamic obstacles (people, moving objects)
        """
        if not dynamic_obstacles:
            return
        
        # Check for nearby dynamic obstacles
        for obs in dynamic_obstacles:
            obs_pos = obs.get('position', [0, 0])
            obs_vel = obs.get('velocity', [0, 0])
            obs_radius = obs.get('radius', 0.3)
            
            distance_to_obs = math.sqrt(
                (robot_pose[0] - obs_pos[0])**2 + 
                (robot_pose[1] - obs_pos[1])**2
            )
            
            # Check if obstacle is approaching within collision course
            min_approach_distance = obs_radius + self.base_radius + 0.2  # Buffer
            
            if distance_to_obs < 3.0:  # Only check within 3m
                # Predict future position based on velocity
                time_horizon = 2.0  # Plan 2 seconds ahead
                future_obs_pos = [
                    obs_pos[0] + obs_vel[0] * time_horizon,
                    obs_pos[1] + obs_vel[1] * time_horizon
                ]
                
                future_distance = math.sqrt(
                    (robot_pose[0] - future_obs_pos[0])**2 + 
                    (robot_pose[1] - future_obs_pos[1])**2
                )
                
                if future_distance < min_approach_distance:
                    # Need to avoid - implement local path adjustment
                    avoidance_cmd = self._calculate_avoidance_command(
                        robot_pose, obs_pos, obs_vel, obs_radius
                    )
                    
                    return avoidance_cmd
        
        return None  # No obstacles require avoidance

    def _calculate_avoidance_command(self, robot_pose, obs_pos, obs_vel, obs_radius):
        """
        Calculate avoidance command to dodge a moving obstacle
        """
        # Calculate avoidance direction (perpendicular to the obstacle movement)
        # Move to the side that's safest based on predicted obstacle path
        obstacle_to_robot = [
            robot_pose[0] - obs_pos[0],
            robot_pose[1] - obs_pos[1]
        ]
        
        # Calculate perpendicular direction to obstacle velocity
        avoidance_dir = [
            -obs_vel[1],  # Perpendicular to velocity
            obs_vel[0]
        ]
        
        # Normalize and calculate avoidance strength based on proximity
        length = math.sqrt(avoidance_dir[0]**2 + avoidance_dir[1]**2)
        if length > 0:
            avoidance_dir[0] /= length
            avoidance_dir[1] /= length
        else:
            # Obstacle not moving - move away from it
            dist = math.sqrt(obstacle_to_robot[0]**2 + obstacle_to_robot[1]**2)
            if dist > 0:
                avoidance_dir[0] = obstacle_to_robot[0] / dist
                avoidance_dir[1] = obstacle_to_robot[1] / dist
            else:
                avoidance_dir[0] = 1.0
                avoidance_dir[1] = 0.0
        
        # Calculate avoidance strength based on proximity
        distance = math.sqrt(obstacle_to_robot[0]**2 + obstacle_to_robot[1]**2)
        avoidance_strength = max(0.0, min(1.0, (2.0 - distance) / 2.0))
        
        avoidance_cmd = {
            'linear_velocity': 0.0,
            'angular_velocity': 0.0,
            'avoidance_vector': [
                avoidance_dir[0] * avoidance_strength * 0.5,  # Sideways movement
                avoidance_dir[1] * avoidance_strength * 0.5
            ]
        }
        
        return avoidance_cmd

    def reset_navigation(self):
        """
        Reset navigation state
        """
        self.path = []
        self.current_waypoint_idx = 0
        carb.log_info("Navigation reset")


# Example usage:
# mapper = HumanoidMappingLocalization(stage)
# navigator = HumanoidNavigationPlanner(mapper)
# 
# # Plan path
# path = navigator.plan_path((0, 0), (5, 5))
# navigator.path = path  # Set the planned path
# 
# # In navigation loop:
# robot_pose = mapper.get_robot_pose()  # Get from localization system
# nav_cmd = navigator.update_navigation_behavior(robot_pose)
# if nav_cmd:
#     # Send navigation commands to robot controller
#     pass
```

## Social Navigation for Humanoid Robots

Humanoid robots need to navigate with awareness of humans and social conventions:

```python
# social_navigation.py
import numpy as np
import math
from typing import List, Tuple
import carb

class SocialNavigation:
    """
    Implements social navigation for humanoid robots interacting with humans
    """
    def __init__(self, navigation_planner, mapping_system):
        self.nav_planner = navigation_planner
        self.mapping_system = mapping_system
        
        # Social navigation parameters
        self.personal_space_radius = 1.0  # Distance to maintain from people
        self.safety_buffer = 0.5         # Extra buffer beyond personal space
        self.max_avoidance_force = 0.8   # Maximum velocity adjustment for avoidance
        self.human_attraction_coeff = 0.3  # Tendency to maintain distance from humans
        self.group_awareness = True       # Consider group formations
        self.flow_direction_priority = 0.7  # Priority of moving in flow direction
        
        # Human tracking
        self.tracked_humans = {}  # Dictionary of tracked humans
        self.human_history_buffer_size = 10  # Number of past positions to track

    def update_human_tracking(self, detected_humans: List[dict]):
        """
        Update tracked humans with new detections
        
        Args:
            detected_humans: List of dictionaries containing human information
                           Each dict should have: 'id', 'position', 'velocity', 'timestamp'
        """
        current_time = carb.tools.get_time()
        
        for human in detected_humans:
            human_id = human.get('id')
            position = human.get('position', [0, 0])
            velocity = human.get('velocity', [0, 0])
            timestamp = human.get('timestamp', current_time)
            
            if human_id not in self.tracked_humans:
                # New human detected
                self.tracked_humans[human_id] = {
                    'positions': [{'pos': position, 'time': timestamp}],
                    'velocities': [{'vel': velocity, 'time': timestamp}],
                    'last_seen': timestamp
                }
            else:
                # Update existing human
                human_data = self.tracked_humans[human_id]
                human_data['positions'].append({'pos': position, 'time': timestamp})
                human_data['velocities'].append({'vel': velocity, 'time': timestamp})
                human_data['last_seen'] = timestamp
                
                # Maintain buffer size
                if len(human_data['positions']) > self.human_history_buffer_size:
                    human_data['positions'] = human_data['positions'][-self.human_history_buffer_size:]
                if len(human_data['velocities']) > self.human_history_buffer_size:
                    human_data['velocities'] = human_data['velocities'][-self.human_history_buffer_size:]

    def get_social_force_modifications(self, robot_pose, target_waypoint):
        """
        Calculate social force modifications to navigation based on humans in environment
        
        Args:
            robot_pose: Current robot pose (x, y, theta)
            target_waypoint: Current navigation target
            
        Returns:
            Tuple of (linear_mod, angular_mod) representing modifications to navigation commands
        """
        # Initialize social forces
        repulsive_forces = []
        attractive_forces = []  # Forces toward socially appropriate positions
        
        for human_id, human_data in self.tracked_humans.items():
            # Only consider recently seen humans (within 2 seconds)
            if carb.tools.get_time() - human_data['last_seen'] > 2.0:
                continue
            
            # Get most recent human position
            human_pos = human_data['positions'][-1]['pos']
            human_vel = human_data['velocities'][-1]['vel']
            
            # Calculate distance from robot to human
            distance = math.sqrt(
                (robot_pose[0] - human_pos[0])**2 + 
                (robot_pose[1] - human_pos[1])**2
            )
            
            # Calculate direction from robot to human
            if distance > 0.01:  # Avoid division by zero
                direction = [
                    (human_pos[0] - robot_pose[0]) / distance,
                    (human_pos[1] - robot_pose[1]) / distance
                ]
            else:
                direction = [0, 0]  # Robot and human are at same position (should not happen)
            
            # Repulsive force: Humans repel the robot
            if distance < self.personal_space_radius + self.safety_buffer:
                # Stronger force when closer
                force_strength = max(0, (self.personal_space_radius + self.safety_buffer - distance) / 
                                   self.safety_buffer)
                repulsive_force = [
                    -direction[0] * force_strength * self.max_avoidance_force,
                    -direction[1] * force_strength * self.max_avoidance_force
                ]
                repulsive_forces.append(repulsive_force)
            
            # Attractive force: Move around humans in socially appropriate ways
            # (e.g., pass behind rather than in front when possible)
            if distance < 3.0 and distance > self.personal_space_radius:
                # Calculate desired passing direction (try to pass behind or to the side)
                human_direction = self._get_human_direction(human_data)
                if human_direction is not None:
                    # Prefer to pass behind or to the side
                    perpendicular_dir = [-human_direction[1], human_direction[0]]  # Perpendicular to human direction
                    desired_pass_position = [
                        human_pos[0] + perpendicular_dir[0] * 1.5,
                        human_pos[1] + perpendicular_dir[1] * 1.5
                    ]
                    
                    # Calculate attractive force toward appropriate passing position
                    attract_distance = math.sqrt(
                        (robot_pose[0] - desired_pass_position[0])**2 + 
                        (robot_pose[1] - desired_pass_position[1])**2
                    )
                    
                    if attract_distance > 0.1:
                        attract_direction = [
                            (desired_pass_position[0] - robot_pose[0]) / attract_distance,
                            (desired_pass_position[1] - robot_pose[1]) / attract_distance
                        ]
                        attract_force = [
                            attract_direction[0] * 0.5,  # Attraction coefficient
                            attract_direction[1] * 0.5
                        ]
                        attractive_forces.append(attract_force)

        # Combine forces
        total_repulsive = [0, 0]
        for force in repulsive_forces:
            total_repulsive[0] += force[0]
            total_repulsive[1] += force[1]
        
        total_attractive = [0, 0]
        for force in attractive_forces:
            total_attractive[0] += force[0]
            total_attractive[1] += force[1]
        
        # Combine repulsive and attractive forces
        social_force = [
            total_repulsive[0] + total_attractive[0],
            total_repulsive[1] + total_attractive[1]
        ]
        
        # Convert to navigation modifications
        linear_mod = math.sqrt(social_force[0]**2 + social_force[1]**2) * 0.5
        angular_mod = math.atan2(social_force[1], social_force[0] + 0.001)  # +0.001 to avoid zero division
        
        # Adjust based on current navigation heading
        current_heading = robot_pose[2]
        angle_diff = angular_mod - current_heading
        # Normalize angle to [-π, π]
        while angle_diff > math.pi:
            angle_diff -= 2 * math.pi
        while angle_diff < -math.pi:
            angle_diff += 2 * math.pi
        
        return linear_mod, angle_diff

    def _get_human_direction(self, human_data):
        """
        Estimate human movement direction from history
        """
        if len(human_data['positions']) < 2:
            return None
            
        # Calculate average velocity direction from recent positions
        recent_positions = human_data['positions'][-3:]  # Use last 3 positions
        
        if len(recent_positions) < 2:
            return None
            
        # Calculate displacement
        start_pos = recent_positions[0]['pos']
        end_pos = recent_positions[-1]['pos']
        time_delta = recent_positions[-1]['time'] - recent_positions[0]['time']
        
        if time_delta <= 0:
            return None
            
        displacement = [end_pos[0] - start_pos[0], end_pos[1] - start_pos[1]]
        distance = math.sqrt(displacement[0]**2 + displacement[1]**2)
        
        if distance > 0.01:  # Only return direction if human is moving
            direction = [displacement[0] / distance, displacement[1] / distance]
            return direction
        
        return None

    def calculate_social_navigation_command(self, robot_pose, target_waypoint, 
                                          base_command):
        """
        Calculate final navigation command incorporating social factors
        
        Args:
            robot_pose: Current robot pose (x, y, theta)
            target_waypoint: Current navigation target
            base_command: Base navigation command from path planning
            
        Returns:
            Modified navigation command considering social factors
        """
        # Get social force modifications
        linear_mod, angular_mod = self.get_social_force_modifications(
            robot_pose, target_waypoint
        )
        
        # Modify the base command
        modified_cmd = base_command.copy()
        
        # Adjust linear velocity based on social pressure
        # Reduce speed when near humans
        if linear_mod > 0.2:
            speed_reduction = min(0.5, linear_mod)  # Reduce speed by up to 50%
            modified_cmd['linear_velocity'] *= (1 - speed_reduction)
        
        # Adjust angular velocity to avoid humans while maintaining goal progress
        modified_cmd['angular_velocity'] += angular_mod * 0.3  # Weight for social adjustment
        
        # Ensure constraints are maintained
        modified_cmd['linear_velocity'] = max(-0.5, min(0.5, modified_cmd['linear_velocity']))
        modified_cmd['angular_velocity'] = max(-0.8, min(0.8, modified_cmd['angular_velocity']))
        
        # Add step sequence adjustments for social navigation
        if abs(angular_mod) > 0.2:
            # When making significant angle adjustments, modify gait for smoother turns
            modified_cmd['step_sequence'] = self._modify_step_sequence_for_turns(
                modified_cmd['step_sequence'], 
                angular_mod
            )
        
        return modified_cmd

    def _modify_step_sequence_for_turns(self, original_steps, turn_direction):
        """
        Modify step sequence to handle turns more gracefully in social contexts
        """
        if not original_steps:
            return original_steps
            
        modified_steps = original_steps[:]
        
        # Enhance balance during turning
        for step in modified_steps:
            if step['type'] == 'forward_step':
                step['swing_time'] = 0.6  # Slightly longer for stability during turns
            elif step['type'] == 'turn_step':
                step['step_length'] *= 0.7  # Shorter steps for more precise turning
                step['swing_time'] = 0.5
        
        return modified_steps

    def detect_social_groups(self):
        """
        Detect groups of humans that should be treated as single social units
        """
        groups = []
        
        # Simple grouping: humans within social distance of each other
        positions = [(hid, data['positions'][-1]['pos']) for hid, data in self.tracked_humans.items() 
                    if carb.tools.get_time() - data['last_seen'] <= 2.0 and len(data['positions']) > 0]
        
        # Cluster humans based on proximity
        processed = set()
        
        for i, (human_id1, pos1) in enumerate(positions):
            if human_id1 in processed:
                continue
                
            # Find humans within social distance
            group = [human_id1]
            
            for j, (human_id2, pos2) in enumerate(positions[i+1:], i+1):
                if human_id2 in processed:
                    continue
                    
                distance = math.sqrt((pos1[0]-pos2[0])**2 + (pos1[1]-pos2[1])**2)
                if distance < 2.0:  # Within 2 meters suggests group
                    group.append(human_id2)
            
            if len(group) > 1:
                groups.append(group)
                processed.update(group)
            else:
                processed.add(human_id1)
        
        return groups

    def calculate_group_navigation_adjustments(self):
        """
        Calculate navigation adjustments when moving around social groups
        """
        groups = self.detect_social_groups()
        group_adjustments = []
        
        for group in groups:
            # Calculate group center position
            total_pos = [0.0, 0.0]
            count = 0
            
            for human_id in group:
                if human_id in self.tracked_humans:
                    pos = self.tracked_humans[human_id]['positions'][-1]['pos']
                    total_pos[0] += pos[0]
                    total_pos[1] += pos[1]
                    count += 1
            
            if count > 0:
                group_center = [total_pos[0]/count, total_pos[1]/count]
                
                # Calculate group size (max distance between members)
                max_distance = 0
                group_members = [self.tracked_humans[hid]['positions'][-1]['pos'] for hid in group 
                               if hid in self.tracked_humans]
                
                for i, pos1 in enumerate(group_members):
                    for j, pos2 in enumerate(group_members[i+1:], i+1):
                        dist = math.sqrt((pos1[0]-pos2[0])**2 + (pos1[1]-pos2[1])**2)
                        max_distance = max(max_distance, dist)
                
                group_adjustments.append({
                    'center': group_center,
                    'size': max_distance,
                    'members': group
                })
        
        return group_adjustments


# Example usage in navigation loop:
# social_nav = SocialNavigation(navigator, mapper)
# 
# # Update with human detections
# human_detections = get_human_detections()  # From perception system
# social_nav.update_human_tracking(human_detections)
# 
# # Calculate social navigation command
# robot_pose = mapper.get_robot_pose()
# base_cmd = navigator.update_navigation_behavior(robot_pose)
# if base_cmd:
#     social_cmd = social_nav.calculate_social_navigation_command(
#         robot_pose, 
#         navigator.path[navigator.current_waypoint_idx] if navigator.path else None,
#         base_cmd
#     )
#     # Send social_cmd to robot controller
```

## Summary

This section covered essential perception and navigation systems for humanoid robots in Isaac Sim:

1. **Sensor Configuration**: Setting up cameras, LiDAR, IMU, and contact sensors optimally positioned for humanoid perception

2. **Mapping and Localization**: Implementing SLAM-like capabilities for humanoid robots with focus on balance-aware mapping

3. **Navigation Planning**: Developing path planning algorithms that consider humanoid-specific constraints like step length and balance

4. **Social Navigation**: Adding awareness of humans and social conventions for robots operating in populated environments

5. **Safety Integration**: Incorporating safety checks to maintain robot stability while navigating

The perception and navigation systems developed here form the foundation for autonomous humanoid robot operation in Isaac Sim. These systems work together to provide the robot with awareness of its environment, the ability to plan safe paths, and the intelligence to navigate socially appropriately around humans.

In the next section, we'll explore how to integrate these perception and navigation systems with Isaac Sim's AI capabilities to create intelligent humanoid behaviors.