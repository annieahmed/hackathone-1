---
title: ROS Integration in Unity for Humanoid Robots
sidebar_position: 15
---

# ROS Integration in Unity for Humanoid Robots

## Learning Objectives

By the end of this section, you will be able to:

- Set up Unity for communication with ROS systems via TCP
- Publish and subscribe to ROS topics from Unity
- Exchange sensor data between Unity and ROS nodes
- Control humanoid robots from Unity through ROS interfaces
- Implement bidirectional communication between Unity simulation and ROS ecosystem
- Create hybrid simulation workflows combining Unity's visuals with ROS tools

## Unity-ROS Communication Overview

Unity and ROS communicate primarily through TCP/IP connections using the ROS TCP Connector. This allows Unity to:

- Publish sensor data (LiDAR, IMU, camera feeds) to ROS topics
- Subscribe to joint commands, navigation goals, and other ROS messages
- Maintain real-time communication for closed-loop control systems
- Create hybrid workflows where Unity handles visualization while ROS handles control

The architecture follows this pattern:
```
Unity (Visuals, Physics) 
      ↓ (TCP/IP)
ROS Network (Control, Algorithms)
```

## Setting Up Unity for ROS Integration

### Installing ROS TCP Connector

The Unity Robotics project provides the ROS TCP Connector package:

1. **Install through Unity Package Manager**:
   - Go to Window → Package Manager
   - Click "+" → Add package from git URL
   - Add: https://github.com/Unity-Technologies/ROS-TCP-Connector.git

2. **Alternative Installation**:
   - Download from Unity Asset Store
   - Import into your Unity project

### Basic ROS Connection Setup

```csharp
using UnityEngine;
using Unity.Robotics.ROSTCPConnector;
using RosMessageTypes.Sensor;
using RosMessageTypes.Geometry;

public class HumanoidRosBridge : MonoBehaviour
{
    public ROSConnection rosConnection;
    
    [Header("Topic Names")]
    public string jointStateTopic = "/joint_states";
    public string cmdVelTopic = "/cmd_vel";
    public string imuTopic = "/imu/data";
    
    [Header("Humanoid Configuration")]
    public string[] jointNames;
    public ArticulationBody[] jointBodies;
    public Transform imuTransform;  // Where IMU is located on robot

    // Initialize connection
    void Start()
    {
        // Get or create ROS connection instance
        rosConnection = ROSConnection.GetOrCreateInstance();
        rosConnection.Connect("127.0.0.1", 10000); // Default port

        // Register publishers and subscribers
        rosConnection.RegisterPublisher<sensor_msgs.JointStateMsg>(jointStateTopic);
        rosConnection.RegisterPublisher<sensor_msgs.ImuMsg>(imuTopic);
        rosConnection.Subscribe<sensor_msgs.JointStateMsg>(jointStateTopic, JointCommandCallback);
        rosConnection.Subscribe<geometry_msgs.TwistMsg>(cmdVelTopic, CmdVelCallback);
        
        // Initialize joint names if not provided
        if (jointNames.Length == 0)
        {
            InitializeJointNames();
        }
    }

    void InitializeJointNames()
    {
        jointNames = new string[jointBodies.Length];
        for (int i = 0; i < jointBodies.Length; i++)
        {
            jointNames[i] = jointBodies[i].name;
        }
    }

    // Main update loop to publish sensor data
    void Update()
    {
        PublishJointStates();
        PublishImuData();
    }

    void PublishJointStates()
    {
        // Create and populate joint state message
        var jointState = new sensor_msgs.JointStateMsg();
        jointState.header = new std_msgs.HeaderMsg();
        jointState.header.stamp = new builtin_interfaces.TimeMsg();
        jointState.header.frame_id = "humanoid_base";
        
        jointState.name = jointNames;
        
        // Get current joint positions, velocities, and efforts
        var positions = new double[jointBodies.Length];
        var velocities = new double[jointBodies.Length];
        var efforts = new double[jointBodies.Length];
        
        for (int i = 0; i < jointBodies.Length; i++)
        {
            if (jointBodies[i] != null)
            {
                positions[i] = jointBodies[i].jointPosition[0];  // Assuming single DOF joints
                velocities[i] = jointBodies[i].jointVelocity[0];
                efforts[i] = jointBodies[i].jointForce[0];  // This might need adjustment
            }
        }
        
        jointState.position = positions;
        jointState.velocity = velocities;
        jointState.effort = efforts;
        
        // Publish the message
        rosConnection.Send(jointStateTopic, jointState);
    }

    void PublishImuData()
    {
        var imuMsg = new sensor_msgs.ImuMsg();
        imuMsg.header = new std_msgs.HeaderMsg();
        imuMsg.header.stamp = new builtin_interfaces.TimeMsg();
        imuMsg.header.frame_id = "imu_link";

        // Set orientation from Unity's rotation (convert to ROS coordinate system)
        var rotation = imuTransform.rotation;
        imuMsg.orientation.x = rotation.x;
        imuMsg.orientation.y = rotation.y;
        imuMsg.orientation.z = rotation.z;
        imuMsg.orientation.w = rotation.w;

        // Set angular velocity (in radians/sec)
        var angularVelocity = imuTransform.GetComponent<Rigidbody>()?.angularVelocity ?? Vector3.zero;
        imuMsg.angular_velocity.x = angularVelocity.x;
        imuMsg.angular_velocity.y = angularVelocity.y;
        imuMsg.angular_velocity.z = angularVelocity.z;

        // Set linear acceleration (in m/s²)
        var linearAcceleration = imuTransform.GetComponent<Rigidbody>()?.velocity ?? Vector3.zero;
        // In a simulation, we might need to derive this differently
        imuMsg.linear_acceleration.x = Physics.gravity.x;
        imuMsg.linear_acceleration.y = Physics.gravity.y;
        imuMsg.linear_acceleration.z = Physics.gravity.z;

        rosConnection.Send(imuTopic, imuMsg);
    }

    // Handle incoming joint commands from ROS
    void JointCommandCallback(JointStateMsg jointState)
    {
        // Process joint commands received from ROS
        for (int i = 0; i < jointState.name.Length; i++)
        {
            string jointName = jointState.name[i];
            if (i < jointState.position.Length)
            {
                double targetPos = jointState.position[i];
                
                // Find the corresponding joint body
                for (int j = 0; j < jointNames.Length; j++)
                {
                    if (jointNames[j] == jointName)
                    {
                        MoveJointToTarget(jointBodies[j], (float)targetPos);
                        break;
                    }
                }
            }
        }
    }

    // Handle incoming velocity commands
    void CmdVelCallback(geometry_msgs.TwistMsg twist)
    {
        // Process velocity commands (for base movement)
        // In a humanoid, this might control walking direction
        float linearX = (float)twist.linear.x;
        float angularZ = (float)twist.angular.z;
        
        // Pass to humanoid controller
        // humanoidController.SetBaseVelocity(linearX, angularZ);
    }

    // Helper function to move joint to target position
    void MoveJointToTarget(ArticulationBody joint, float targetPosition)
    {
        if (joint == null) return;

        // Set target position through joint drive
        var drive = joint.xDrive;
        drive.target = targetPosition;
        joint.xDrive = drive;
    }
}
```

## Advanced ROS Integration Patterns

### 1. Service Calls from Unity

In addition to topics, Unity can make service calls:

```csharp
using System.Collections;
using Unity.Robotics.ROSTCPConnector.ROSLib;
using RosMessageTypes.Std;

public class UnityServiceClient : MonoBehaviour
{
    public ROSConnection rosConnection;

    // Example: Calling a service to get robot configuration
    public void GetRobotConfiguration()
    {
        var request = new std_srvs.SetBoolRequest();
        request.data = true;

        rosConnection.CallService<std_srvs.SetBoolRequest, std_srvs.SetBoolResponse>(
            "/get_robot_config", 
            request, 
            OnConfigResponse, 
            OnConfigError
        );
    }

    void OnConfigResponse(std_srvs.SetBoolResponse response)
    {
        Debug.Log($"Configuration response: {response.success}, {response.message}");
        
        // Process response data here
    }

    void OnConfigError(string error)
    {
        Debug.LogError($"Service call failed: {error}");
    }
}
```

### 2. Action Server Integration

For long-running operations, Unity can work with ROS actions:

```csharp
using Unity.Robotics.Actions;

public class UnityActionServer : MonoBehaviour
{
    [Header("Action Configuration")]
    public string actionName = "/humanoid_move_to_goal";
    public float goalTimeout = 10.0f;

    ActionServer<MoveBaseAction, MoveBaseActionGoal, MoveBaseActionResult> actionServer;

    void Start()
    {
        rosConnection = ROSConnection.GetOrCreateInstance();
        
        // Create action server
        actionServer = new ActionServer<MoveBaseAction, MoveBaseActionGoal, MoveBaseActionResult>(
            rosConnection, 
            actionName, 
            OnGoalReceived, 
            OnGoalCanceled, 
            OnGoalPreempted
        );
    }

    void OnGoalReceived(MoveBaseActionGoal goal)
    {
        Debug.Log($"Received goal: {goal.goal.target_pose}");
        
        // Process goal in separate coroutine
        StartCoroutine(ExecuteGoal(goal));
    }

    void OnGoalCanceled()
    {
        Debug.Log("Goal was canceled");
    }

    void OnGoalPreempted()
    {
        Debug.Log("Goal was preempted");
    }

    IEnumerator ExecuteGoal(MoveBaseActionGoal goal)
    {
        actionServer.StartTrackingGoal();
        
        // Simulate executing the goal
        float startTime = Time.time;
        
        while (Time.time - startTime < goalTimeout)
        {
            // Check if goal is still active
            if (!actionServer.IsActive())
            {
                yield break;
            }
            
            // Calculate distance to goal
            Vector3 goalPos = new Vector3(
                (float)goal.goal.target_pose.pose.position.x,
                (float)goal.goal.target_pose.pose.position.y,
                (float)goal.goal.target_pose.pose.position.z
            );
            
            Vector3 currentPos = transform.position;
            float distance = Vector3.Distance(currentPos, goalPos);
            
            if (distance < 0.2f) // Close enough to goal
            {
                // Complete successfully
                var result = new MoveBaseActionResult();
                result.result = new actionlib_msgs.GoalStatus() { status = 3 }; // SUCCEEDED
                
                actionServer.Succeed(result);
                yield break;
            }
            
            // Publish feedback
            var feedback = new MoveBaseActionFeedback();
            feedback.feedback = new move_base_msgs.MoveBaseActionFeedback()
            {
                // Set feedback fields
            };
            actionServer.PublishFeedback(feedback);
            
            yield return new WaitForSeconds(0.1f);
        }
        
        // Timeout - abort goal
        var timeoutResult = new MoveBaseActionResult();
        timeoutResult.result = new actionlib_msgs.GoalStatus() { status = 4 }; // ABORTED
        actionServer.Abort(timeoutResult);
    }
}
```

## Sensor Data Integration

### LiDAR Simulation with ROS Communication

```csharp
using System.Collections.Generic;
using UnityEngine;
using Unity.Robotics.ROSTCPConnector;
using RosMessageTypes.Sensor;

public class UnityLidarToROS : MonoBehaviour
{
    [Header("LiDAR Configuration")]
    public int horizontalRays = 360;
    public int verticalRays = 16;
    public float maxRange = 30f;
    public float minRange = 0.1f;
    public float scanFrequency = 10f; // Hz
    public string lidarTopic = "/humanoid/lidar_scan";
    
    [Header("LiDAR Mount")]
    public Transform lidarMount;
    
    private ROSConnection ros;
    private float scanTimer;
    private float scanInterval;
    
    // LiDAR parameters
    private float[] ranges;

    void Start()
    {
        ros = ROSConnection.GetOrCreateInstance();
        ros.RegisterPublisher<LaserScanMsg>(lidarTopic);
        
        scanInterval = 1f / scanFrequency;
        ranges = new float[horizontalRays * verticalRays];
    }

    void Update()
    {
        scanTimer += Time.deltaTime;
        if (scanTimer >= scanInterval)
        {
            ScanEnvironment();
            PublishLaserScan();
            scanTimer = 0f;
        }
    }

    void ScanEnvironment()
    {
        for (int v = 0; v < verticalRays; v++)
        {
            float vAngle = (v - verticalRays/2) * (Mathf.PI / 180); // Assume 1 degree vertical separation

            for (int h = 0; h < horizontalRays; h++)
            {
                float hAngle = h * (2 * Mathf.PI) / horizontalRays;

                Vector3 direction = new Vector3(
                    Mathf.Cos(vAngle) * Mathf.Cos(hAngle),
                    Mathf.Sin(vAngle),
                    Mathf.Cos(vAngle) * Mathf.Sin(hAngle)
                );

                direction = lidarMount.TransformDirection(direction);

                if (Physics.Raycast(lidarMount.position, direction, out RaycastHit hit, maxRange))
                {
                    ranges[v * horizontalRays + h] = hit.distance;
                }
                else
                {
                    ranges[v * horizontalRays + h] = float.PositiveInfinity; // Or maxRange
                }
            }
        }
    }

    void PublishLaserScan()
    {
        var laserScan = new LaserScanMsg();
        laserScan.header = new std_msgs.HeaderMsg();
        laserScan.header.stamp = new builtin_interfaces.TimeMsg();
        laserScan.header.frame_id = "lidar_link";

        // Set scan parameters
        laserScan.angle_min = -Mathf.PI;
        laserScan.angle_max = Mathf.PI;
        laserScan.angle_increment = (2 * Mathf.PI) / horizontalRays;
        laserScan.time_increment = 0.0f; // For simplicity
        laserScan.scan_time = scanInterval;
        laserScan.range_min = minRange;
        laserScan.range_max = maxRange;

        // Convert ranges to ROS format
        laserScan.ranges = new float[ranges.Length];
        for (int i = 0; i < ranges.Length; i++)
        {
            laserScan.ranges[i] = ranges[i] == float.PositiveInfinity ? maxRange : ranges[i];
        }

        ros.Send(lidarTopic, laserScan);
    }
}
```

### Camera Feed Integration

```csharp
using UnityEngine;
using Unity.Robotics.ROSTCPConnector;
using RosMessageTypes.Sensor;

public class UnityCameraToROS : MonoBehaviour
{
    [Header("Camera Configuration")]
    public string cameraTopic = "/humanoid/camera/image_raw";
    public int width = 640;
    public int height = 480;
    public float updateFrequency = 30f; // Hz
    
    [Header("Camera Settings")]
    public Camera unityCamera;
    private RenderTexture renderTexture;
    private Texture2D tempTexture;
    private ROSConnection ros;
    private float updateTimer;
    private float updateInterval;

    void Start()
    {
        if (unityCamera == null)
            unityCamera = GetComponent<Camera>();

        ros = ROSConnection.GetOrCreateInstance();
        ros.RegisterPublisher<ImageMsg>(cameraTopic);
        
        updateInterval = 1f / updateFrequency;
        
        // Create render texture
        renderTexture = new RenderTexture(width, height, 24);
        unityCamera.targetTexture = renderTexture;
        
        // Create temporary texture for reading pixels
        tempTexture = new Texture2D(width, height, TextureFormat.RGB24, false);
    }

    void Update()
    {
        updateTimer += Time.deltaTime;
        if (updateTimer >= updateInterval)
        {
            CaptureAndSendImage();
            updateTimer = 0f;
        }
    }

    void CaptureAndSendImage()
    {
        // Read pixels from render texture
        RenderTexture.active = renderTexture;
        tempTexture.ReadPixels(new Rect(0, 0, width, height), 0, 0);
        tempTexture.Apply();
        RenderTexture.active = null;

        // Convert to bytes
        byte[] imageData = tempTexture.EncodeToJPG();

        // Create ROS image message
        var imageMsg = new ImageMsg();
        imageMsg.header = new std_msgs.HeaderMsg();
        imageMsg.header.stamp = new builtin_interfaces.TimeMsg();
        imageMsg.header.frame_id = "camera_optical_frame";
        
        imageMsg.height = (uint)height;
        imageMsg.width = (uint)width;
        imageMsg.encoding = "rgb8"; // or "bgr8" depending on format
        imageMsg.is_bigendian = 0;
        imageMsg.step = (uint)(width * 3); // 3 bytes per pixel for RGB
        imageMsg.data = imageData;

        ros.Send(cameraTopic, imageMsg);
    }
}
```

## Hybrid Simulation Workflows

### 1. Unity for Visualization, Gazebo for Physics

The best approach often involves using both Unity and Gazebo together:

```mermaid
graph LR
    A[Unity - Visuals & UI] -->|State Sync| B[Gazebo - Physics & Sensors]
    B -->|Control Commands| C[ROS Nodes - Control]
    C -->|Sensor Data| D[Perception Nodes]
    D -->|Processed Data| A
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
    style C fill:#e8f5e8
    style D fill:#fff3e0
```

### 2. Bidirectional State Synchronization

```csharp
using UnityEngine;
using Unity.Robotics.ROSTCPConnector;
using RosMessageTypes.Nav;
using RosMessageTypes.Geometry;

public class PhysicsStateSync : MonoBehaviour
{
    [Header("Synchronization")]
    public string physicsStateTopic = "/unity/physics_sync";
    public string controlTopic = "/gazebo/command";
    public float syncFrequency = 60f; // Hz
    
    [Header("Robot Parts")]
    public Transform[] robotParts;
    public string[] partNames;
    
    private ROSConnection ros;
    private float syncTimer;
    private float syncInterval;

    void Start()
    {
        ros = ROSConnection.GetOrCreateInstance();
        ros.RegisterPublisher<OdomMsg>(physicsStateTopic);
        ros.Subscribe<OdomMsg>(controlTopic, ControlCallback);
        
        syncInterval = 1f / syncFrequency;
    }

    void Update()
    {
        syncTimer += Time.deltaTime;
        if (syncTimer >= syncInterval)
        {
            PublishPhysicsState();
            syncTimer = 0f;
        }
    }

    void PublishPhysicsState()
    {
        var odom = new OdomMsg();
        odom.header = new std_msgs.HeaderMsg();
        odom.header.stamp = new builtin_interfaces.TimeMsg();
        odom.header.frame_id = "world";
        odom.child_frame_id = "robot_base";

        // Set position and orientation
        odom.pose.pose.position.x = transform.position.x;
        odom.pose.pose.position.y = transform.position.y;
        odom.pose.pose.position.z = transform.position.z;
        
        odom.pose.pose.orientation.x = transform.rotation.x;
        odom.pose.pose.orientation.y = transform.rotation.y;
        odom.pose.pose.orientation.z = transform.rotation.z;
        odom.pose.pose.orientation.w = transform.rotation.w;

        // Set velocities
        odom.twist.twist.linear.x = GetComponent<Rigidbody>().velocity.x;
        odom.twist.twist.linear.y = GetComponent<Rigidbody>().velocity.y;
        odom.twist.twist.linear.z = GetComponent<Rigidbody>().velocity.z;

        ros.Send(physicsStateTopic, odom);
    }

    void ControlCallback(OdomMsg controlState)
    {
        // Apply control commands to Unity physics
        var targetPos = new Vector3(
            (float)controlState.pose.pose.position.x,
            (float)controlState.pose.pose.position.y, 
            (float)controlState.pose.pose.position.z
        );
        
        var targetRot = new Quaternion(
            (float)controlState.pose.pose.orientation.x,
            (float)controlState.pose.pose.orientation.y,
            (float)controlState.pose.pose.orientation.z,
            (float)controlState.pose.pose.orientation.w
        );
        
        // Apply to robot parts
        ApplyControlToRobot(targetPos, targetRot);
    }

    void ApplyControlToRobot(Vector3 targetPos, Quaternion targetRot)
    {
        // Smooth interpolation or direct set depending on approach
        transform.position = Vector3.Lerp(transform.position, targetPos, Time.deltaTime * 5f);
        transform.rotation = Quaternion.Slerp(transform.rotation, targetRot, Time.deltaTime * 5f);
    }
}
```

## Debugging and Troubleshooting

### Common Integration Issues

```csharp
// Debugging helper class
public class RosIntegrationDebugger : MonoBehaviour
{
    public TextMeshProUGUI debugText; // Unity UI element for displaying debug info
    private string debugLog = "";
    private Queue<string> debugQueue = new Queue<string>();
    private const int MAX_LOG_LINES = 50;

    void OnEnable()
    {
        ROSConnection.rosSocket.OnConnected += OnConnected;
        ROSConnection.rosSocket.OnClosed += OnDisconnected;
        ROSConnection.rosSocket.OnError += OnError;
    }

    void OnDisable()
    {
        if (ROSConnection.rosSocket != null)
        {
            ROSConnection.rosSocket.OnConnected -= OnConnected;
            ROSConnection.rosSocket.OnClosed -= OnDisconnected;
            ROSConnection.rosSocket.OnError -= OnError;
        }
    }

    void OnConnected()
    {
        AddDebugLine("✓ Connected to ROS");
    }

    void OnDisconnected()
    {
        AddDebugLine("✗ Disconnected from ROS");
    }

    void OnError(string error)
    {
        AddDebugLine($"✗ ROS Error: {error}");
    }

    public void AddDebugLine(string line)
    {
        if (debugQueue.Count >= MAX_LOG_LINES)
        {
            debugQueue.Dequeue();
        }
        
        string timestamp = System.DateTime.Now.ToString("HH:mm:ss.fff");
        debugQueue.Enqueue($"[{timestamp}] {line}");
        
        // Update UI if available
        if (debugText != null)
        {
            debugText.text = string.Join("\n", debugQueue.ToArray());
        }
        
        Debug.Log(line);
    }

    // Method to test connection
    public void TestConnection()
    {
        var ros = ROSConnection.GetOrCreateInstance();
        if (ros != null && ros.IsConnected)
        {
            AddDebugLine("✓ ROS connection is active");
        }
        else
        {
            AddDebugLine("✗ ROS connection is not active");
        }
    }
}
```

### Performance Considerations

When integrating Unity with ROS, consider:

1. **Network Bandwidth**: Sensor data (especially cameras) can consume significant bandwidth
2. **Update Rates**: Balance frequency of updates with system capabilities
3. **Message Size**: Compress large messages when possible (e.g., image compression)
4. **Threading**: Handle ROS communication on separate threads if needed

## Advanced Topics

### 1. Multi-Robot Simulation

```csharp
using System.Collections.Generic;
using UnityEngine;

public class MultiRobotRosBridge : MonoBehaviour
{
    public List<GameObject> robotPrefabs;
    public Dictionary<string, HumanoidRosBridge> robotBridges;

    void Start()
    {
        robotBridges = new Dictionary<string, HumanoidRosBridge>();
        
        // Initialize each robot with unique identifiers
        for (int i = 0; i < robotPrefabs.Count; i++)
        {
            var robot = robotPrefabs[i];
            var bridge = robot.AddComponent<HumanoidRosBridge>();
            
            // Modify topic names to be robot-specific
            bridge.jointStateTopic = $"/robot_{i}/joint_states";
            bridge.cmdVelTopic = $"/robot_{i}/cmd_vel";
            
            robotBridges[$"robot_{i}"] = bridge;
        }
    }
}
```

### 2. Virtual Reality Teleoperation

```csharp
using UnityEngine;
using UnityEngine.XR;

public class VrTeleoperationBridge : MonoBehaviour
{
    public Transform vrHeadset;
    public Transform[] vrControllers;
    public HumanoidRosBridge rosBridge;

    void Update()
    {
        // Map VR inputs to ROS commands
        var headPose = vrHeadset.position;
        var headOrient = vrHeadset.rotation;
        
        // Send head pose to ROS for tracking
        // rosBridge.PublishHeadPose(headPose, headOrient);
        
        // Map controller inputs
        if (vrControllers[0] != null)  // Left controller
        {
            // rosBridge.PublishLeftHandPose(vrControllers[0].position, vrControllers[0].rotation);
        }
        
        if (vrControllers[1] != null)  // Right controller
        {
            // rosBridge.PublishRightHandPose(vrControllers[1].position, vrControllers[1].rotation);
        }
    }
}
```

## Summary

Unity-ROS integration opens up powerful possibilities for humanoid robot simulation:

1. **Hybrid Workflows**: Combine Unity's visualization capabilities with ROS's robotics tools
2. **Real-time Communication**: Maintain closed-loop control with real-time data exchange
3. **Flexible Architecture**: Adapt communication patterns to your specific use case
4. **Enhanced Visualization**: Leverage Unity's advanced rendering for better perception training
5. **User Interaction**: Enable VR and AR interfaces for intuitive robot control

The integration requires careful attention to:
- Network configuration and stability
- Message frequency and bandwidth considerations
- Coordinate system conversions
- Performance optimization for real-time operation

With proper setup, Unity can serve as a powerful visualization and interaction layer while ROS handles the complex robotics algorithms, creating an ideal environment for humanoid robot development and testing.

In the next section, we'll explore how to create complete simulation scenarios that integrate all aspects of Unity's capabilities for humanoid robot simulation.