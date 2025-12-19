---
title: Unity Physics Simulation for Humanoid Robots
sidebar_position: 14
---

# Unity Physics Simulation for Humanoid Robots

## Learning Objectives

By the end of this section, you will be able to:

- Configure Unity's PhysX engine for humanoid robot physics
- Implement articulated rigidbody systems for humanoid kinematics
- Set up collision detection and response for humanoid robots
- Configure physics properties for realistic humanoid movement
- Optimize physics simulation for real-time performance
- Troubleshoot common physics issues in humanoid simulation

## Understanding Unity's Physics System

Unity uses NVIDIA's PhysX physics engine, which is also used in many video games and virtual reality applications. For humanoid robots, PhysX offers:

- **Articulation Bodies**: Advanced joint systems for complex kinematic chains
- **Collision Detection**: Multiple algorithms with varying performance vs accuracy
- **Real-time Simulation**: Optimized for interactive applications
- **Custom Materials**: Fine-grained control over surface properties

For humanoid robots specifically, we need to consider:
- **Balance and Stability**: The robot must maintain center of mass over its support base
- **Multi-limb Coordination**: Arms and legs must move in coordination to maintain balance
- **Realistic Joint Constraints**: Joints must behave like their physical counterparts
- **Ground Contact**: Accurate foot-ground interaction is critical for walking

## Articulation Bodies for Humanoid Robots

Unity's ArticulationBody component is designed for connected rigid body systems, making it ideal for humanoid robot simulation:

### Basic Humanoid Skeleton Setup

```csharp
using UnityEngine;

public class HumanoidSkeleton : MonoBehaviour
{
    // Links
    public ArticulationBody torso;
    public ArticulationBody head;
    public ArticulationBody leftUpperArm;
    public ArticulationBody leftLowerArm;
    public ArticulationBody rightUpperArm;
    public ArticulationBody rightLowerArm;
    public ArticulationBody leftThigh;
    public ArticulationBody leftShin;
    public ArticulationBody leftFoot;
    public ArticulationBody rightThigh;
    public ArticulationBody rightShin;
    public ArticulationBody rightFoot;

    void Start()
    {
        ConfigurePhysics();
    }

    void ConfigurePhysics()
    {
        // Configure torso (root body)
        ConfigureRootBody(torso);
        
        // Configure head
        ConfigureJoint(head, ArticulationDofLock.Locked, ArticulationDofLock.Limited, ArticulationDofLock.Locked);
        ConfigureJointLimits(head, -0.5f, 0.5f, "Pitch"); // Neck pitch limited
        
        // Configure left arm
        ConfigureArmChain(leftUpperArm, leftLowerArm);
        
        // Configure right arm
        ConfigureArmChain(rightUpperArm, rightLowerArm);
        
        // Configure left leg
        ConfigureLegChain(leftThigh, leftShin, leftFoot);
        
        // Configure right leg
        ConfigureLegChain(rightThigh, rightShin, rightFoot);
    }

    void ConfigureRootBody(ArticulationBody body)
    {
        body.mass = 15.0f; // Approximate mass for torso
        body.linearDamping = 0.05f;
        body.angularDamping = 0.05f;
        
        // Set up joint drive for position control
        var drive = body.xDrive;
        drive.forceLimit = 1000;
        drive.positionSpring = 10000;
        drive.positionDamper = 100;
        body.xDrive = drive;
    }

    void ConfigureJoint(ArticulationBody body, ArticulationDofLock x, 
                       ArticulationDofLock y, ArticulationDofLock z)
    {
        var joint = body.jointAnchor;
        joint.linearXMotion = ArticulationXMotion.Locked;
        joint.linearYMotion = ArticulationXMotion.Locked;
        joint.linearZMotion = ArticulationXMotion.Locked;
        joint.swingYMotion = y;
        joint.swingZMotion = z;
        joint.twistMotion = x;
        body.jointAnchor = joint;
    }

    void ConfigureJointLimits(ArticulationBody body, float min, float max, string jointType)
    {
        var joint = body.jointAnchor;
        
        if (jointType == "Pitch")
        {
            joint.lowTwistLimit = new SoftJointLimit() { limit = min };
            joint.highTwistLimit = new SoftJointLimit() { limit = max };
        }
        else if (jointType == "Swing")
        {
            joint.swing1Limit = new SoftJointLimit() { limit = max };
            joint.swing2Limit = new SoftJointLimit() { limit = max };
        }
        
        body.jointAnchor = joint;
    }

    void ConfigureArmChain(ArticulationBody upper, ArticulationBody lower)
    {
        // Upper arm
        upper.mass = 2.0f;
        ConfigureJoint(upper, ArticulationDofLock.Limited, ArticulationDofLock.Limited, ArticulationDofLock.Limited);
        ConfigureJointLimits(upper, -1.57f, 1.57f, "Swing"); // Shoulder
        
        // Lower arm
        lower.mass = 1.5f;
        ConfigureJoint(lower, ArticulationDofLock.Limited, ArticulationDofLock.Locked, ArticulationDofLock.Locked);
        ConfigureJointLimits(lower, -2.0f, 0.0f, "Pitch"); // Elbow
    }

    void ConfigureLegChain(ArticulationBody thigh, ArticulationBody shin, ArticulationBody foot)
    {
        // Thigh
        thigh.mass = 5.0f;
        ConfigureJoint(thigh, ArticulationDofLock.Locked, ArticulationDofLock.Limited, ArticulationDofLock.Limited);
        ConfigureJointLimits(thigh, -1.57f, 1.57f, "Swing"); // Hip
        
        // Shin
        shin.mass = 3.0f;
        ConfigureJoint(shin, ArticulationDofLock.Limited, ArticulationDofLock.Locked, ArticulationDofLock.Locked);
        ConfigureJointLimits(shin, 0.0f, 2.35f, "Pitch"); // Knee
        
        // Foot
        foot.mass = 1.0f;
        ConfigureJoint(foot, ArticulationDofLock.Locked, ArticulationDofLock.Limited, ArticulationDofLock.Limited);
        ConfigureJointLimits(foot, -0.78f, 0.78f, "Swing"); // Ankle
    }
}
```

### Advanced Joint Configuration

For more realistic humanoid joint behavior:

```csharp
using UnityEngine;

public class AdvancedJointConfig : MonoBehaviour
{
    public ArticulationBody[] joints; // Array of all joints to configure

    [Header("Global Joint Settings")]
    public float globalDamping = 0.1f;
    public float globalSpring = 10000f;
    public float globalForceLimit = 500f;

    [Header("Torso Specific Settings")]
    public float torsoDamping = 0.05f;
    public float torsoSpring = 15000f;

    [Header("Leg Joint Settings")] 
    public float hipDamping = 2.0f;
    public float hipSpring = 20000f;
    public float kneeDamping = 1.5f;
    public float kneeSpring = 18000f;
    public float ankleDamping = 1.0f;
    public float ankleSpring = 15000f;

    void Start()
    {
        ConfigureAllJoints();
    }

    void ConfigureAllJoints()
    {
        foreach (var joint in joints)
        {
            string jointName = joint.name.ToLower();

            // Configure joint drives (for position control)
            var xDrive = joint.xDrive;
            var yDrive = joint.yDrive;
            var zDrive = joint.zDrive;

            // Set up default values
            float damping = globalDamping;
            float spring = globalSpring;
            float forceLimit = globalForceLimit;

            // Adjust based on joint type
            if (jointName.Contains("hip") || jointName.Contains("thigh"))
            {
                damping = hipDamping;
                spring = hipSpring;
                forceLimit = 1000f; // Higher force limit for hip
            }
            else if (jointName.Contains("knee") || jointName.Contains("shin"))
            {
                damping = kneeDamping;
                spring = kneeSpring;
                forceLimit = 1000f;
            }
            else if (jointName.Contains("ankle") || jointName.Contains("foot"))
            {
                damping = ankleDamping;
                spring = ankleSpring;
                forceLimit = 500f;
            }
            else if (jointName.Contains("torso"))
            {
                damping = torsoDamping;
                spring = torsoSpring;
                forceLimit = 2000f; // Very high for torso stability
            }
            else if (jointName.Contains("shoulder") || jointName.Contains("upper_arm"))
            {
                damping = globalDamping * 0.8f; // Less damping for arms
                spring = globalSpring * 0.8f;
                forceLimit = 500f;
            }

            // Apply configuration to all drives
            xDrive.positionDamper = damping;
            xDrive.positionSpring = spring;
            xDrive.forceLimit = forceLimit;

            yDrive.positionDamper = damping;
            yDrive.positionSpring = spring;
            yDrive.forceLimit = forceLimit;

            zDrive.positionDamper = damping;
            zDrive.positionSpring = spring;
            zDrive.forceLimit = forceLimit;

            // Set the drives back to the joint
            joint.xDrive = xDrive;
            joint.yDrive = yDrive;
            joint.zDrive = zDrive;

            // Set other joint properties
            joint.linearDamping = damping;
            joint.angularDamping = damping * 2; // Higher angular damping
            joint.jointFriction = 0.1f;
        }
    }

    // Method to switch control mode dynamically
    public void SetJointControlMode(ArticulationBody joint, ArticulationDriveType mode)
    {
        var anchor = joint.jointAnchor;
        anchor.xMotion = GetMotionForControlType(mode);
        anchor.yMotion = GetMotionForControlType(mode);
        anchor.zMotion = GetMotionForControlType(mode);
        joint.jointAnchor = anchor;
    }

    ArticulationXMotion GetMotionForControlType(ArticulationDriveType type)
    {
        switch (type)
        {
            case ArticulationDriveType.TargetForce:
                return ArticulationXMotion.Free;
            case ArticulationDriveType.TargetPosition:
                return ArticulationXMotion.Limited;
            default:
                return ArticulationXMotion.Limited;
        }
    }
}

public enum ArticulationDriveType
{
    TargetPosition,
    TargetVelocity,
    TargetForce
}
```

## Collision Detection and Response

Proper collision detection is essential for humanoid robots to interact with the environment:

### Collision Materials and Properties

```csharp
using UnityEngine;

public class HumanoidCollisionSystem : MonoBehaviour
{
    [Header("Collision Materials")]
    public PhysicMaterial defaultMaterial;
    public PhysicMaterial rubberMaterial;
    public PhysicMaterial metalMaterial;
    public PhysicMaterial highGripMaterial;
    
    [Header("Foot Contact Detection")]
    public Transform leftFoot;
    public Transform rightFoot;
    public LayerMask groundLayer;
    public float footRadius = 0.08f;

    private bool leftFootContact = false;
    private bool rightFootContact = false;
    private float lastLeftContactTime = 0.0f;
    private float lastRightContactTime = 0.0f;

    void Start()
    {
        ConfigureCollisionMaterials();
    }

    void ConfigureCollisionMaterials()
    {
        // Configure materials for different body parts
        ConfigurePartMaterial(leftFoot.GetComponent<Rigidbody>(), highGripMaterial);
        ConfigurePartMaterial(rightFoot.GetComponent<Rigidbody>(), highGripMaterial);
        
        // Configure for other body parts as needed
        var allRigidbodies = GetComponentsInChildren<Rigidbody>();
        foreach (var rb in allRigidbodies)
        {
            if (rb.name.Contains("Foot"))
            {
                ConfigurePartMaterial(rb, highGripMaterial);
            }
            else if (rb.name.Contains("Head"))
            {
                ConfigurePartMaterial(rb, rubberMaterial);
            }
            else
            {
                ConfigurePartMaterial(rb, defaultMaterial);
            }
        }
    }

    void ConfigurePartMaterial(Rigidbody rb, PhysicMaterial material)
    {
        if (rb != null)
        {
            var collider = rb.GetComponent<Collider>();
            if (collider != null)
            {
                collider.material = material;
            }
        }
    }

    void Update()
    {
        DetectFootContacts();
    }

    void DetectFootContacts()
    {
        // Left foot contact detection
        leftFootContact = Physics.CheckSphere(leftFoot.position, footRadius, groundLayer);
        if (leftFootContact)
        {
            lastLeftContactTime = Time.time;
        }

        // Right foot contact detection
        rightFootContact = Physics.CheckSphere(rightFoot.position, footRadius, groundLayer);
        if (rightFootContact)
        {
            lastRightContactTime = Time.time;
        }
    }

    public bool IsLeftFootInContact(float timeThreshold = 0.1f)
    {
        return leftFootContact || (Time.time - lastLeftContactTime < timeThreshold);
    }

    public bool IsRightFootInContact(float timeThreshold = 0.1f)
    {
        return rightFootContact || (Time.time - lastRightContactTime < timeThreshold);
    }

    public bool IsDoubleSupport()
    {
        return IsLeftFootInContact() && IsRightFootInContact();
    }

    public bool IsSingleSupport()
    {
        return IsLeftFootInContact() != IsRightFootInContact(); // XOR
    }

    // Visualize contact points for debugging
    void OnDrawGizmosSelected()
    {
        if (leftFoot != null)
        {
            Gizmos.color = IsLeftFootInContact() ? Color.green : Color.red;
            Gizmos.DrawWireSphere(leftFoot.position, footRadius);
        }

        if (rightFoot != null)
        {
            Gizmos.color = IsRightFootInContact() ? Color.green : Color.red;
            Gizmos.DrawWireSphere(rightFoot.position, footRadius);
        }
    }
}
```

## Physics Optimization for Humanoid Robots

Humanoid robots are computationally demanding due to their complex kinematics. Here are optimization strategies:

### Physics Settings Configuration

```csharp
using UnityEngine;

[CreateAssetMenu(fileName = "HumanoidPhysicsConfig", menuName = "Physics/Humanoid Config")]
public class HumanoidPhysicsConfig : ScriptableObject
{
    [Header("General Physics Settings")]
    public float fixedDeltaTime = 0.0167f; // ~60 FPS
    public int solverIterationCount = 6;
    public int solverVelocityIterationCount = 1;
    
    [Header("Stability Settings")]
    public float sleepThreshold = 0.005f;
    public float bounceThreshold = 2.0f;
    public float maxAngularVelocity = 50.0f;
    
    [Header("Performance Settings")]
    public int maxParticleContacts = 16;
    public bool reuseCollisionCallbacks = true;
    
    [Header("Humanoid-Specific Settings")]
    public float balanceDampingFactor = 0.1f;
    public float groundContactThreshold = 0.01f;
    public float jointStiffnessMultiplier = 1.0f;
    
    [Header("Tolerance Settings")]
    public float positionTolerance = 0.001f;
    public float velocityTolerance = 0.01f;
    public float angularTolerance = 0.01f;
    
    public void ApplySettings()
    {
        Time.fixedDeltaTime = fixedDeltaTime;
        Physics.defaultSolverIterations = solverIterationCount;
        Physics.defaultSolverVelocityIterations = solverVelocityIterationCount;
        Physics.sleepThreshold = sleepThreshold;
        Physics.bounceThreshold = bounceThreshold;
        Physics.maxAngularVelocity = maxAngularVelocity;
        Physics.maxParticleContacts = maxParticleContacts;
        Physics.reuseCollisionCallbacks = reuseCollisionCallbacks;
    }
    
    public void ValidateSettings()
    {
        fixedDeltaTime = Mathf.Clamp(fixedDeltaTime, 0.001f, 0.1f);
        solverIterationCount = Mathf.Clamp(solverIterationCount, 1, 255);
        solverVelocityIterationCount = Mathf.Clamp(solverVelocityIterationCount, 1, 255);
        sleepThreshold = Mathf.Max(sleepThreshold, 0.0001f);
        maxAngularVelocity = Mathf.Clamp(maxAngularVelocity, 1.0f, 1000.0f);
    }
}
```

### Component for Applying Physics Config

```csharp
using UnityEngine;

public class PhysicsConfigurationApplier : MonoBehaviour
{
    public HumanoidPhysicsConfig config;
    public bool applyOnStart = true;

    void Start()
    {
        if (applyOnStart && config != null)
        {
            ApplyPhysicsConfiguration();
        }
    }

    public void ApplyPhysicsConfiguration()
    {
        if (config != null)
        {
            config.ValidateSettings();
            config.ApplySettings();
            
            Debug.Log($"Applied physics configuration:\n" +
                     $"Fixed Delta Time: {Time.fixedDeltaTime}\n" +
                     $"Solver Iterations: {Physics.defaultSolverIterations}\n" +
                     $"Solver Velocity Iterations: {Physics.defaultSolverVelocityIterations}");
        }
        else
        {
            Debug.LogWarning("No physics configuration assigned!");
        }
    }

    // Method to adjust settings dynamically based on performance
    public void OptimizeForPerformance()
    {
        if (config != null)
        {
            // Reduce solver iterations for better performance if needed
            if (Time.timeScale < 1.0f) // If simulation is slowing down
            {
                Physics.defaultSolverIterations = Mathf.Max(1, config.solverIterationCount / 2);
                Physics.defaultSolverVelocityIterations = Mathf.Max(1, config.solverVelocityIterationCount / 2);
            }
            else
            {
                // Restore original settings
                ApplyPhysicsConfiguration();
            }
        }
    }
}
```

## Center of Mass and Balance Control

Maintaining balance is critical for humanoid robots:

```csharp
using UnityEngine;

public class BalanceController : MonoBehaviour
{
    [Header("Balance Configuration")]
    public Transform[] bodyParts;  // All body parts to calculate CoM
    public float[] partMasses;      // Mass values for each part
    public Transform supportPolygonCenter; // Center of feet support area
    public float balanceThreshold = 0.1f;  // Threshold for balance error
    
    [Header("Balance Correction")]
    public float balanceCorrectionStrength = 10000f;
    public float maxCorrectionForce = 500f;
    public ArticulationBody[] balanceJoints; // Joints to adjust for balance
    
    private Vector3 centerOfMass;
    private float totalMass;

    void Start()
    {
        CalculateInitialMassDistribution();
    }

    void CalculateInitialMassDistribution()
    {
        totalMass = 0f;
        
        // If masses weren't specified, estimate based on typical humanoid distribution
        if (partMasses == null || partMasses.Length == 0)
        {
            bodyParts = GetComponentsInChildren<Transform>();
            partMasses = new float[bodyParts.Length];
            
            for (int i = 0; i < bodyParts.Length; i++)
            {
                var rb = bodyParts[i].GetComponent<Rigidbody>();
                if (rb != null)
                {
                    partMasses[i] = rb.mass;
                }
                else
                {
                    // Estimate mass based on part type
                    if (bodyParts[i].name.ToLower().Contains("torso")) partMasses[i] = 15f;
                    else if (bodyParts[i].name.ToLower().Contains("head")) partMasses[i] = 3f;
                    else if (bodyParts[i].name.ToLower().Contains("thigh")) partMasses[i] = 5f;
                    else if (bodyParts[i].name.ToLower().Contains("shin")) partMasses[i] = 3f;
                    else if (bodyParts[i].name.ToLower().Contains("foot")) partMasses[i] = 1f;
                    else if (bodyParts[i].name.ToLower().Contains("arm")) partMasses[i] = 2f;
                    else if (bodyParts[i].name.ToLower().Contains("forearm")) partMasses[i] = 1.5f;
                    else partMasses[i] = 0.5f; // Default
                }
                
                totalMass += partMasses[i];
            }
        }
        else
        {
            // Use provided mass array
            for (int i = 0; i < partMasses.Length; i++)
            {
                totalMass += partMasses[i];
            }
        }
    }

    void Update()
    {
        CalculateCenterOfMass();
        CheckBalance();
    }

    void CalculateCenterOfMass()
    {
        Vector3 weightedSum = Vector3.zero;
        
        for (int i = 0; i < bodyParts.Length; i++)
        {
            weightedSum += bodyParts[i].position * partMasses[i];
        }
        
        centerOfMass = weightedSum / totalMass;
    }

    void CheckBalance()
    {
        if (supportPolygonCenter != null)
        {
            // Calculate horizontal distance from CoM to support base center
            Vector3 horizontalCOM = new Vector3(centerOfMass.x, 0, centerOfMass.z);
            Vector3 horizontalSupport = new Vector3(supportPolygonCenter.position.x, 0, supportPolygonCenter.position.z);
            
            float distanceToSupport = Vector3.Distance(horizontalCOM, horizontalSupport);
            
            if (distanceToSupport > balanceThreshold)
            {
                ApplyBalanceCorrection(distanceToSupport, horizontalCOM, horizontalSupport);
            }
        }
    }

    void ApplyBalanceCorrection(float distance, Vector3 comPos, Vector3 supportPos)
    {
        // Calculate correction direction
        Vector3 correctionDirection = (supportPos - comPos).normalized;
        Vector3 correctionForce = correctionDirection * Mathf.Min(balanceCorrectionStrength * distance, maxCorrectionForce);
        
        // Apply correction to balance joints
        foreach (var joint in balanceJoints)
        {
            if (joint != null)
            {
                // Add force in the correction direction
                // Note: In practice, this would be more complex depending on joint constraints
                joint.AddForce(correctionForce);
            }
        }
    }

    // Method to get estimated support polygon (simplified as line between feet centers)
    public Vector3 GetSupportPolygonCenter(HumanoidCollisionSystem collisionSys)
    {
        Vector3 leftFootPos = collisionSys.IsLeftFootInContact() ? 
            collisionSys.leftFoot.position : Vector3.zero;
        Vector3 rightFootPos = collisionSys.IsRightFootInContact() ? 
            collisionSys.rightFoot.position : Vector3.zero;
        
        if (collisionSys.IsLeftFootInContact() && collisionSys.IsRightFootInContact())
        {
            // Both feet in contact - average position
            return (leftFootPos + rightFootPos) / 2f;
        }
        else if (collisionSys.IsLeftFootInContact())
        {
            // Only left foot in contact
            return leftFootPos;
        }
        else if (collisionSys.IsRightFootInContact())
        {
            // Only right foot in contact
            return rightFootPos;
        }
        else
        {
            // Neither foot in contact (jumping/falling)
            return Vector3.zero;
        }
    }

    // Visualize CoM and support polygon for debugging
    void OnDrawGizmos()
    {
        Gizmos.color = Color.red;
        Gizmos.DrawSphere(centerOfMass, 0.05f);
        
        if (supportPolygonCenter != null)
        {
            Gizmos.color = Color.green;
            Gizmos.DrawSphere(supportPolygonCenter.position, 0.05f);
        }
    }
}
```

## Troubleshooting Common Physics Issues

### Joint Instability Issues

Many humanoid physics issues stem from joint configuration:

```csharp
// Diagnostic tool for physics issues
using UnityEngine;

public class PhysicsDiagnostic : MonoBehaviour
{
    public ArticulationBody[] jointsToMonitor;
    public float maxVelocityThreshold = 10.0f;
    public float maxForceThreshold = 2000.0f;
    public float instabilityWindow = 1.0f; // Time window to check for instability

    private float[] velocityHistory;
    private float[] forceHistory;
    private int historyIndex = 0;
    private const int HISTORY_SIZE = 60; // Store last 60 frames of data

    void Start()
    {
        velocityHistory = new float[jointsToMonitor.Length * HISTORY_SIZE];
        forceHistory = new float[jointsToMonitor.Length * HISTORY_SIZE];
    }

    void Update()
    {
        CheckForInstability();
    }

    void CheckForInstability()
    {
        for (int i = 0; i < jointsToMonitor.Length; i++)
        {
            if (jointsToMonitor[i] != null)
            {
                // Check velocity
                float velocityMag = jointsToMonitor[i].velocity.magnitude;
                if (velocityMag > maxVelocityThreshold)
                {
                    Debug.LogWarning($"Joint {jointsToMonitor[i].name} velocity too high: {velocityMag}");
                }

                // Store for history analysis
                velocityHistory[i * HISTORY_SIZE + historyIndex] = velocityMag;
                
                // Check for oscillation over time window
                if (historyIndex > 10) // Need some history
                {
                    float avgVelocity = GetAverageInHistory(velocityHistory, i, historyIndex);
                    float variance = GetVarianceInHistory(velocityHistory, i, historyIndex, avgVelocity);
                    
                    if (variance > 100) // High variance indicates oscillation
                    {
                        Debug.LogWarning($"Joint {jointsToMonitor[i].name} showing oscillation pattern");
                    }
                }
            }
        }
        
        historyIndex = (historyIndex + 1) % HISTORY_SIZE;
    }

    float GetAverageInHistory(float[] history, int jointIndex, int currentIndex)
    {
        float sum = 0;
        int count = 0;
        for (int i = 0; i < HISTORY_SIZE && count < instabilityWindow * 60; i++) // Approximate frames per time window
        {
            int index = (currentIndex - i + HISTORY_SIZE) % HISTORY_SIZE;
            sum += history[jointIndex * HISTORY_SIZE + index];
            count++;
        }
        return sum / count;
    }

    float GetVarianceInHistory(float[] history, int jointIndex, int currentIndex, float mean)
    {
        float sumSquaredDiff = 0;
        int count = 0;
        for (int i = 0; i < HISTORY_SIZE && count < instabilityWindow * 60; i++)
        {
            int index = (currentIndex - i + HISTORY_SIZE) % HISTORY_SIZE;
            float diff = history[jointIndex * HISTORY_SIZE + index] - mean;
            sumSquaredDiff += diff * diff;
            count++;
        }
        return sumSquaredDiff / count;
    }

    // Method to stabilize a joint
    public void StabilizeJoint(ArticulationBody joint, float stabilizationFactor = 0.1f)
    {
        if (joint != null)
        {
            // Reduce joint drive gains to dampen oscillation
            var xDrive = joint.xDrive;
            var yDrive = joint.yDrive;
            var zDrive = joint.zDrive;
            
            xDrive.positionSpring *= (1 - stabilizationFactor);
            xDrive.positionDamper *= (1 + stabilizationFactor);
            xDrive.forceLimit *= (1 - stabilizationFactor/2);
            
            yDrive.positionSpring *= (1 - stabilizationFactor);
            yDrive.positionDamper *= (1 + stabilizationFactor);
            yDrive.forceLimit *= (1 - stabilizationFactor/2);
            
            zDrive.positionSpring *= (1 - stabilizationFactor);
            zDrive.positionDamper *= (1 + stabilizationFactor);
            zDrive.forceLimit *= (1 - stabilizationFactor/2);
            
            joint.xDrive = xDrive;
            joint.yDrive = yDrive;
            joint.zDrive = zDrive;
            
            Debug.Log($"Stabilized joint: {joint.name}");
        }
    }
}
```

## Performance Optimization Tips

For real-time humanoid simulation:

1. **Use Articulation Bodies**: They are more efficient than multiple interconnected Rigidbody joints
2. **Optimize Collision Geometry**: Use simple shapes and reduce polygon count
3. **Adjust Solver Iterations**: Balance between stability and performance
4. **Batch Physics Updates**: If simulating multiple robots
5. **Use Fixed Time Steps**: Consistent timing improves stability

## Summary

Unity's physics engine provides a powerful platform for humanoid robot simulation. By properly configuring Articulation Bodies, collision detection, and balance systems, you can create realistic humanoid physics simulation. The key aspects covered in this section include:

1. **Articulation Body Configuration**: Setting up proper joint constraints and drives
2. **Collision Detection**: Implementing foot-ground contact and other interactions
3. **Physics Optimization**: Balancing accuracy and performance
4. **Balance Control**: Managing center of mass for stable locomotion
5. **Troubleshooting**: Diagnosing and fixing common physics issues

With properly configured physics, Unity provides an excellent platform for both realistic simulation and visually appealing representation of humanoid robots. In the next section, we'll explore sensor simulation in Unity, which is critical for creating digital twins that accurately represent the perception capabilities of physical robots.