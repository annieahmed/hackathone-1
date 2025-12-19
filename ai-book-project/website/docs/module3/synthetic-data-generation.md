---
title: Synthetic Data Generation for Humanoid Perception
sidebar_position: 3
---

# Synthetic Data Generation for Humanoid Perception

## Learning Objectives

By the end of this section, you will be able to:

- Set up synthetic data generation pipelines in Isaac Sim
- Generate diverse sensor data including RGB, depth, segmentation, and point clouds
- Implement domain randomization techniques for robust perception models
- Create labeled training datasets from synthetic environments
- Configure lighting and environment variations for improved model generalization
- Optimize synthetic data generation for performance and quality

## Introduction to Synthetic Data in Isaac Sim

Synthetic data generation is one of Isaac Sim's key strengths, especially valuable for humanoid robot perception tasks. The platform provides:

- **High-Fidelity Rendering**: Photo-realistic output using NVIDIA RTX technology
- **Perfect Annotations**: Automatic generation of semantic segmentation, depth, and bounding boxes
- **Variety and Volume**: Ability to generate unlimited diverse data
- **Control**: Exact control over scene parameters for consistent data
- **Safety**: Train without requiring physical robots in hazardous environments

For humanoid robots, synthetic data is particularly valuable because:
- Complex social environments can be simulated with diverse agents
- Dangerous scenarios can be safely practiced
- Rare events can be artificially created for training
- Multiple sensor modalities can be simulated simultaneously

## Synthetic Data Pipeline Setup

### Camera Configuration for Data Generation

```python
# synthetic_cameras.py
import omni
import omni.replicator.core as rep
from pxr import Gf, Sdf, UsdGeom
from omni.isaac.synthetic_utils import synthetic_data as sd
import carb
import os

class SyntheticCameraSetup:
    """
    Configures cameras for synthetic data generation in Isaac Sim
    """
    def __init__(self, stage):
        self.stage = stage
        self.replicator_stream = None
        self.cameras = []
        self.annotators = []

    def add_rgb_camera(self, 
                      prim_path="/World/Cameras/RGB_Camera_1",
                      position=(0, 0, 1.5), 
                      rotation=(0, 0, 0),
                      focal_length=24.0,
                      horizontal_aperture=36.0,
                      vertical_aperture=24.0):
        """
        Add an RGB camera for synthetic data capture
        
        Args:
            prim_path: Path to create the camera prim
            position: Camera position as (x, y, z)
            rotation: Camera rotation as (rx, ry, rz) in radians
            focal_length: Focal length in mm
            horizontal_aperture: Horizontal aperture in mm
            vertical_aperture: Vertical aperture in mm
        """
        # Create camera prim
        xform = UsdGeom.Xform.Define(self.stage, prim_path.lstrip('/'))
        camera = UsdGeom.Camera(xform)
        
        # Set transform
        xform.AddTranslateOp().Set(Gf.Vec3f(*position))
        # Setting rotation properly requires quaternion or rotation matrix
        # For simplicity, we'll set it to identity and note in rotation parameter
        
        # Set camera properties
        camera.CreateFocalLengthAttr(focal_length)
        camera.CreateHorizontalApertureAttr(horizontal_aperture)
        camera.CreateVerticalApertureAttr(vertical_aperture)
        camera.GetHorizontalApertureAttr().Set(horizontal_aperture / 1000.0)  # Convert to meters
        camera.GetVerticalApertureAttr().Set(vertical_aperture / 1000.0)
        
        # Create camera API
        camera_api = UsdGeom.CameraAPI(xform)
        
        self.cameras.append(prim_path)
        carb.log_info(f"RGB camera added at {prim_path}")
        return prim_path

    def setup_replicator_capture(self, output_directory="./synthetic_data"):
        """
        Set up Isaac Replicator for synthetic data capture
        """
        # Initialize replicator
        self.replicator_stream = rep.create.render_product_stream(
            camera_paths=self.cameras,
            resolution=(640, 480),
            device_type="cpu"
        )
        
        # Create annotators for different data types
        with self.replicator_stream:
            # RGB data
            rgb_annotator = rep.AnnotatorRegistry.get_annotator("rgb")
            rgb_annotator.attach(self.replicator_stream)
            
            # Depth data
            depth_annotator = rep.AnnotatorRegistry.get_annotator("distance_to_camera")
            depth_annotator.attach(self.replicator_stream)
            
            # Semantic segmentation
            seg_annotator = rep.AnnotatorRegistry.get_annotator("semantic_segmentation")
            seg_annotator.attach(self.replicator_stream)
            
            # Instance segmentation
            instance_seg_annotator = rep.AnnotatorRegistry.get_annotator("instance_segmentation")
            instance_seg_annotator.attach(self.replicator_stream)
            
            # Bounding boxes
            bb_annotator = rep.AnnotatorRegistry.get_annotator("bbox")
            bb_annotator.attach(self.replicator_stream)
            
            # Normal vectors
            normal_annotator = rep.AnnotatorRegistry.get_annotator("normals")
            normal_annotator.attach(self.replicator_stream)
        
        # Set up writer to save data
        writer = rep.WriterRegistry.get("BasicWriter")
        writer.initialize(
            output_dir=output_directory,
            rgb=True,
            distance_to_camera=True,
            semantic_segmentation=True,
            instance_segmentation=True,
            bbox=true,
            normals=True
        )
        writer.attach(self.replicator_stream)
        
        carb.log_info(f"Replicator configured with output directory: {output_directory}")
        return writer

    def add_multiple_camera_rig(self, 
                               base_path="/World/Cameras/HumanoidCameraRig",
                               num_cameras=3,
                               rig_radius=2.0):
        """
        Add multiple cameras in a circular arrangement for 360-degree coverage
        """
        for i in range(num_cameras):
            angle = (2 * 3.14159 * i) / num_cameras
            x = rig_radius * np.cos(angle)
            z = rig_radius * np.sin(angle)
            
            cam_path = f"{base_path}/Camera_{i+1:02d}"
            self.add_rgb_camera(
                prim_path=cam_path,
                position=(x, 0, z + 1.5),  # 1.5m height
                rotation=(0, -angle, 0)   # Look at center
            )
        
        carb.log_info(f"Added {num_cameras}-camera rig at {base_path}")
        return [f"{base_path}/Camera_{i+1:02d}" for i in range(num_cameras)]

    def setup_head_mounted_camera(self, 
                                 robot_path,
                                 camera_offset=(0.2, 0, 0.1),
                                 camera_rotation=(0, 0, 0)):
        """
        Add a camera mounted on the humanoid robot's head
        
        Args:
            robot_path: Path to the humanoid robot
            camera_offset: Offset from robot's head position
            camera_rotation: Camera rotation relative to head
        """
        head_path = f"{robot_path}/head"
        camera_path = f"{robot_path}/cameras/head_camera"
        
        # Add camera relative to the head
        self.add_rgb_camera(
            prim_path=camera_path,
            position=(
                float(camera_offset[0]),
                float(camera_offset[1]), 
                float(camera_offset[2])
            ),
            rotation=camera_rotation
        )
        
        carb.log_info(f"Head-mounted camera added to {robot_path}")
        return camera_path


# Example usage:
# stage = omni.usd.get_context().get_stage()
# camera_setup = SyntheticCameraSetup(stage)
# 
# # Add a basic RGB camera
# camera_setup.add_rgb_camera(
#     prim_path="/World/Cameras/Main_Camera",
#     position=(2, -2, 1.5),
#     rotation=(0, 0.785, 0.785)  # 45-degree angle
# )
# 
# # Set up replicator capture
# writer = camera_setup.setup_replicator_capture("./humanoid_synthetic_data")
```

### Domain Randomization Implementation

```python
# domain_randomization.py
import omni.replicator.core as rep
import random
import numpy as np
import carb

class DomainRandomization:
    """
    Implements domain randomization for synthetic data generation
    """
    def __init__(self, stage):
        self.stage = stage
        self.rep = rep

    def apply_lighting_randomization(self, light_types=["DomeLight", "DistantLight"]):
        """
        Randomize lighting conditions to improve model robustness
        """
        with self.rep.new_layer():
            # Get all lights in the scene
            lights = self.rep.get.prims(prim_types=light_types)
            
            # Randomize dome light properties
            with self.rep.trigger.on_frame(num_frames=100):  # Change every 100 frames
                # Randomize dome light color
                dome_lights = self.rep.get.prims(prim_types=["DomeLight"])
                with dome_lights:
                    rep.randomizer.light_color(
                        color=rep.distribution.uniform((0.1, 0.1, 0.1), (1.0, 1.0, 1.0)),
                        temperature=rep.distribution.normal(6500, 1000)  # Color temperature in Kelvin
                    )
                
                # Randomize distant light direction and intensity
                distant_lights = self.rep.get.prims(prim_types=["DistantLight"])
                with distant_lights:
                    # Randomize direction
                    rep.modify.attribute("xformOp:translate", 
                                       position=rep.distribution.uniform((-10, -10, 10), (10, 10, 20)))
                    
                    # Randomize intensity
                    rep.modify.attribute("inputs:intensity", 
                                       intensity=rep.distribution.normal(500, 200))
        
        carb.log_info("Lighting domain randomization configured")

    def apply_material_randomization(self, material_prims=None, 
                                   randomize_colors=True,
                                   randomize_textures=True,
                                   randomize_surface_properties=True):
        """
        Randomize material properties to make models more robust to appearance variations
        
        Args:
            material_prims: List of material prim paths to randomize
            randomize_colors: Whether to randomize colors
            randomize_textures: Whether to randomize textures
            randomize_surface_properties: Whether to randomize surface properties
        """
        with self.rep.new_layer():
            # If no specific materials provided, get all materials from the humanoid robot
            if material_prims is None:
                material_prims = self.rep.get.material_prims()
            
            # Randomize materials
            with material_prims:
                if randomize_colors:
                    # Randomize diffuse color
                    rep.randomizer.color(
                        color=rep.distribution.uniform((0.1, 0.1, 0.1), (1.0, 1.0, 1.0))
                    )
                
                if randomize_surface_properties:
                    # Randomize roughness and metallic properties
                    rep.modify.attribute("inputs:roughness", 
                                       roughness=rep.distribution.uniform(0.1, 1.0))
                    rep.modify.attribute("inputs:metallic", 
                                       metallic=rep.distribution.uniform(0.0, 1.0))
            
            # For environment materials, apply additional variations
            with self.rep.get.prims(path_pattern="/World/Environment/*"):
                # Randomize floor and environment materials
                rep.modify.attribute("inputs:diffuse_tint", 
                                   diffuse_tint=rep.distribution.uniform((0.3, 0.3, 0.3), (0.9, 0.9, 0.9)))
        
        carb.log_info("Material domain randomization configured")

    def apply_background_randomization(self, background_assets_dir=None):
        """
        Randomize background environment to improve segmentation and detection models
        
        Args:
            background_assets_dir: Directory containing background assets
        """
        # List of common background asset paths
        if background_assets_dir:
            import os
            background_assets = [os.path.join(background_assets_dir, f) 
                               for f in os.listdir(background_assets_dir) 
                               if f.endswith(('.usd', '.usda', '.usdc'))]
        else:
            # Use Isaac's built-in assets
            from omni.isaac.core.utils.nucleus import get_assets_root_path
            assets_root = get_assets_root_path()
            if assets_root:
                background_assets = [
                    f"{assets_root}/Isaac/Environments/Simple_Room/simple_room.usd",
                    f"{assets_root}/Isaac/Environments/Gridenv/gridenv.usd",
                    f"{assets_root}/Isaac/Environments/Industrial/Shelf/shelf.usd"
                ]
            else:
                # Fallback to common paths
                background_assets = []
        
        with self.rep.new_layer():
            if background_assets:
                # Randomly place background objects
                with self.rep.instances(model=background_assets):
                    rep.modify.visibility(rep.distribution.choice([True, False], probabilities=[0.8, 0.2]))
                    rep.modify.position(
                        position=rep.distribution.uniform((-8, -8, 0), (8, 8, 2)),
                        count=rep.distribution.uniform(1, 5)
                    )
                    rep.modify.rotation(
                        rotation=rep.distribution.uniform((0, 0, 0), (0, 0, 3.14)),
                        count=rep.distribution.uniform(0, 3)
                    )
        
        carb.log_info("Background domain randomization configured")

    def apply_weather_randomization(self):
        """
        Randomize weather conditions like fog, rain, etc.
        """
        # Fog effect randomization
        with self.rep.new_layer():
            with self.rep.get.prim_at_path("/Render/VXGI"):
                # In Isaac Sim, atmospheric effects would be configured differently
                # This is conceptual for weather randomization
                pass
        
        # In actual implementation, you'd use Omni's atmospheric rendering capabilities
        carb.log_info("Weather domain randomization configured (conceptual)")

    def apply_camera_randomization(self, cameras=None):
        """
        Randomize camera properties to simulate different sensor characteristics
        
        Args:
            cameras: List of camera paths to randomize
        """
        with self.rep.new_layer():
            # Randomize camera intrinsic properties
            if cameras is None:
                cameras = self.rep.get.prim_paths(pattern="/World/Cameras/*")
            
            with self.rep.get.prim_at_path(cameras):
                # Randomize focal length (simulating different lenses)
                rep.modify.attribute("inputs:projection:fovX",
                                   fovX=rep.distribution.uniform(40, 100))  # Field of view in degrees
                
                # Randomize sensor noise
                rep.randomizer.noise(
                    noise_intensity=rep.distribution.uniform(0.005, 0.05)
                )
        
        carb.log_info("Camera domain randomization configured")

    def setup_comprehensive_domain_randomization(self):
        """
        Apply all domain randomization techniques together
        """
        self.apply_lighting_randomization()
        self.apply_material_randomization()
        self.apply_background_randomization()
        self.apply_weather_randomization()
        self.apply_camera_randomization()
        
        carb.log_info("Comprehensive domain randomization configured")


# Example usage:
# stage = omni.usd.get_context().get_stage()
# domain_rand = DomainRandomization(stage)
# domain_rand.setup_comprehensive_domain_randomization()
```

### Synthesis of Complex Scenes

```python
# complex_scene_synthesis.py
import omni.replicator.core as rep
import numpy as np
import carb
import random

class ComplexSceneSynthesizer:
    """
    Synthesizes complex scenes with humanoid robots for diverse training data
    """
    def __init__(self, stage):
        self.stage = stage
        self.rep = rep
        self.scene_elements = {
            'robots': [],
            'humans': [],
            'objects': [],
            'environments': []
        }

    def setup_humanoid_scenarios(self, 
                                num_scenarios=100,
                                scenario_types=['standing', 'walking', 'manipulation'],
                                robot_config=None):
        """
        Set up diverse humanoid robot scenarios
        
        Args:
            num_scenarios: Number of scenarios to generate
            scenario_types: Types of scenarios to include
            robot_config: Configuration for the robot
        """
        with self.rep.new_layer():
            for scenario_type in scenario_types:
                with self.rep.trigger.on_frame(num_frames=num_scenarios // len(scenario_types)):
                    # Get humanoid robot
                    robot_prims = self.rep.get.prim_paths(pattern="/World/Humanoid*")
                    
                    if scenario_type == 'standing':
                        # Set robot in standing pose
                        with robot_prims:
                            # Randomize standing pose
                            rep.randomizer.pose(
                                position=rep.distribution.uniform((-2, -2, 0), (2, 2, 0)),
                                rotation=rep.distribution.uniform((0, 0, -0.5), (0, 0, 0.5))
                            )
                    
                    elif scenario_type == 'walking':
                        # Set robot in basic walking pose
                        with robot_prims:
                            rep.randomizer.pose(
                                position=rep.distribution.uniform((-5, -5, 0), (5, 5, 0)),
                                rotation=rep.distribution.uniform((0, 0, -1.0), (0, 0, 1.0))
                            )
                        
                        # Add trajectory for walking motion
                        with self.rep.get.prim_paths(pattern="/World/Humanoid*/pelvis"):
                            rep.randomizer.trajectory(
                                trajectory=rep.distribution.uniform((-1, -1), (1, 1)),
                                speed=rep.distribution.uniform(0.5, 2.0)
                            )
                    
                    elif scenario_type == 'manipulation':
                        # Set robot in manipulation pose with objects
                        with robot_prims:
                            rep.randomizer.pose(
                                position=rep.distribution.uniform((-1, -3, 0), (1, 0, 0)),
                                rotation=rep.distribution.uniform((0, 0, -1.57), (0, 0, -1.57))
                            )
                        
                        # Add manipulable objects in front of robot
                        self._add_manipulation_objects()

    def _add_manipulation_objects(self):
        """
        Add objects for manipulation scenarios
        """
        # Example objects that a humanoid might manipulate
        object_paths = [
            "/World/Objects/Cube_1",
            "/World/Objects/Sphere_1", 
            "/World/Objects/Cylinder_1"
        ]
        
        with self.rep.instances(model=rep.distribution.choice([
            f"{self._get_isaac_asset_path()}/Props/Blocks/block_s.usd",
            f"{self._get_isaac_asset_path()}/Props/RubiksCube/rubiks_cube.usd",
            f"{self._get_isaac_asset_path()}/Props/Prisms/prism.usd"
        ])):
            rep.modify.position(
                position=rep.distribution.uniform((-0.5, -0.5, 0.8), (0.5, 0.5, 1.2))
            )
            rep.modify.rotation(
                rotation=rep.distribution.uniform((0, 0, 0), (0, 0, 3.14))
            )

    def _get_isaac_asset_path(self):
        """
        Get path to Isaac assets
        """
        from omni.isaac.core.utils.nucleus import get_assets_root_path
        assets_root = get_assets_root_path()
        if assets_root:
            return assets_root
        else:
            # Fallback
            return "/Isaac"

    def setup_social_interaction_scenarios(self, 
                                         num_interactions=50,
                                         num_humans_range=(0, 3)):
        """
        Create scenarios with human-robot interaction
        
        Args:
            num_interactions: Number of interaction scenarios to create
            num_humans_range: Range of humans to include (min, max)
        """
        with self.rep.new_layer():
            for frame_idx in range(num_interactions):
                with self.rep.trigger.on_frame(num_frames=1):
                    # Add random number of humans
                    num_humans = random.randint(num_humans_range[0], num_humans_range[1])
                    
                    with self.rep.instances(model=rep.distribution.choice([
                        f"{self._get_isaac_asset_path()}/Characters/Man/man.usd",
                        f"{self._get_isaac_asset_path()}/Characters/Woman/woman.usd"
                    ], weight=[0.5, 0.5])):
                        rep.modify.position(
                            position=rep.distribution.uniform((-3, -3, 0), (3, 3, 0)),
                            count=num_humans
                        )
                        
                        # Randomize human poses
                        rep.randomizer.pose(
                            rotation=rep.distribution.uniform((0, 0, -3.14), (0, 0, 3.14))
                        )

    def setup_environmental_challenges(self, 
                                     challenge_types=['indoor', 'outdoor', 'crowded', 'obstacles']):
        """
        Set up various environmental challenges
        
        Args:
            challenge_types: Types of environmental challenges
        """
        with self.rep.new_layer():
            for challenge_type in challenge_types:
                with self.rep.trigger.on_frame(num_frames=20):  # 20 frames per challenge
                    if challenge_type == 'indoor':
                        # Indoor scene with furniture
                        self._setup_indoor_environment()
                    elif challenge_type == 'outdoor':
                        # Outdoor scene with terrain variations
                        self._setup_outdoor_environment()
                    elif challenge_type == 'crowded':
                        # Scene with many agents
                        self._setup_crowded_environment()
                    elif challenge_type == 'obstacles':
                        # Scene with navigation obstacles
                        self._setup_obstacle_environment()

    def _setup_indoor_environment(self):
        """
        Set up indoor environment scenarios
        """
        with self.rep.instances(model=rep.distribution.choice([
            f"{self._get_isaac_asset_path()}/Environments/Simple_Room/simple_room.usd",
            f"{self._get_isaac_asset_path()}/Environments/Office/office.usd"
        ])):
            rep.modify.position(position=rep.distribution.uniform((-10, -10, 0), (10, 10, 0)))

    def _setup_outdoor_environment(self):
        """
        Set up outdoor environment with terrain
        """
        # For outdoor, we might create terrain or use landscape assets
        with self.rep.instances(model=rep.distribution.choice([
            f"{self._get_isaac_asset_path()}/Environments/Gridenv/gridenv.usd",
            f"{self._get_isaac_asset_path()}/Environments/Terrain/rough_terrain.usd"
        ])):
            rep.modify.position(position=(0, 0, 0))

    def _setup_crowded_environment(self):
        """
        Set up environment with multiple agents
        """
        # Add many human characters
        with self.rep.instances(model=rep.distribution.choice([
            f"{self._get_isaac_asset_path()}/Characters/Man/man.usd",
            f"{self._get_isaac_asset_path()}/Characters/Woman/woman.usd"
        ])):
            rep.modify.position(
                position=rep.distribution.uniform((-5, -5, 0), (5, 5, 0)),
                count=rep.distribution.uniform(5, 15)  # 5-15 humans
            )

    def _setup_obstacle_environment(self):
        """
        Set up environment with obstacles
        """
        with self.rep.instances(model=rep.distribution.choice([
            f"{self._get_isaac_asset_path()}/Props/Kinematic/Cube/cube_usd.usd",
            f"{self._get_isaac_asset_path()}/Props/Blocks/block_s.usd",
            f"{self._get_isaac_asset_path()}/Props/Prisms/prism.usd"
        ])):
            rep.modify.position(
                position=rep.distribution.uniform((-4, -4, 0.5), (4, 4, 0.5)),
                count=rep.distribution.uniform(3, 10)
            )

    def apply_occlusion_randomization(self):
        """
        Randomly place objects to create partial occlusions of the humanoid
        """
        with self.rep.new_layer():
            with self.rep.trigger.on_frame(num_frames=50):
                # Place random objects in front of humanoid to create occlusions
                with self.rep.instances(model=rep.distribution.choice([
                    f"{self._get_isaac_asset_path()}/Props/Blocks/block_s.usd",
                    f"{self._get_isaac_asset_path()}/Props/Cone_side_box/one_side_box.usd",
                    f"{self._get_isaac_asset_path()}/Props/Construction_Barrier/construction_barrier.usd"
                ])):
                    # Place in front of humanoid
                    rep.modify.position(
                        position=rep.distribution.uniform((-0.5, -0.5, 0), (0.5, 0.5, 2.0))
                    )
        
        carb.log_info("Occlusion randomization configured")

    def generate_diverse_scenarios(self):
        """
        Generate all configured scenario types with randomization
        """
        self.setup_humanoid_scenarios()
        self.setup_social_interaction_scenarios()
        self.setup_environmental_challenges()
        self.apply_occlusion_randomization()
        
        carb.log_info("Diverse scenario generation configured")


# Example usage:
# stage = omni.usd.get_context().get_stage()
# scene_synthesizer = ComplexSceneSynthesizer(stage)
# scene_synthesizer.generate_diverse_scenarios()
```

### Synthetic Data Annotation and Labeling

```python
# annotation_pipeline.py
import omni
from pxr import Gf, Sdf
import carb
import numpy as np
import json
import os
from PIL import Image

class SyntheticAnnotationPipeline:
    """
    Handles automatic annotation and labeling of synthetic data
    """
    def __init__(self, output_dir="./synthetic_annotations"):
        self.output_dir = output_dir
        self.annotation_counter = 0
        self.annotations = []
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
    def generate_2d_bounding_boxes(self, instance_segm_map, class_labels):
        """
        Generate 2D bounding box annotations from instance segmentation
        
        Args:
            instance_segm_map: 2D array with instance IDs
            class_labels: Dictionary mapping instance IDs to class names
            
        Returns:
            List of bounding boxes in [x_min, y_min, width, height, label, instance_id] format
        """
        bboxes = []
        
        # Get unique instance IDs excluding background (usually 0)
        unique_instances = np.unique(instance_segm_map)
        unique_instances = unique_instances[unique_instances != 0]  # Exclude background
        
        for instance_id in unique_instances:
            # Get mask for this instance
            mask = (instance_segm_map == instance_id)
            
            # Find bounding box
            rows, cols = np.where(mask)
            if len(rows) > 0 and len(cols) > 0:
                x_min, x_max = np.min(cols), np.max(cols)
                y_min, y_max = np.min(rows), np.max(rows)
                
                width = x_max - x_min
                height = y_max - y_min
                
                # Get class label
                label = class_labels.get(instance_id, f"unknown_{instance_id}")
                
                bboxes.append([int(x_min), int(y_min), int(width), int(height), label, int(instance_id)])
        
        return bboxes
    
    def generate_keypoints_annotation(self, humanoid_joints, image_shape):
        """
        Generate 2D keypoints annotation for humanoid pose
        
        Args:
            humanoid_joints: Dictionary with 3D joint positions in camera space
            image_shape: Shape of the image (height, width, channels)
            
        Returns:
            Keypoints annotation in COCO format
        """
        # Convert 3D joint positions to 2D image coordinates
        # This is a simplified projection - in real implementation, 
        # you'd use camera intrinsic matrix for proper projection
        height, width = image_shape[:2]
        
        keypoints = []
        for joint_name, (x, y, z) in humanoid_joints.items():
            # Simple projection - in reality you'd use proper camera calibration
            # and project 3D point to 2D image
            u = int((x * width) / (2 * max(abs(x), 1)) + width / 2) if x != 0 else width // 2
            v = int((y * height) / (2 * max(abs(y), 1)) + height / 2) if y != 0 else height // 2
            
            # Ensure coordinates are within image bounds
            u = max(0, min(width - 1, u))
            v = max(0, min(height - 1, v))
            
            # Add keypoint with visibility flag (x, y, visibility)
            # Visibility: 0=not labeled, 1=labeled but not visible, 2=labeled and visible
            visibility = 2 if 0 <= u < width and 0 <= v < height else 1
            keypoints.extend([u, v, visibility])
        
        return keypoints
    
    def generate_3d_annotations(self, depth_map, camera_intrinsics, object_poses):
        """
        Generate 3D annotations from depth information
        
        Args:
            depth_map: 2D array of depth values
            camera_intrinsics: Camera intrinsic parameters
            object_poses: Dictionary with object poses in world coordinates
            
        Returns:
            3D bounding box and pose annotations
        """
        # Convert depth to 3D points
        height, width = depth_map.shape[:2]
        fx, fy, cx, cy = camera_intrinsics
        
        # Generate point cloud
        points_3d = []
        for v in range(height):
            for u in range(width):
                z = depth_map[v, u]
                if z > 0:  # Valid depth
                    x = (u - cx) * z / fx
                    y = (v - cy) * z / fy
                    points_3d.append([x, y, z])
        
        # For each known object, estimate 3D bbox from pose
        annotations_3d = {}
        for obj_id, pose in object_poses.items():
            # pose contains position (x, y, z) and orientation (quaternion)
            pos_3d = pose[:3]  # x, y, z
            quat = pose[3:]   # w, x, y, z quaternion
            
            # In real implementation, would fit 3D bbox to object
            # For now, use rough estimates based on object type
            extent = self._estimate_object_extent(obj_id)
            bbox_3d = {
                'center': pos_3d.tolist(),
                'extent': extent,
                'rotation': quat
            }
            
            annotations_3d[obj_id] = bbox_3d
        
        return points_3d, annotations_3d
    
    def _estimate_object_extent(self, object_id):
        """
        Estimate object extent based on object type
        """
        # Default extents for common objects
        extents = {
            'humanoid_head': [0.2, 0.2, 0.2],
            'humanoid_torso': [0.4, 0.3, 0.5],
            'humanoid_limb': [0.5, 0.1, 0.1],  # For limbs like arms/legs
            'cube': [0.1, 0.1, 0.1],
            'sphere': [0.1, 0.1, 0.1],
            'cylinder': [0.05, 0.05, 0.2]
        }
        
        # Extract object type from ID
        obj_type = 'unknown'
        for known_type in extents.keys():
            if known_type in object_id.lower():
                obj_type = known_type
                break
        
        return extents.get(obj_type, [0.3, 0.3, 0.3])  # Default
    
    def save_annotations_coco_format(self, image_filename, 
                                   bboxes, keypoints=None, 
                                   segmentation=None,
                                   categories=None):
        """
        Save annotations in COCO format
        
        Args:
            image_filename: Path to the corresponding image
            bboxes: List of bounding boxes
            keypoints: List of keypoints
            segmentation: Segmentation data
            categories: Category definitions
        """
        # Define category mapping if not provided
        if categories is None:
            categories = [
                {"id": 1, "name": "humanoid_robot", "supercategory": "robot"},
                {"id": 2, "name": "human", "supercategory": "person"},
                {"id": 3, "name": "object", "supercategory": "object"}
            ]
        
        # Create COCO annotation entry
        annotation_entry = {
            "info": {
                "year": 2025,
                "version": "1.0",
                "description": "Synthetic Humanoid Dataset",
                "contributor": "Isaac Sim Synthetic Data Pipeline",
                "url": "",
                "date_created": "2025-12-18"
            },
            "licenses": [
                {
                    "id": 1,
                    "name": "Creative Commons Attribution 4.0 International",
                    "url": "https://creativecommons.org/licenses/by/4.0/"
                }
            ],
            "categories": categories,
            "images": [{
                "id": self.annotation_counter,
                "file_name": os.path.basename(image_filename),
                "width": 640,  # Would get from image
                "height": 480,
                "date_captured": "2025-12-18"
            }],
            "annotations": []
        }
        
        # Add bounding box annotations
        for i, bbox in enumerate(bboxes):
            x, y, width, height, label, instance_id = bbox
            
            # Determine category ID based on label
            cat_id = 1  # Default to humanoid_robot
            if "human" in label.lower():
                cat_id = 2
            elif "object" in label.lower():
                cat_id = 3
            
            annotation_entry["annotations"].append({
                "id": self.annotation_counter * 100 + i,
                "image_id": self.annotation_counter,
                "category_id": cat_id,
                "bbox": [float(x), float(y), float(width), float(height)],
                "area": float(width * height),
                "iscrowd": 0,
                "segmentation": segmentation if segmentation else []
            })
        
        # Create filename for annotation file
        ann_filename = f"annotations_{self.annotation_counter:06d}.json"
        ann_path = os.path.join(self.output_dir, ann_filename)
        
        # Save annotation file
        with open(ann_path, 'w') as f:
            json.dump(annotation_entry, f, indent=2)
        
        self.annotation_counter += 1
        carb.log_info(f"Annotations saved to: {ann_path}")
        
        return ann_path
    
    def process_synthetic_frame(self, frame_data):
        """
        Process a single synthetic frame and generate all annotations
        
        Args:
            frame_data: Dictionary containing synthetic frame data
                     {
                       'rgb': np.array, 
                       'depth': np.array, 
                       'seg': np.array, 
                       'inst_seg': np.array,
                       'camera_params': dict,
                       'object_poses': dict,
                       'joints': dict
                     }
        """
        rgb_image = frame_data.get('rgb')
        depth_map = frame_data.get('depth')
        seg_map = frame_data.get('seg')
        inst_seg_map = frame_data.get('inst_seg')
        camera_params = frame_data.get('camera_params', {})
        object_poses = frame_data.get('object_poses', {})
        joints = frame_data.get('joints', {})
        
        # Generate bounding boxes
        class_labels = self._create_class_label_mapping(inst_seg_map, object_poses)
        bboxes = self.generate_2d_bounding_boxes(inst_seg_map, class_labels)
        
        # Generate keypoints (for humanoid pose)
        if joints:
            keypoints = self.generate_keypoints_annotation(joints, rgb_image.shape)
        else:
            keypoints = []
        
        # Generate 3D annotations
        if depth_map is not None and camera_params:
            points_3d, bbox_3d = self.generate_3d_annotations(depth_map, 
                                                            camera_params.get('intrinsics', []),
                                                            object_poses)
        else:
            points_3d, bbox_3d = [], {}
        
        # Save annotations
        image_path = os.path.join(self.output_dir, f"rgb_{self.annotation_counter:06d}.png")
        if rgb_image is not None:
            # Save RGB image
            Image.fromarray(rgb_image).save(image_path)
        
        annotation_path = self.save_annotations_coco_format(
            image_path, bboxes, keypoints
        )
        
        # Store for record
        self.annotations.append({
            'frame_id': self.annotation_counter - 1,
            'image_path': image_path,
            'annotation_path': annotation_path,
            'bboxes': bboxes,
            'keypoints': keypoints,
            '3d_annotations': bbox_3d
        })
        
        return {
            'image_path': image_path,
            'annotation_path': annotation_path,
            'bboxes': bboxes,
            'keypoints': keypoints
        }
    
    def _create_class_label_mapping(self, inst_seg_map, object_poses):
        """
        Create mapping between instance IDs and class labels
        """
        class_labels = {}
        
        # Map known object poses to instance IDs
        # This would be done by matching spatial location with instance segmentation
        for obj_id, pose in object_poses.items():
            # In real implementation, you'd match object locations to instance masks
            # For now, return a simple mapping based on instance IDs in segmentation
            pass
            
        # Default mapping based on unique instance IDs
        unique_ids = np.unique(inst_seg_map)
        for idx, unique_id in enumerate(unique_ids):
            if unique_id != 0:  # Skip background
                # Try to infer object type from pose dictionary if available
                obj_type = "object"  # Default
                for obj_id in object_poses.keys():
                    if obj_id in obj_id:
                        obj_type = obj_id
                        break
                
                class_labels[int(unique_id)] = obj_type
        
        return class_labels
    
    def save_dataset_manifest(self, dataset_info=None):
        """
        Save a manifest file describing the generated dataset
        """
        manifest = {
            "dataset_name": "Synthetic Humanoid Perception Dataset",
            "version": "1.0",
            "created_date": "2025-12-18",
            "generator": "Isaac Sim Synthetic Data Pipeline",
            "synthetic": True,
            "domain_randomization": True,
            "total_frames": len(self.annotations),
            "categories": [
                {"id": 0, "name": "background"},
                {"id": 1, "name": "humanoid_robot"},
                {"id": 2, "name": "human"},
                {"id": 3, "name": "environment_object"},
                {"id": 4, "name": "prop_object"}
            ],
            "annotation_stats": {
                "total_annotations": len(self.annotations),
                "has_bounding_boxes": all('bboxes' in ann for ann in self.annotations),
                "has_keypoints": all('keypoints' in ann for ann in self.annotations),
                "has_segmentation": True  # Since we're using instance segmentation
            }
        }
        
        if dataset_info:
            manifest.update(dataset_info)
        
        manifest_path = os.path.join(self.output_dir, "dataset_manifest.json")
        with open(manifest_path, 'w') as f:
            json.dump(manifest, f, indent=2)
        
        carb.log_info(f"Dataset manifest saved to: {manifest_path}")
        return manifest_path


# Example usage:
# annotation_pipe = SyntheticAnnotationPipeline(output_dir="./humanoid_synthetic_data")
# 
# # Process sample frame data (in real implementation, this comes from Isaac Sim)
# sample_frame = {
#     'rgb': np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8),
#     'depth': np.random.rand(480, 640).astype(np.float32) * 10.0,
#     'inst_seg': np.random.randint(0, 10, (480, 640), dtype=np.int32),
#     'camera_params': {'intrinsics': [600, 600, 320, 240]},  # fx, fy, cx, cy
#     'object_poses': {'humanoid_0': [1.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0]},  # pos + quat
#     'joints': {'head': [1.0, 0.0, 1.8], 'left_hand': [1.2, 0.3, 1.5], 'right_hand': [0.8, -0.3, 1.5]}
# }
# 
# result = annotation_pipe.process_synthetic_frame(sample_frame)
# annotation_pipe.save_dataset_manifest()
```

### Optimized Data Generation Pipeline

```python
# optimized_pipeline.py
import omni.replicator.core as rep
import carb
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import os

class OptimizedSyntheticPipeline:
    """
    Optimized pipeline for high-throughput synthetic data generation
    """
    def __init__(self, stage, output_dir="./optimized_synthetic_data"):
        self.stage = stage
        self.output_dir = output_dir
        self.rep = rep
        self.batch_size = 10
        self.frame_skip = 1  # Generate every N frames
        self.current_frame = 0
        self.max_workers = 4  # Number of parallel processing workers
        
        # Statistics tracking
        self.stats = {
            'frames_generated': 0,
            'annotations_created': 0,
            'generation_time': 0.0
        }
        
        os.makedirs(output_dir, exist_ok=True)

    def setup_fast_rendering(self, 
                           resolution=(640, 480),
                           render_frequency=30,  # Hz
                           use_gpu=True):
        """
        Configure rendering for maximum throughput
        """
        # Set up low-resolution rendering for initial testing
        # Higher resolutions can be used for final output
        self.render_resolution = resolution
        
        # Configure render settings
        render_settings = rep.create.render_settings(
            resolution=resolution,
            frequency=render_frequency,
            device_type="cuda" if use_gpu else "cpu"
        )
        
        carb.log_info(f"Fast rendering configured: {resolution[0]}x{resolution[1]} @ {render_frequency}Hz")
        return render_settings

    def setup_batch_generation(self, batch_size=10, frame_skip=1):
        """
        Set up batch generation parameters
        
        Args:
            batch_size: Number of frames to generate per batch
            frame_skip: Generate every Nth frame (skip intermediate frames)
        """
        self.batch_size = batch_size
        self.frame_skip = frame_skip
        
        carb.log_info(f"Batch generation configured: batch_size={batch_size}, frame_skip={frame_skip}")

    def generate_batch(self, 
                      scenario_configs,
                      annotator_setup_func,
                      writer_setup_func):
        """
        Generate a batch of synthetic data with parallel processing
        
        Args:
            scenario_configs: List of scenario configurations
            annotator_setup_func: Function to set up annotators
            writer_setup_func: Function to set up writers
        """
        start_time = carb.tools.get_time()
        
        for batch_idx in range(0, len(scenario_configs), self.batch_size):
            batch_scenarios = scenario_configs[batch_idx:batch_idx + self.batch_size]
            
            # Process batch with parallel workers
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                futures = []
                
                for scenario_config in batch_scenarios:
                    future = executor.submit(
                        self._process_scenario, 
                        scenario_config, 
                        annotator_setup_func, 
                        writer_setup_func
                    )
                    futures.append(future)
                
                # Collect results
                for future in futures:
                    result = future.result()
                    if result:
                        self.stats['frames_generated'] += result.get('frames', 0)
                        self.stats['annotations_created'] += result.get('annotations', 0)
        
        end_time = carb.tools.get_time()
        self.stats['generation_time'] += (end_time - start_time)
        
        carb.log_info(f"Batch generation complete. Stats: {self.stats}")

    def _process_scenario(self, scenario_config, annotator_setup, writer_setup):
        """
        Process a single scenario configuration
        """
        try:
            # Apply scenario configuration
            self._apply_scenario_transformations(scenario_config)
            
            # Set up annotators and writers for this scenario
            annotator_setup()
            writer = writer_setup()
            
            # Generate frames for this scenario
            frames_processed = 0
            annotations_created = 0
            
            # Simulate frame generation (in real implementation, this would 
            # interface with Isaac Sim's rendering pipeline)
            for frame_idx in range(0, scenario_config.get('num_frames', 100), self.frame_skip):
                # Render frame
                frame_data = self._simulate_render_frame(frame_idx)
                
                # Process annotations
                if frame_idx % 10 == 0:  # Annotate every 10th frame
                    annotation_result = self._process_frame_annotations(frame_data)
                    if annotation_result:
                        annotations_created += 1
                
                frames_processed += 1
            
            return {
                'frames': frames_processed,
                'annotations': annotations_created
            }
            
        except Exception as e:
            carb.log_error(f"Error processing scenario: {e}")
            return None

    def _apply_scenario_transformations(self, scenario_config):
        """
        Apply transformations for the scenario
        """
        # In real implementation, this would modify the scene
        # based on the scenario configuration
        pass

    def _simulate_render_frame(self, frame_idx):
        """
        Simulate frame rendering (placeholder)
        """
        # This is a placeholder - in real implementation, this would
        # interface with Isaac Sim's rendering system
        return {
            'frame_idx': frame_idx,
            'rgb_data': np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8),
            'depth_data': np.random.rand(480, 640).astype(np.float32),
            'seg_data': np.random.randint(0, 5, (480, 640), dtype=np.int32)
        }

    def _process_frame_annotations(self, frame_data):
        """
        Process annotations for a single frame
        """
        # This would interface with the annotation pipeline
        # In a real implementation, this would run the full annotation process
        # through the synthetic annotation pipeline
        return True

    def setup_quality_vs_performance_tradeoff(self, 
                                            quality_level="balanced",
                                            render_settings=None):
        """
        Configure settings based on desired quality vs performance trade-off
        
        Args:
            quality_level: "speed", "balanced", or "quality"
            render_settings: Pre-configured render settings to use
        """
        if quality_level == "speed":
            # Optimize for maximum throughput
            settings = {
                'resolution': [320, 240],  # Lower resolution
                'anti_aliasing': "none",    # Disable AA
                'shadows': "none",          # Disable shadows
                'post_processing': False,   # Disable post-processing
                'texture_quality': "low"
            }
        elif quality_level == "quality":
            # Optimize for maximum quality
            settings = {
                'resolution': [1920, 1080], # Higher resolution
                'anti_aliasing': "fxaa",    # Enable FXAA
                'shadows': "high",          # Enable high-quality shadows
                'post_processing': True,    # Enable post-processing
                'texture_quality': "high"
            }
        else:  # balanced
            # Balanced settings
            settings = {
                'resolution': [640, 480],
                'anti_aliasing': "msaa",    # Moderate MSAA
                'shadows': "medium",
                'post_processing': True,
                'texture_quality': "medium"
            }
        
        # Apply settings (this is conceptual - actual implementation would 
        # interface with Isaac Sim's renderer configuration)
        carb.log_info(f"Quality settings configured for '{quality_level}' level: {settings}")
        return settings

    def run_optimized_generation(self, scenarios, quality_level="balanced"):
        """
        Run the complete optimized generation pipeline
        
        Args:
            scenarios: List of scenario configurations
            quality_level: Quality vs performance setting
        """
        # Configure rendering settings
        render_settings = self.setup_quality_vs_performance_tradeoff(quality_level)
        
        # Set up annotators
        def setup_annotators():
            # This would set up the replicator annotators
            annotators = []
            annotators.append(rep.AnnotatorRegistry.get_annotator("rgb"))
            annotators.append(rep.AnnotatorRegistry.get_annotator("depth"))
            annotators.append(rep.AnnotatorRegistry.get_annotator("semantic_segmentation"))
            return annotators
        
        # Set up writers
        def setup_writers():
            # This would set up the replicator writers
            writer = rep.WriterRegistry.get("BasicWriter")
            writer.initialize(
                output_dir=self.output_dir,
                rgb=True,
                distance_to_camera=True,
                semantic_segmentation=True
            )
            return writer
        
        # Generate the data
        self.generate_batch(scenarios, setup_annotators, setup_writers)
        
        # Print final statistics
        self.print_generation_stats()

    def print_generation_stats(self):
        """
        Print statistics about the generation process
        """
        carb.log_info("=" * 50)
        carb.log_info("SYNTHETIC DATA GENERATION STATISTICS")
        carb.log_info("=" * 50)
        carb.log_info(f"Frames Generated: {self.stats['frames_generated']}")
        carb.log_info(f"Annotations Created: {self.stats['annotations_created']}")
        carb.log_info(f"Generation Time: {self.stats['generation_time']:.2f}s")
        
        if self.stats['generation_time'] > 0:
            rate = self.stats['frames_generated'] / self.stats['generation_time']
            carb.log_info(f"Generation Rate: {rate:.2f} frames/sec")
        
        if self.stats['frames_generated'] > 0:
            annot_per_frame = self.stats['annotations_created'] / self.stats['frames_generated']
            carb.log_info(f"Annotations per Frame: {annot_per_frame:.2f}")
        
        carb.log_info("=" * 50)


# Example usage:
# stage = omni.usd.get_context().get_stage()
# optimizer = OptimizedSyntheticPipeline(stage, "./fast_synthetic_data")
# 
# # Define scenarios for generation
# scenarios = [
#     {"type": "standing", "num_frames": 100, "lighting": "indoor"},
#     {"type": "walking", "num_frames": 150, "lighting": "outdoor"},
#     {"type": "manipulation", "num_frames": 120, "lighting": "mixed"}
# ]
# 
# # Run optimized generation
# optimizer.run_optimized_generation(scenarios, quality_level="balanced")
```

## Summary

Synthetic data generation in Isaac Sim provides powerful capabilities for humanoid robot perception tasks:

1. **Camera Configuration**: Setting up multiple cameras for comprehensive scene capture
2. **Domain Randomization**: Techniques to improve model robustness and real-world transfer
3. **Complex Scene Synthesis**: Creating diverse scenarios with humanoid robots and environments
4. **Automatic Annotation**: Generating high-quality labels for training data
5. **Performance Optimization**: Techniques for maximizing data generation throughput

The combination of high-fidelity rendering, perfect annotations, and domain randomization makes Isaac Sim an ideal platform for generating training data for humanoid robot perception systems. By leveraging these capabilities, developers can create diverse, labeled datasets that would be difficult or impossible to collect with physical robots.

The synthetic data generation pipeline enables:
- Creation of labeled training sets for neural networks
- Simulation of rare or dangerous scenarios safely
- Control over environmental conditions for consistent data
- Generation of multi-modal sensor data (RGB, depth, segmentation, etc.)

In the next section, we'll explore how to integrate this synthetic data generation with Isaac Sim's simulation capabilities for end-to-end humanoid robot development workflows.