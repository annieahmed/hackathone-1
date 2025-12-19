---
title: "Hybrid Simulation Workflows: Unity and Gazebo Integration"
sidebar_position: 17
---

## Learning Objectives

By the end of this section, you will be able to:

- Design and implement hybrid simulation workflows combining Unity and Gazebo
- Synchronize state data between Gazebo physics and Unity visualization
- Implement bidirectional communication for real-time integration
- Create flexible simulation architectures that leverage both tools' strengths
- Configure hybrid systems for different simulation requirements and use cases
- Troubleshoot common issues in hybrid simulation workflows

## Introduction to Hybrid Simulation

Hybrid simulation workflows combine the strengths of different simulation tools to create more effective and realistic environments for humanoid robot development. The most common combination is Unity and Gazebo, where:

- **Gazebo** provides accurate physics simulation, realistic sensor simulation, and strong ROS integration
- **Unity** contributes superior visual rendering, VR/AR capabilities, and advanced user interfaces

This combination creates a powerful environment where the physics and sensor accuracy of Gazebo can be paired with the visual quality and interaction capabilities of Unity.

## Architecture of Hybrid Systems

The architecture of a hybrid Unity-Gazebo system typically follows this pattern:

```
Unity (Visuals, UI)
   ↓ (State Sync)
Gazebo (Physics, Sensors) 
   ↓ (ROS Network)
Control Algorithms
```

The synchronization layer is critical and must handle:
- Robot and environment state
- Sensor data (cameras, LiDAR, IMU)
- Control commands
- Timing and synchronization

## Implementation of State Synchronization

### 1. Basic State Synchronization

The core of the hybrid system is state synchronization between Unity and Gazebo:

```python
#!/usr/bin/env python3
# State synchronization between Unity and Gazebo
# File: unity_gazebo_sync.py

import rospy
import time
import tf.transformations as transformations
from std_msgs.msg import String, Float64
from geometry_msgs.msg import Pose, Twist, Point, Vector3
from nav_msgs.msg import Odometry
from sensor_msgs.msg import JointState, Imu, LaserScan
from gazebo_msgs.msg import ModelStates
import threading
import json
import socket
import struct

class UnityGazeboSync:
    """
    Synchronizes state between Gazebo and Unity
    """
    def __init__(self):
        # Initialize ROS node
        rospy.init_node('unity_gazebo_sync')
        
        # Configuration
        self.unity_ip = rospy.get_param('~unity_ip', '127.0.0.1')
        self.unity_port = rospy.get_param('~unity_port', 5555)
        self.sync_rate = rospy.get_param('~sync_rate', 60)  # Hz
        
        # Socket connection to Unity
        self.unity_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.unity_socket.settimeout(0.01)  # Non-blocking
        
        # Robot state tracking
        self.robot_positions = {}
        self.robot_orientations = {}
        self.robot_velocities = {}
        
        # Subscribers for Gazebo state
        self.gazebo_state_sub = rospy.Subscriber('/gazebo/model_states', ModelStates, self.gazebo_state_callback)
        self.joint_state_sub = rospy.Subscriber('/joint_states', JointState, self.joint_state_callback)
        
        # Publishers for Unity state (when Unity sends state)
        self.unity_odom_pub = rospy.Publisher('/unity/odom', Odometry, queue_size=10)
        
        # Initialize synchronization thread
        self.sync_thread = threading.Thread(target=self.synchronization_loop)
        self.sync_thread.daemon = True
        self.running = True
        
        # Lock for thread safety
        self.state_lock = threading.Lock()
        
        rospy.loginfo("Unity-Gazebo synchronization initialized")

    def gazebo_state_callback(self, msg):
        """
        Callback for Gazebo model states
        """
        with self.state_lock:
            for i, name in enumerate(msg.name):
                if name.startswith('humanoid'):  # Adjust based on your model names
                    self.robot_positions[name] = msg.pose[i].position
                    self.robot_orientations[name] = msg.pose[i].orientation
                    self.robot_velocities[name] = msg.twist[i].linear

    def joint_state_callback(self, msg):
        """
        Callback for joint states
        """
        with self.state_lock:
            # Store joint information if needed for detailed synchronization
            pass

    def synchronization_loop(self):
        """
        Main synchronization loop
        """
        rate = rospy.Rate(self.sync_rate)
        
        while not rospy.is_shutdown() and self.running:
            # Send state to Unity
            self.send_state_to_unity()
            
            # Receive state from Unity
            self.receive_state_from_unity()
            
            rate.sleep()

    def send_state_to_unity(self):
        """
        Send robot and environment state to Unity
        """
        with self.state_lock:
            # Prepare state data
            state_data = {
                'timestamp': rospy.Time.now().to_sec(),
                'robots': {}
            }
            
            for name, pos in self.robot_positions.items():
                if name in self.robot_orientations:
                    state_data['robots'][name] = {
                        'position': [pos.x, pos.y, pos.z],
                        'quaternion': [
                            self.robot_orientations[name].x,
                            self.robot_orientations[name].y,
                            self.robot_orientations[name].z,
                            self.robot_orientations[name].w
                        ],
                        'velocity': [
                            self.robot_velocities[name].x if name in self.robot_velocities else 0.0,
                            self.robot_velocities[name].y if name in self.robot_velocities else 0.0,
                            self.robot_velocities[name].z if name in self.robot_velocities else 0.0
                        ]
                    }
        
        # Send via UDP
        try:
            data = json.dumps(state_data).encode()
            self.unity_socket.sendto(data, (self.unity_ip, self.unity_port))
        except socket.error as e:
            rospy.logwarn(f"Failed to send state to Unity: {e}")

    def receive_state_from_unity(self):
        """
        Receive state changes from Unity
        """
        try:
            data, addr = self.unity_socket.recvfrom(4096)
            state_data = json.loads(data.decode())
            
            # Process received state and update Gazebo accordingly
            self.process_unity_state(state_data)
        except socket.error:
            # No data received (timeout), which is normal
            pass
        except json.JSONDecodeError as e:
            rospy.logwarn(f"Failed to decode Unity state: {e}")

    def process_unity_state(self, state_data):
        """
        Process state received from Unity and update ROS accordingly
        """
        # This would typically call Gazebo services to update model states
        # For this example, we'll just log the received state
        if 'user_input' in state_data:
            rospy.loginfo(f"User input from Unity: {state_data['user_input']}")
    
    def start(self):
        """
        Start synchronization
        """
        self.sync_thread.start()
        rospy.loginfo("Synchronization started")
    
    def stop(self):
        """
        Stop synchronization
        """
        self.running = False
        if self.sync_thread.is_alive():
            self.sync_thread.join()
        self.unity_socket.close()
        rospy.loginfo("Synchronization stopped")

def main():
    sync = UnityGazeboSync()
    
    try:
        sync.start()
        rospy.spin()
    except KeyboardInterrupt:
        rospy.loginfo("Shutting down Unity-Gazebo sync")
    finally:
        sync.stop()

if __name__ == '__main__':
    main()
```

### 2. Unity Side Implementation

On the Unity side, we need to implement the corresponding synchronization logic:

```csharp
// UnityGazeboBridge.cs
using UnityEngine;
using System.Collections;
using System.Collections.Generic;
using System.Net.Sockets;
using System.Text;
using Newtonsoft.Json.Linq;
using Newtonsoft.Json;

public class UnityGazeboBridge : MonoBehaviour
{
    [Header("Network Configuration")]
    public string gazeboIp = "127.0.0.1";
    public int gazeboPort = 5555;
    public int localPort = 5556; // Unity listens on this port
    
    [Header("Robot Configuration")]
    public Transform[] robotModels;
    public string[] robotNames;
    
    [Header("Synchronization Settings")]
    public float syncRate = 60f; // Hz
    public float maxSyncDelay = 0.1f; // Seconds
    
    [Header("Debug")]
    public bool debugLogging = true;

    private UdpClient udpClient;
    private bool isReceiving = false;
    private Dictionary<string, RobotState> robotStates = new Dictionary<string, RobotState>();
    
    private float lastSyncTime;
    private float syncInterval;
    
    [System.Serializable]
    public class RobotState
    {
        public Vector3 position;
        public Quaternion rotation;
        public Vector3 velocity;
        public float timestamp;
    }
    
    void Start()
    {
        syncInterval = 1f / syncRate;
        lastSyncTime = Time.time;
        
        // Initialize UDP client for receiving from Gazebo
        try
        {
            udpClient = new UdpClient(localPort);
            StartReceiving();
            
            if (debugLogging)
                Debug.Log($"Unity listening on port {localPort} for Gazebo data");
        }
        catch (System.Exception e)
        {
            Debug.LogError($"Failed to create UDP client: {e.Message}");
        }
    }

    void Update()
    {
        // Periodically send state back to Gazebo
        if (Time.time - lastSyncTime >= syncInterval)
        {
            SendStateToGazebo();
            lastSyncTime = Time.time;
        }
    }

    void StartReceiving()
    {
        isReceiving = true;
        StartCoroutine(ReceiveData());
    }

    IEnumerator ReceiveData()
    {
        while (isReceiving)
        {
            try
            {
                System.Net.IPEndPoint remoteEP = null;
                byte[] data = udpClient.Receive(ref remoteEP);
                
                string json = Encoding.UTF8.GetString(data);
                ProcessGazeboState(json);
            }
            catch (System.Exception e)
            {
                if (!(e is System.Net.Sockets.SocketException && 
                      ((System.Net.Sockets.SocketException)e).ErrorCode == 10060)) // Timeout
                {
                    Debug.LogError($"UDP receive error: {e.Message}");
                }
            }
            
            yield return new WaitForSeconds(0.001f); // Small delay to prevent blocking
        }
    }

    void ProcessGazeboState(string json)
    {
        try
        {
            JObject stateData = JObject.Parse(json);
            float receivedTimestamp = (float)stateData["timestamp"];
            
            // Check if this is recent enough
            if (Time.time - receivedTimestamp > maxSyncDelay)
            {
                return; // Too old, ignore
            }
            
            // Update robot states
            if (stateData.ContainsKey("robots"))
            {
                foreach (var robotEntry in stateData["robots"])
                {
                    string name = (string)((JProperty)robotEntry).Name;
                    JObject robotData = (JObject)((JProperty)robotEntry).Value;
                    
                    RobotState state = new RobotState();
                    state.timestamp = receivedTimestamp;
                    state.position = JsonToVector3((JArray)robotData["position"]);
                    state.rotation = JsonToQuaternion((JArray)robotData["quaternion"]);
                    state.velocity = JsonToVector3((JArray)robotData["velocity"]);
                    
                    robotStates[name] = state;
                    
                    // Update Unity objects
                    UpdateRobotModel(name, state);
                }
            }
        }
        catch (System.Exception e)
        {
            Debug.LogError($"Failed to parse Gazebo state: {e.Message}");
        }
    }

    void UpdateRobotModel(string robotName, RobotState state)
    {
        // Find corresponding Unity model
        for (int i = 0; i < robotNames.Length; i++)
        {
            if (robotNames[i] == robotName && i < robotModels.Length)
            {
                // Smoothly interpolate to avoid jittering
                robotModels[i].position = Vector3.Lerp(robotModels[i].position, state.position, Time.deltaTime * 10);
                robotModels[i].rotation = Quaternion.Slerp(robotModels[i].rotation, state.rotation, Time.deltaTime * 10);
                break;
            }
        }
    }

    void SendStateToGazebo()
    {
        // Prepare state to send back to Gazebo
        var stateData = new
        {
            timestamp = Time.time,
            user_input = new {
                // Add any user input data
                keyboard_input = Input.inputString,
                mouse_position = Input.mousePosition
            },
            robot_control = new {
                // Add any robot control commands from Unity
            }
        };
        
        string json = JsonConvert.SerializeObject(stateData);
        
        try
        {
            byte[] data = Encoding.UTF8.GetBytes(json);
            udpClient.Send(data, data.Length, gazeboIp, gazeboPort);
        }
        catch (System.Exception e)
        {
            Debug.LogError($"Failed to send state to Gazebo: {e.Message}");
        }
    }

    Vector3 JsonToVector3(JArray array)
    {
        return new Vector3((float)array[0], (float)array[1], (float)array[2]);
    }

    Quaternion JsonToQuaternion(JArray array)
    {
        return new Quaternion((float)array[0], (float)array[1], (float)array[2], (float)array[3]);
    }

    void OnDestroy()
    {
        isReceiving = false;
        if (udpClient != null)
        {
            udpClient.Close();
        }
    }
}
```

## Advanced Hybrid Workflow Patterns

### 1. Perception Training Workflow

Using Unity for high-quality rendering and Gazebo for physics to generate training data:

```python
# perception_training_workflow.py
import rospy
from sensor_msgs.msg import Image, CameraInfo, LaserScan
from std_msgs.msg import Header
import cv2
import numpy as np
import threading
from unity_simulation_msgs.msg import HighQualityImage
from gazebo_msgs.srv import SetModelState
from gazebo_msgs.msg import ModelState

class PerceptionTrainingWorkflow:
    """
    Hybrid workflow for generating perception training data
    Unity provides high-quality visuals, Gazebo provides physics-accurate simulation
    """
    def __init__(self):
        rospy.init_node('perception_training_workflow')
        
        # Configuration
        self.scene_complexity = rospy.get_param('~scene_complexity', 'medium')  # low, medium, high
        self.annotation_quality = rospy.get_param('~annotation_quality', 'high')  # low, medium, high
        self.generate_segmentation = rospy.get_param('~generate_segmentation', True)
        
        # Publishers for training data
        self.training_image_pub = rospy.Publisher('/training_data/image', Image, queue_size=10)
        self.training_depth_pub = rospy.Publisher('/training_data/depth', Image, queue_size=10)
        
        # Subscribers for Unity high-quality imagery
        self.unity_image_sub = rospy.Subscriber('/unity/high_quality_image', HighQualityImage, self.unity_image_callback)
        
        # Subscribers for Gazebo sensor data
        self.gazebo_image_sub = rospy.Subscriber('/gazebo/camera/image_raw', Image, self.gazebo_image_callback)
        self.gazebo_depth_sub = rospy.Subscriber('/gazebo/depth/image_raw', Image, self.gazebo_depth_callback)
        
        # Lock for thread safety
        self.data_lock = threading.Lock()
        self.synced_data_buffer = []
        self.max_buffer_size = 100
        
        # Timestamp alignment
        self.timestamp_tolerance = 0.01  # 10ms tolerance
        
        rospy.loginfo("Perception training workflow initialized")

    def unity_image_callback(self, msg):
        """
        Process high-quality image from Unity
        """
        with self.data_lock:
            # Store Unity data with timestamp
            unity_data = {
                'timestamp': msg.header.stamp.to_sec(),
                'image': self.ros_image_to_cv2(msg.image),
                'source': 'unity',
                'quality': 'high'
            }
            
            # Align with Gazebo data if possible
            self.align_and_process_data(unity_data)

    def gazebo_image_callback(self, msg):
        """
        Process physics-accurate image from Gazebo
        """
        with self.data_lock:
            # Store Gazebo data with timestamp
            gazebo_data = {
                'timestamp': msg.header.stamp.to_sec(),
                'image': self.ros_image_to_cv2(msg),
                'source': 'gazebo',
                'quality': 'simulated'
            }
            
            # Align with Unity data if possible
            self.align_and_process_data(gazebo_data)

    def gazebo_depth_callback(self, msg):
        """
        Process depth data from Gazebo
        """
        with self.data_lock:
            depth_data = {
                'timestamp': msg.header.stamp.to_sec(),
                'depth_image': self.ros_image_to_cv2(msg),
                'source': 'gazebo_depth'
            }
            
            self.process_depth_data(depth_data)

    def align_and_process_data(self, new_data):
        """
        Align data from different sources based on timestamps
        """
        # Look for matching timestamps in buffer
        for i, buffered_data in enumerate(self.synced_data_buffer[:]):
            time_diff = abs(new_data['timestamp'] - buffered_data['timestamp'])
            
            if time_diff < self.timestamp_tolerance:
                # Found matching timestamps - create training pair
                training_pair = self.create_training_pair(buffered_data, new_data)
                self.publish_training_data(training_pair)
                
                # Remove processed pair from buffer
                del self.synced_data_buffer[i]
                break
        else:
            # No match found, add to buffer
            if len(self.synced_data_buffer) < self.max_buffer_size:
                self.synced_data_buffer.append(new_data)

    def create_training_pair(self, data1, data2):
        """
        Create a training data pair from two different data sources
        """
        # Determine which is real and which is synthetic
        if (data1['source'] == 'unity' and data2['source'] == 'gazebo') or \
           (data1['source'] == 'gazebo' and data2['source'] == 'unity'):
            
            # Create aligned training data
            return {
                'high_quality_image': data1['image'] if data1['source'] == 'unity' else data2['image'],
                'physics_accurate_image': data1['image'] if data1['source'] == 'gazebo' else data2['image'],
                'timestamp': min(data1['timestamp'], data2['timestamp']),
                'alignment_error': abs(data1['timestamp'] - data2['timestamp'])
            }
        
        return None

    def process_depth_data(self, depth_data):
        """
        Process depth information for perception training
        """
        # Combine with other data if needed
        pass

    def publish_training_data(self, training_pair):
        """
        Publish training data for machine learning pipeline
        """
        if training_pair and training_pair['alignment_error'] < self.timestamp_tolerance:
            # Convert to ROS Image message
            high_qual_img_msg = self.cv2_image_to_ros(training_pair['high_quality_image'])
            high_qual_img_msg.header.stamp = rospy.Time.from_sec(training_pair['timestamp'])
            high_qual_img_msg.header.frame_id = "training_camera_high_quality"
            self.training_image_pub.publish(high_qual_img_msg)
            
            phys_acc_img_msg = self.cv2_image_to_ros(training_pair['physics_accurate_image'])
            phys_acc_img_msg.header.stamp = rospy.Time.from_sec(training_pair['timestamp'])
            phys_acc_img_msg.header.frame_id = "training_camera_physics_accurate"
            # Publish to alternative topic for comparison
            
            rospy.loginfo(f"Published training pair with alignment error: {training_pair['alignment_error']:.4f}s")

    def ros_image_to_cv2(self, ros_image):
        """
        Convert ROS image message to OpenCV format
        """
        if ros_image.encoding == "rgb8":
            # Convert ROS Image to OpenCV format
            img = np.frombuffer(ros_image.data, dtype=np.uint8).reshape(ros_image.height, ros_image.width, -1)
            return img
        else:
            # Handle other encodings
            rospy.logwarn(f"Unsupported encoding: {ros_image.encoding}")
            return np.zeros((ros_image.height, ros_image.width, 3), dtype=np.uint8)

    def cv2_image_to_ros(self, cv_image):
        """
        Convert OpenCV image to ROS Image message
        """
        from cv_bridge import CvBridge
        bridge = CvBridge()
        
        # Convert CV2 image to ROS message
        ros_image = bridge.cv2_to_imgmsg(cv_image, encoding="rgb8")
        return ros_image

def main():
    workflow = PerceptionTrainingWorkflow()
    
    try:
        rospy.spin()
    except KeyboardInterrupt:
        rospy.loginfo("Shutting down perception training workflow")

if __name__ == '__main__':
    main()
```

### 2. Control Validation Workflow

Using the hybrid system for validating control algorithms:

```python
# control_validation_workflow.py
import rospy
import numpy as np
from geometry_msgs.msg import Twist, Pose, Point
from nav_msgs.msg import Odometry
from sensor_msgs.msg import JointState, Imu
from std_msgs.msg import Float64MultiArray
import threading
import time
import matplotlib.pyplot as plt
from unity_simulation_msgs.msg import UnityRobotState
from gazebo_msgs.msg import LinkStates
from tf.transformations import euler_from_quaternion, quaternion_from_euler

class ControlValidationWorkflow:
    """
    Hybrid workflow for validating control algorithms
    Compare performance between Unity and Gazebo simulation
    """
    def __init__(self):
        rospy.init_node('control_validation_workflow')
        
        # Configuration
        self.test_duration = rospy.get_param('~test_duration', 60.0)  # seconds
        self.control_frequency = rospy.get_param('~control_frequency', 50)  # Hz
        self.validation_metrics = rospy.get_param('~validation_metrics', 
                                                ['position_error', 'stability', 'energy_efficiency'])
        
        # Publishers for commands
        self.gazebo_cmd_pub = rospy.Publisher('/gazebo/joint_commands', JointState, queue_size=10)
        self.unity_cmd_pub = rospy.Publisher('/unity/joint_commands', JointState, queue_size=10)
        
        # Subscribers for state feedback
        self.gazebo_state_sub = rospy.Subscriber('/gazebo/link_states', LinkStates, self.gazebo_state_callback)
        self.unity_state_sub = rospy.Subscriber('/unity/robot_states', UnityRobotState, self.unity_state_callback)
        
        # Publishers for validation results
        self.validation_result_pub = rospy.Publisher('/validation/results', Float64MultiArray, queue_size=10)
        
        # Internal state
        self.gazebo_states = {}
        self.unity_states = {}
        self.command_history = []
        self.state_history = {'gazebo': [], 'unity': []}
        self.lock = threading.Lock()
        
        # Validation parameters
        self.start_time = None
        self.test_running = False
        
        rospy.loginfo("Control validation workflow initialized")

    def gazebo_state_callback(self, msg):
        """
        Update Gazebo state
        """
        with self.lock:
            for i, name in enumerate(msg.name):
                if 'humanoid' in name:  # Filter for humanoid links
                    self.gazebo_states[name] = {
                        'position': msg.pose[i].position,
                        'orientation': msg.pose[i].orientation,
                        'linear_velocity': msg.twist[i].linear,
                        'angular_velocity': msg.twist[i].angular
                    }
            
            # Log state for history
            if self.test_running:
                self.state_history['gazebo'].append({
                    'timestamp': rospy.Time.now().to_sec(),
                    'states': self.gazebo_states.copy()
                })

    def unity_state_callback(self, msg):
        """
        Update Unity state
        """
        with self.lock:
            # Parse Unity state message
            for i, link_name in enumerate(msg.link_names):
                if i < len(msg.positions) and i < len(msg.velocities):
                    self.unity_states[link_name] = {
                        'position': Point(*msg.positions[i]),
                        'velocity': Point(*msg.velocities[i]),
                        'timestamp': msg.timestamp
                    }
            
            # Log state for history
            if self.test_running:
                self.state_history['unity'].append({
                    'timestamp': msg.timestamp,  # Unity should provide its timestamp
                    'states': self.unity_states.copy()
                })

    def run_control_validation(self):
        """
        Run a complete validation test
        """
        if self.test_running:
            rospy.logwarn("Validation test already running!")
            return
        
        rospy.loginfo("Starting control validation test")
        self.test_running = True
        self.start_time = rospy.Time.now().to_sec()
        
        # Start control loop
        control_rate = rospy.Rate(self.control_frequency)
        
        while self.test_running and (rospy.Time.now().to_sec() - self.start_time < self.test_duration):
            # Generate control commands
            commands = self.generate_test_commands()
            
            # Publish to both simulators
            self.publish_commands_to_both(commands)
            
            # Store command for analysis
            with self.lock:
                self.command_history.append({
                    'timestamp': rospy.Time.now().to_sec(),
                    'commands': commands
                })
            
            control_rate.sleep()
        
        # End test and generate results
        self.end_test()

    def generate_test_commands(self):
        """
        Generate test commands for validation
        """
        # Example: Sinusoidal movement for testing
        t = rospy.Time.now().to_sec() - self.start_time
        
        commands = JointState()
        commands.header.stamp = rospy.Time.now()
        commands.name = ['left_hip_joint', 'right_hip_joint', 'left_knee_joint', 'right_knee_joint']
        
        # Generate sinusoidal commands
        amplitude = 0.5
        frequency = 0.5
        
        positions = [
            amplitude * np.sin(2 * np.pi * frequency * t),     # left_hip
            amplitude * np.sin(2 * np.pi * frequency * t),     # right_hip
            amplitude * np.sin(2 * np.pi * frequency * t + np.pi),  # left_knee (opposite phase)
            amplitude * np.sin(2 * np.pi * frequency * t + np.pi)   # right_knee (opposite phase)
        ]
        
        commands.position = positions
        commands.velocity = [0.0] * len(positions)
        commands.effort = [0.0] * len(positions)
        
        return commands

    def publish_commands_to_both(self, commands):
        """
        Publish the same commands to both simulators
        """
        # Publish to Gazebo
        self.gazebo_cmd_pub.publish(commands)
        
        # Publish to Unity (might need format conversion)
        unity_commands = self.convert_to_unity_format(commands)
        self.unity_cmd_pub.publish(unity_commands)

    def convert_to_unity_format(self, gazebo_commands):
        """
        Convert Gazebo JointState to Unity command format
        """
        # This is a simplified conversion; actual format depends on Unity implementation
        unity_commands = JointState()
        unity_commands.header = gazebo_commands.header
        unity_commands.name = gazebo_commands.name
        unity_commands.position = gazebo_commands.position
        unity_commands.velocity = gazebo_commands.velocity
        unity_commands.effort = gazebo_commands.effort
        
        return unity_commands

    def end_test(self):
        """
        End the validation test and generate results
        """
        rospy.loginfo("Ending control validation test")
        self.test_running = False
        
        # Analyze collected data
        results = self.analyze_validation_results()
        
        # Publish results
        result_msg = Float64MultiArray()
        result_msg.data = results
        self.validation_result_pub.publish(result_msg)
        
        rospy.loginfo(f"Validation results: {results}")

    def analyze_validation_results(self):
        """
        Analyze collected data and generate validation metrics
        """
        with self.lock:
            gazebo_data = self.state_history['gazebo']
            unity_data = self.state_history['unity']
        
        # Calculate validation metrics
        metrics = {
            'position_difference_mean': 0.0,
            'position_difference_std': 0.0,
            'execution_time_similarity': 0.0,
            'stability_ratio': 0.0
        }
        
        # Example metric: Compare position trajectories
        if len(gazebo_data) > 0 and len(unity_data) > 0:
            # Calculate differences between Unity and Gazebo
            position_differences = []
            
            # This is simplified - you'd want proper time alignment
            min_len = min(len(gazebo_data), len(unity_data))
            
            for i in range(min_len):
                gazebo_pos = gazebo_data[i]['states']
                unity_pos = unity_data[i]['states']
                
                # Compare key links (e.g., torso position)
                for link_name in gazebo_pos:
                    if link_name in unity_pos:
                        gz_pos = gazebo_pos[link_name]['position']
                        un_pos = unity_pos[link_name]['position']
                        
                        diff = np.sqrt((gz_pos.x - un_pos.x)**2 + 
                                     (gz_pos.y - un_pos.y)**2 + 
                                     (gz_pos.z - un_pos.z)**2)
                        position_differences.append(diff)
            
            if position_differences:
                metrics['position_difference_mean'] = np.mean(position_differences)
                metrics['position_difference_std'] = np.std(position_differences)
        
        # Return results as a list
        result_list = [
            metrics['position_difference_mean'],
            metrics['position_difference_std'],
            metrics['execution_time_similarity'],
            metrics['stability_ratio']
        ]
        
        return result_list

    def start_validation_test(self):
        """
        Start the validation test in a separate thread
        """
        validation_thread = threading.Thread(target=self.run_control_validation)
        validation_thread.daemon = True
        validation_thread.start()
        return validation_thread

def main():
    workflow = ControlValidationWorkflow()
    
    # Start a validation test after a delay
    rospy.sleep(2.0)  # Allow subscribers to connect
    workflow.start_validation_test()
    
    try:
        rospy.spin()
    except KeyboardInterrupt:
        rospy.loginfo("Shutting down control validation workflow")

if __name__ == '__main__':
    main()
```

### 3. Real-Time Performance Comparison

Comparing real-time performance between the two simulation environments:

```csharp
// PerformanceComparison.cs
using UnityEngine;
using System.Collections.Generic;
using System.Diagnostics;
using Unity.Robotics.ROSTCPConnector;
using RosMessageTypes.Std;

public class PerformanceComparison : MonoBehaviour
{
    [Header("Performance Configuration")]
    public int numRobots = 1;
    public float testDuration = 60f;
    public float syncInterval = 1f;
    
    [Header("Performance Metrics")]
    public TextMeshProUGUI performanceText;  // Display for Unity UI
    public float frameRateTarget = 60f;
    
    [Header("ROS Communication")]
    public string performanceTopic = "/sim_performance/metrics";
    
    private ROSConnection ros;
    private Stopwatch stopwatch;
    private List<float> unityFrameRates = new List<float>();
    private List<float> gazeboControlRates = new List<float>();
    
    private float lastSyncTime;
    private float testStartTime;
    private bool testRunning = false;

    void Start()
    {
        ros = ROSConnection.GetOrCreateInstance();
        ros.RegisterPublisher<std_msgs.Float32MultiArrayMsg>(performanceTopic);
        
        stopwatch = new Stopwatch();
        
        // Start performance test
        StartPerformanceTest();
    }

    void Update()
    {
        if (testRunning)
        {
            // Calculate frame rate
            float currentFrameRate = 1.0f / Time.unscaledDeltaTime;
            unityFrameRates.Add(currentFrameRate);
            
            // Send metrics periodically
            if (Time.time - lastSyncTime >= syncInterval)
            {
                SendPerformanceMetrics();
                lastSyncTime = Time.time;
            }
            
            // End test when duration is reached
            if (Time.time - testStartTime >= testDuration)
            {
                EndPerformanceTest();
            }
        }
    }

    public void StartPerformanceTest()
    {
        testRunning = true;
        testStartTime = Time.time;
        lastSyncTime = Time.time;
        
        stopwatch.Start();
        
        Debug.Log($"Starting performance test with {numRobots} robots for {testDuration}s");
    }

    void SendPerformanceMetrics()
    {
        if (!testRunning) return;
        
        // Calculate current metrics
        float avgFrameRate = unityFrameRates.Count > 0 ? 
            unityFrameRates.ToArray().Average() : 0;
        
        float memoryUsage = GetMemoryUsageMB();
        float cpuUsage = GetCPUUsagePercent();
        
        // Create ROS message
        var perfMsg = new std_msgs.Float32MultiArrayMsg();
        perfMsg.data = new float[] {
            avgFrameRate,           // Average frame rate
            memoryUsage,            // Memory usage (MB)
            cpuUsage,               // CPU usage (%)
            Time.realtimeSinceStartup, // Timestamp
            testStartTime           // Test start time
        };
        
        ros.Send(performanceTopic, perfMsg);
        
        // Update UI if available
        if (performanceText != null)
        {
            performanceText.text = 
                $"Avg Frame Rate: {avgFrameRate:F2}\n" +
                $"Memory Usage: {memoryUsage:F1}MB\n" +
                $"CPU Usage: {cpuUsage:F1}%\n" +
                $"Simulated Robots: {numRobots}";
        }
    }

    void EndPerformanceTest()
    {
        testRunning = false;
        stopwatch.Stop();
        
        // Calculate final metrics
        float avgFrameRate = unityFrameRates.Count > 0 ? 
            unityFrameRates.ToArray().Average() : 0;
        
        float peakFrameRate = unityFrameRates.Count > 0 ? 
            unityFrameRates.ToArray().Max() : 0;
        
        float minFrameRate = unityFrameRates.Count > 0 ? 
            unityFrameRates.ToArray().Min() : 0;
        
        // Log results
        Debug.Log($"=== PERFORMANCE TEST COMPLETE ===");
        Debug.Log($"Test Duration: {testDuration}s");
        Debug.Log($"Number of Robots: {numRobots}");
        Debug.Log($"Average Frame Rate: {avgFrameRate:F2} fps");
        Debug.Log($"Peak Frame Rate: {peakFrameRate:F2} fps");
        Debug.Log($"Minimum Frame Rate: {minFrameRate:F2} fps");
        Debug.Log($"Target Frame Rate: {frameRateTarget} fps");
        Debug.Log($"Frame Rate Achievement: {(avgFrameRate / frameRateTarget * 100):F1}%");
        Debug.Log($"===========================");
        
        // Send final performance summary
        SendFinalPerformanceSummary(avgFrameRate, peakFrameRate, minFrameRate);
    }

    void SendFinalPerformanceSummary(float avgFrame, float peakFrame, float minFrame)
    {
        var summaryMsg = new std_msgs.Float32MultiArrayMsg();
        summaryMsg.data = new float[] {
            avgFrame,   // Average frame rate
            peakFrame,  // Peak frame rate  
            minFrame,   // Minimum frame rate
            frameRateTarget, // Target frame rate
            (avgFrame / frameRateTarget), // Achievement ratio
            numRobots   // Number of robots
        };
        
        ros.Send($"{performanceTopic}/summary", summaryMsg);
    }

    float GetMemoryUsageMB()
    {
        #if UNITY_EDITOR || DEVELOPMENT_BUILD
            return Profiler.usedMemoryLong / (1024.0f * 1024.0f);
        #else
            // For release builds, use system memory info (Unity 2021.2+)
            return System.GC.GetTotalMemory(false) / (1024.0f * 1024.0f);
        #endif
    }

    float GetCPUUsagePercent()
    {
        // CPU usage calculation varies by platform
        // This is a simplified estimation
        return (1.0f - (Time.deltaTime / (1.0f / frameRateTarget))) * 100.0f;
    }
}
```

## Troubleshooting Common Issues

### 1. Synchronization Problems

```csharp
// SynchronizationDiagnoser.cs
using UnityEngine;
using System.Collections.Generic;

public class SynchronizationDiagnoser : MonoBehaviour
{
    [Header("Synchronization Diagnostics")]
    public float syncTolerance = 0.1f;  // seconds
    public float maxLatency = 1.0f;     // seconds
    public float warningThreshold = 0.5f; // seconds
    
    [Header("Debug Visualization")]
    public LineRenderer syncDebugLine;
    public TextMeshProUGUI syncStatusText;
    
    [Header("Synchronization Sources")]
    public Transform gazeboReference;  // Position from Gazebo
    public Transform unityReference;   // Position from Unity
    
    private Queue<float> latencyHistory = new Queue<float>();
    private const int MAX_LATENCY_HISTORY = 100;
    
    void Update()
    {
        CheckSynchronization();
        UpdateDebugVisualization();
    }
    
    void CheckSynchronization()
    {
        if (gazeboReference == null || unityReference == null)
            return;
            
        float distance = Vector3.Distance(gazeboReference.position, unityReference.position);
        float latency = Time.time - GetLastSyncTime(); // Placeholder function
        
        // Add to history
        latencyHistory.Enqueue(latency);
        if (latencyHistory.Count > MAX_LATENCY_HISTORY)
            latencyHistory.Dequeue();
        
        // Check for issues
        if (distance > syncTolerance)
        {
            Debug.LogWarning($"Desynchronization detected: {distance:F3}m");
        }
        
        if (latency > warningThreshold)
        {
            Debug.LogWarning($"High latency detected: {latency:F3}s");
        }
    }
    
    void UpdateDebugVisualization()
    {
        if (gazeboReference == null || unityReference == null)
            return;
            
        if (syncStatusText != null)
        {
            float distance = Vector3.Distance(gazeboReference.position, unityReference.position);
            float avgLatency = GetAverageLatency();
            
            syncStatusText.text = 
                $"Sync Distance: {distance:F3}m\n" +
                $"Latency: {avgLatency:F3}s\n" +
                $"State: {(distance > syncTolerance ? "UNSYNCED" : "SYNCHRONIZED")}";
        }
        
        if (syncDebugLine != null)
        {
            syncDebugLine.positionCount = 2;
            syncDebugLine.SetPosition(0, gazeboReference.position);
            syncDebugLine.SetPosition(1, unityReference.position);
            syncDebugLine.startColor = distance > syncTolerance ? Color.red : Color.green;
            syncDebugLine.endColor = distance > syncTolerance ? Color.red : Color.green;
        }
    }
    
    float GetLastSyncTime()
    {
        // This would be connected to actual sync timing system
        return Time.time; // Placeholder
    }
    
    float GetAverageLatency()
    {
        if (latencyHistory.Count == 0) return 0;
        
        float sum = 0;
        foreach (var latency in latencyHistory)
        {
            sum += latency;
        }
        return sum / latencyHistory.Count;
    }
}
```

### 2. Network Performance Issues

Here's a diagnostic tool for network performance:

```python
# network_diagnostic.py
import rospy
import time
import threading
from std_msgs.msg import Float64, Header
from sensor_msgs.msg import JointState
import statistics

class NetworkDiagnostic:
    """
    Diagnostic tools for networking in hybrid simulation
    """
    def __init__(self):
        rospy.init_node('network_diagnostic')
        
        self.latency_history = []
        self.throughput_history = []
        self.packet_loss_history = []
        
        # Publishers for diagnostics
        self.latency_pub = rospy.Publisher('/diagnostics/network_latency', Float64, queue_size=10)
        self.throughput_pub = rospy.Publisher('/diagnostics/network_throughput', Float64, queue_size=10)
        
        # Start diagnostic loop
        self.diagnostics_thread = threading.Thread(target=self.diagnostics_loop)
        self.diagnostics_thread.daemon = True
        self.running = True
        self.diagnostics_thread.start()
        
        rospy.loginfo("Network diagnostic initialized")

    def ping_echo(self, data):
        """
        Echo callback for measuring round-trip time
        """
        # Process echo - would measure time differential
        pass

    def diagnostics_loop(self):
        """
        Main diagnostics loop
        """
        rate = rospy.Rate(1)  # Once per second
        
        while not rospy.is_shutdown() and self.running:
            # Calculate statistics
            if self.latency_history:
                avg_latency = statistics.mean(self.latency_history[-10:])  # Last 10 samples
                self.latency_pub.publish(Float64(avg_latency))
                
                if avg_latency > 0.1:  # 100ms threshold
                    rospy.logwarn(f"High network latency: {avg_latency:.3f}s")
            
            if self.throughput_history:
                avg_throughput = statistics.mean(self.throughput_history[-5:])  # Last 5 samples
                self.throughput_pub.publish(Float64(avg_throughput))
                
                if avg_throughput < 1000000:  # 1 MB/s threshold
                    rospy.logwarn(f"Low network throughput: {avg_throughput:.0f} bytes/s")
            
            rate.sleep()

def main():
    diagnostic = NetworkDiagnostic()
    
    try:
        rospy.spin()
    except KeyboardInterrupt:
        rospy.loginfo("Shutting down network diagnostic")

if __name__ == '__main__':
    main()
```

## Performance Optimization for Hybrid Systems

### 1. Adaptive Synchronization

```csharp
// AdaptiveSynchronization.cs
using UnityEngine;
using System.Collections;

public class AdaptiveSynchronization : MonoBehaviour
{
    [Header("Adaptive Sync Configuration")]
    public float baseSyncRate = 60f;
    public float maxSyncRate = 120f;
    public float minSyncRate = 10f;
    public float performanceThreshold = 0.8f;  // 80% target performance
    
    [Header("Performance Monitoring")]
    public float frameRateTarget = 60f;
    public float syncRateAdjustmentStep = 5f;
    
    private float currentSyncRate;
    private float lastSyncTime;
    private float performanceRatio;
    
    void Start()
    {
        currentSyncRate = baseSyncRate;
        lastSyncTime = Time.time;
    }

    void Update()
    {
        // Calculate performance ratio
        float currentFrameRate = 1.0f / Time.unscaledDeltaTime;
        performanceRatio = currentFrameRate / frameRateTarget;
        
        // Adjust sync rate based on performance
        AdjustSyncRate();
        
        // Synchronize if time has elapsed
        if (Time.time - lastSyncTime >= (1.0f / currentSyncRate))
        {
            PerformSynchronization();
            lastSyncTime = Time.time;
        }
    }

    void AdjustSyncRate()
    {
        if (performanceRatio > performanceThreshold)
        {
            // Performance is good, can increase sync rate
            currentSyncRate = Mathf.Min(maxSyncRate, currentSyncRate + syncRateAdjustmentStep * Time.deltaTime);
        }
        else
        {
            // Performance is poor, decrease sync rate
            currentSyncRate = Mathf.Max(minSyncRate, currentSyncRate - syncRateAdjustmentStep * Time.deltaTime);
        }
        
        // Ensure sync rate doesn't exceed safe limits
        currentSyncRate = Mathf.Clamp(currentSyncRate, minSyncRate, maxSyncRate);
    }

    void PerformSynchronization()
    {
        // Call the actual synchronization method
        // This would typically involve sending/receiving data with Gazebo
        SynchronizeWithGazebo();
    }

    void SynchronizeWithGazebo()
    {
        // Implementation would go here
        // For example, sending current state to Gazebo
        // and receiving updated state from Gazebo
    }
}
```

## Summary

The hybrid simulation workflow combining Unity and Gazebo provides a powerful framework for humanoid robot development:

1. **Architecture**: Understanding the synchronization layer that connects both systems
2. **State Synchronization**: Implementing bidirectional state exchange with proper timing
3. **Application Workflows**: Creating specialized workflows for perception training, control validation, and performance testing
4. **Troubleshooting**: Identifying and resolving common synchronization and network issues
5. **Optimization**: Using adaptive techniques to maintain performance across both systems

The key benefits of this hybrid approach are:
- Leverage Unity's superior visual quality for rendering and interaction
- Use Gazebo's accurate physics and sensor simulation for reliable testing
- Create training data that combines high-quality visuals with physics accuracy
- Validate control algorithms in both simulation environments
- Maintain flexibility to emphasize the strengths of each tool as needed

The success of hybrid simulation workflows depends heavily on robust synchronization, efficient network communication, and proper error handling. With careful implementation, these systems can provide the best of both worlds for humanoid robot development and testing.

In the next section, we'll explore specific use cases and examples of hybrid simulation for different humanoid robot applications.
