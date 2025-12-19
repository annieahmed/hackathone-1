"""
Context Awareness for Humanoid Robotics

This module implements context awareness in humanoid robots,
allowing them to maintain and utilize contextual information
when processing vision-language inputs.
"""

import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

from whisper_stt import WhisperSpeechRecognizer
from cv_pipeline import ComputerVisionPipeline, Detection


class ContextType(Enum):
    """Types of context that the robot can maintain."""
    SPATIAL = "spatial"
    TEMPORAL = "temporal"
    OBJECT = "object"
    CONVERSATIONAL = "conversational"
    TASK = "task"


@dataclass
class SpatialContext:
    """Represents spatial relationships in the environment."""
    reference_frame: str  # e.g., "robot", "human", "world"
    object_positions: Dict[str, tuple]  # object_id -> (x, y, z)
    robot_position: tuple = (0, 0, 0)
    robot_orientation: tuple = (0, 0, 0, 1)  # quaternion


@dataclass
class TemporalContext:
    """Represents time-based context."""
    session_start: float
    last_interaction: float
    interaction_count: int = 0


@dataclass
class ObjectContext:
    """Represents context about objects in the environment."""
    object_properties: Dict[str, Dict[str, Any]]  # object_id -> properties
    object_interactions: Dict[str, List[tuple]]  # object_id -> [(time, action), ...]
    salient_objects: List[str]  # Objects that are currently the focus of attention


@dataclass
class ConversationalContext:
    """Represents context from ongoing conversation."""
    conversation_history: List[Dict[str, str]]  # [{"speaker": "...", "text": "..."}, ...]
    current_topic: str = ""
    user_intents: List[str] = None


class ContextAwareness:
    """
    A system that maintains and updates contextual information
    for the humanoid robot's understanding of its environment and interactions.
    """
    
    def __init__(self, max_history: int = 10):
        """
        Initialize the context awareness system.
        
        Args:
            max_history: Maximum number of context elements to maintain
        """
        self.max_history = max_history
        self.spatial_context = SpatialContext("robot", {})
        self.temporal_context = TemporalContext(time.time(), time.time())
        self.object_context = ObjectContext({}, {}, [])
        self.conversational_context = ConversationalContext([])
        
        # Store historical context
        self.context_history = []
    
    def update_spatial_context(self, robot_pose: tuple = None, object_detections: List[Detection] = None):
        """
        Update the spatial context with robot position and detected objects.
        
        Args:
            robot_pose: Robot's current position and orientation (x, y, z, qw, qx, qy, qz)
            object_detections: List of detected objects from computer vision
        """
        if robot_pose:
            self.spatial_context.robot_position = robot_pose[:3]
            self.spatial_context.robot_orientation = robot_pose[3:]
        
        if object_detections:
            # Update object positions based on detections
            for detection in object_detections:
                # Simplified position estimation based on bounding box location
                # In a real implementation, this would use depth information
                center_x, center_y = detection.center
                # Normalize to approximate position relative to robot
                # This is a simplified approach - full implementation would use actual coordinates
                obj_position = (
                    center_x / 640.0,  # Normalize to 0-1 range
                    center_y / 480.0,  # Normalize to 0-1 range
                    0.0  # Z is unknown without depth
                )
                
                # Update or add the object to spatial context
                self.spatial_context.object_positions[detection.label] = obj_position
    
    def update_temporal_context(self):
        """
        Update the temporal context with current time information.
        """
        self.temporal_context.last_interaction = time.time()
        self.temporal_context.interaction_count += 1
    
    def update_object_context(self, object_detections: List[Detection] = None, 
                              object_interactions: Dict[str, str] = None):
        """
        Update the object context with new detections and interactions.
        
        Args:
            object_detections: List of newly detected objects
            object_interactions: Dictionary mapping object IDs to recent interactions
        """
        if object_detections:
            # Update object properties based on detections
            for detection in object_detections:
                obj_id = f"{detection.label}_{detection.center}"
                if obj_id not in self.object_context.object_properties:
                    self.object_context.object_properties[obj_id] = {
                        "label": detection.label,
                        "bbox": detection.bbox,
                        "confidence": detection.confidence
                    }
        
        if object_interactions:
            # Record interactions with objects
            for obj_id, action in object_interactions.items():
                timestamp = time.time()
                
                if obj_id not in self.object_context.object_interactions:
                    self.object_context.object_interactions[obj_id] = []
                
                # Add new interaction
                self.object_context.object_interactions[obj_id].append((timestamp, action))
                
                # Keep only recent interactions
                self.object_context.object_interactions[obj_id] = \
                    self.object_context.object_interactions[obj_id][-10:]  # Keep last 10 interactions
    
    def update_conversational_context(self, user_input: str = None, robot_response: str = None):
        """
        Update the conversational context with new dialogue.
        
        Args:
            user_input: The user's input text
            robot_response: The robot's response text
        """
        if user_input:
            self.conversational_context.conversation_history.append({
                "speaker": "user",
                "text": user_input,
                "timestamp": time.time()
            })
        
        if robot_response:
            self.conversational_context.conversation_history.append({
                "speaker": "robot",
                "text": robot_response,
                "timestamp": time.time()
            })
        
        # Keep only recent conversation history
        if len(self.conversational_context.conversation_history) > self.max_history:
            self.conversational_context.conversation_history = \
                self.conversational_context.conversation_history[-self.max_history:]
    
    def get_context_for_understanding(self) -> Dict[str, Any]:
        """
        Get relevant context for processing new inputs.
        
        Returns:
            Dictionary containing relevant contextual information
        """
        # Get the most recent N items from history
        recent_context = self.context_history[-3:] if self.context_history else []
        
        return {
            "spatial": self.spatial_context,
            "temporal": self.temporal_context,
            "object": self.object_context,
            "conversational": self.conversational_context,
            "recent_context": recent_context
        }
    
    def resolve_reference(self, reference_word: str, available_objects: List[Detection]) -> Optional[Detection]:
        """
        Resolve a reference word (e.g., "it", "that", "the red one") to an actual object.
        
        Args:
            reference_word: The word referring to an object
            available_objects: List of currently available objects
            
        Returns:
            The Detection object that matches the reference, or None if not found
        """
        # Convert reference to lowercase for comparison
        ref_lower = reference_word.lower()
        
        # Check for simple references like "it", "that", "this"
        if ref_lower in ["it", "that", "this"]:
            # Return the most recently mentioned or salient object
            if self.object_context.salient_objects:
                salient_id = self.object_context.salient_objects[0]
                for obj in available_objects:
                    obj_id = f"{obj.label}_{obj.center}"
                    if obj_id == salient_id:
                        return obj
            # If no salient object, return the first object as default
            elif available_objects:
                return available_objects[0]
        
        # Check for references with descriptors
        for obj in available_objects:
            # This is a simplified implementation - a full implementation would
            # use more sophisticated natural language processing
            if ref_lower in obj.label.lower():
                return obj
            
            # Check if the reference refers to properties (like color)
            # This is just a placeholder - in reality, we'd have color detection
            if ref_lower in ["red", "blue", "green", "big", "small", "square", "round"]:
                # In a real implementation, this would check object properties
                return obj
        
        return None
    
    def get_spatial_relationship(self, obj1: Detection, obj2: Detection) -> str:
        """
        Determine the spatial relationship between two objects.
        
        Args:
            obj1: First Detection object
            obj2: Second Detection object
            
        Returns:
            String describing the spatial relationship
        """
        x1, y1 = obj1.center
        x2, y2 = obj2.center
        
        # Calculate horizontal and vertical relationships
        x_diff = x2 - x1
        y_diff = y2 - y1
        
        horizontal_rel = "right" if x_diff > 50 else "left" if x_diff < -50 else "same horizontal"
        vertical_rel = "below" if y_diff > 50 else "above" if y_diff < -50 else "same vertical"
        
        # Determine distance relationship
        distance = ((x2 - x1)**2 + (y2 - y1)**2)**0.5
        dist_rel = "near" if distance < 100 else "far"
        
        return f"{horizontal_rel} and {vertical_rel}, {dist_rel}"
    
    def maintain_context_history(self, current_input: Dict[str, Any]):
        """
        Maintain a history of context for ongoing understanding.
        
        Args:
            current_input: Current input being processed
        """
        context_snapshot = {
            "timestamp": time.time(),
            "spatial": self.spatial_context,
            "temporal": self.temporal_context,
            "object": self.object_context,
            "conversational": self.conversational_context,
        }
        
        self.context_history.append(context_snapshot)
        
        # Keep only recent history
        if len(self.context_history) > self.max_history:
            self.context_history.pop(0)  # Remove oldest entry


# Example usage
if __name__ == "__main__":
    import cv2
    import numpy as np
    
    # Initialize context awareness system
    context_system = ContextAwareness(max_history=5)
    
    # Simulate some interactions to build context
    print("Simulating context-aware interactions...")
    
    # Simulate initial object detection
    # Create an artificial image with shapes for detection
    test_image = 255 * np.ones((480, 640, 3), dtype=np.uint8)
    cv2.rectangle(test_image, (100, 100), (200, 200), (0, 255, 0), -1)  # Green rectangle
    cv2.circle(test_image, (300, 150), 50, (255, 0, 0), -1)  # Blue circle
    cv2.rectangle(test_image, (400, 200), (500, 300), (0, 0, 255), -1)  # Red rectangle
    
    # Initialize computer vision pipeline and detect objects
    cv_pipeline = ComputerVisionPipeline()
    detections = cv_pipeline.detect_objects(test_image)
    
    print(f"Detected {len(detections)} objects: {[det.label for det in detections]}")
    
    # Update object context with detections
    context_system.update_object_context(object_detections=detections)
    
    # Simulate conversation
    context_system.update_conversational_context(user_input="Look at the blue circle")
    context_system.update_temporal_context()
    
    # Resolve a reference
    if len(detections) >= 2:
        referenced_obj = context_system.resolve_reference("it", detections)
        if referenced_obj:
            print(f"Resolved 'it' to: {referenced_obj.label} at {referenced_obj.center}")
    
    # Show spatial relationships
    if len(detections) >= 2:
        rel = context_system.get_spatial_relationship(detections[0], detections[1])
        print(f"Spatial relationship between first two objects: {rel}")
    
    # Get current context for understanding
    current_context = context_system.get_context_for_understanding()
    print(f"Context maintained: {len(current_context['recent_context'])} snapshots")