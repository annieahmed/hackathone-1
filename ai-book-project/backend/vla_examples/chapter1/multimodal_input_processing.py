"""
Multimodal Input Processing for Humanoid Robotics

This module integrates visual and audio inputs to create a multimodal
understanding system for humanoid robots.
"""

import asyncio
import threading
import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

# Import our previously created modules
from whisper_stt import WhisperSpeechRecognizer
from cv_pipeline import ComputerVisionPipeline, Detection


@dataclass
class MultimodalInput:
    """Represents combined visual and audio input."""
    audio_transcription: str
    visual_detections: List[Detection]
    timestamp: float


@dataclass
class MultimodalUnderstanding:
    """Represents the robot's understanding of the multimodal input."""
    interpreted_command: str
    relevant_objects: List[Detection]
    confidence: float
    context: Dict[str, any]


class MultimodalInputProcessor:
    """
    A processor that combines visual and audio inputs to create
    a unified understanding for the humanoid robot.
    """
    
    def __init__(self, whisper_model_size: str = "base"):
        """
        Initialize the multimodal input processor.
        
        Args:
            whisper_model_size: Size of the Whisper model to use
        """
        self.audio_processor = WhisperSpeechRecognizer(model_size=whisper_model_size)
        self.visual_processor = ComputerVisionPipeline()
        
        # For real-time processing, we'll maintain recent visual context
        self.recent_visual_context = []
        self.max_context_length = 10  # Number of frames to remember
    
    def process_input_sync(self, audio_duration: int = 5, image: Optional = None) -> MultimodalUnderstanding:
        """
        Process multimodal input synchronously.
        
        Args:
            audio_duration: Duration for audio recording (if image is None)
            image: Optional image to process instead of capturing from camera
            
        Returns:
            MultimodalUnderstanding object with the robot's interpretation
        """
        # Process audio input
        if image is not None:
            # If image provided, just transcribe from microphone
            audio_transcription = self.audio_processor.transcribe_from_microphone(duration=audio_duration)
        else:
            # Otherwise, record audio and capture image
            print("Recording audio and capturing image...")
            audio_transcription = self.audio_processor.transcribe_from_microphone(duration=audio_duration)
            
            # Capture image for visual processing (in a real implementation, 
            # this would capture from the robot's camera)
            import cv2
            cap = cv2.VideoCapture(0)
            ret, image = cap.read()
            cap.release()
            
            if not ret:
                print("Could not capture image from camera")
                image = None
        
        # Process visual input
        visual_detections = []
        if image is not None:
            visual_detections = self.visual_processor.detect_objects(image)
        
        # Create multimodal input representation
        multimodal_input = MultimodalInput(
            audio_transcription=audio_transcription,
            visual_detections=visual_detections,
            timestamp=0  # In a real implementation, this would be actual timestamp
        )
        
        # Generate understanding from multimodal input
        understanding = self._generate_understanding(multimodal_input)
        
        return understanding
    
    async def process_input_async(self, audio_duration: int = 5, image: Optional = None) -> MultimodalUnderstanding:
        """
        Process multimodal input asynchronously.
        
        Args:
            audio_duration: Duration for audio recording
            image: Optional image to process
            
        Returns:
            MultimodalUnderstanding object with the robot's interpretation
        """
        # In a real implementation, this would run audio and visual processing in parallel
        # For this example, we'll just call the synchronous version
        return self.process_input_sync(audio_duration, image)
    
    def _generate_understanding(self, multimodal_input: MultimodalInput) -> MultimodalUnderstanding:
        """
        Generate understanding from multimodal input.
        
        Args:
            multimodal_input: Combined audio and visual input
            
        Returns:
            MultimodalUnderstanding with interpretation
        """
        audio_text = multimodal_input.audio_transcription.lower().strip()
        visual_detections = multimodal_input.visual_detections
        
        # Simple rule-based understanding - in a real implementation,
        # this would use more sophisticated natural language processing
        # and visual reasoning
        interpreted_command = ""
        relevant_objects = []
        confidence = 0.0
        context = {}
        
        # Basic command interpretation
        if "move" in audio_text or "go" in audio_text:
            interpreted_command = "move"
            # Look for spatial references in the audio
            if "forward" in audio_text:
                context["direction"] = "forward"
            elif "backward" in audio_text:
                context["direction"] = "backward"
            elif "left" in audio_text or "turn left" in audio_text:
                context["direction"] = "left"
            elif "right" in audio_text or "turn right" in audio_text:
                context["direction"] = "right"
        
        elif "pick" in audio_text or "grasp" in audio_text or "take" in audio_text:
            # Find objects that might be referenced
            # Look for object references in the audio
            for word in audio_text.split():
                if len(word) > 2:  # Meaningful words only
                    for detection in visual_detections:
                        if word in detection.label or detection.label in word:
                            relevant_objects.append(detection)
            
            if relevant_objects:
                interpreted_command = f"pick {relevant_objects[0].label}"
                confidence = 0.8
            else:
                interpreted_command = "pick_object"
                confidence = 0.5
        
        elif "wave" in audio_text:
            interpreted_command = "wave_hand"
            confidence = 0.9
        
        elif "speak" in audio_text or "say" in audio_text:
            # Extract what the robot should say
            if "say" in audio_text:
                start_idx = audio_text.find("say") + 4  # After "say "
            elif "speak" in audio_text:
                start_idx = audio_text.find("speak") + 6  # After "speak "
            else:
                start_idx = 0
            
            text_to_speak = audio_text[start_idx:].strip()
            if text_to_speak:
                interpreted_command = f"speak:{text_to_speak}"
                confidence = 0.85
            else:
                interpreted_command = "speak"
                confidence = 0.7
        
        elif "look" in audio_text:
            # Look for references to objects
            for word in audio_text.split():
                if len(word) > 2:  # Meaningful words only
                    for detection in visual_detections:
                        if word in detection.label or detection.label in word:
                            relevant_objects.append(detection)
                            context["target_object"] = detection.label
                            interpreted_command = f"look_at_{detection.label}"
                            confidence = 0.8
                            break
            
            if not relevant_objects:
                interpreted_command = "look_at"
                confidence = 0.6
        
        else:
            # Unknown command
            interpreted_command = f"unknown_command:{audio_text}"
            confidence = 0.3
        
        # If no relevant objects found but command suggests object interaction
        if not relevant_objects and any(obj in audio_text for obj in ["it", "that", "there", "object"]):
            # Use the closest object as default
            if visual_detections:
                # For simplicity, just take the first detection
                # In a real implementation, this would use spatial reasoning
                relevant_objects = [visual_detections[0]]
        
        return MultimodalUnderstanding(
            interpreted_command=interpreted_command,
            relevant_objects=relevant_objects,
            confidence=confidence,
            context=context
        )
    
    def start_realtime_processing(self, callback_func):
        """
        Start real-time multimodal processing.
        
        Args:
            callback_func: Function to call with each processed input
        """
        def processing_loop():
            cap = cv2.VideoCapture(0)
            
            while True:
                # Capture image
                ret, frame = cap.read()
                if not ret:
                    continue
                
                # Process in a non-blocking way
                understanding = self.process_input_sync(audio_duration=2, image=frame)
                
                # Call the callback function
                callback_func(understanding)
            
            cap.release()
        
        # Run processing in a separate thread
        processing_thread = threading.Thread(target=processing_loop)
        processing_thread.daemon = True
        processing_thread.start()


# Example usage
if __name__ == "__main__":
    import cv2
    
    # Initialize the multimodal input processor
    processor = MultimodalInputProcessor(whisper_model_size="base")
    
    # Example 1: Process a single multimodal input
    print("Processing multimodal input...")
    understanding = processor.process_input_sync(audio_duration=3)
    
    print(f"Interpreted command: {understanding.interpreted_command}")
    print(f"Confidence: {understanding.confidence:.2f}")
    print(f"Relevant objects: {len(understanding.relevant_objects)}")
    print(f"Context: {understanding.context}")
    
    # Example 2: For demonstration purposes, we'll create an artificial image
    # to show how the system works
    print("\nCreating an artificial test image...")
    
    # Create a simple test image with shapes
    test_image = 255 * np.ones((480, 640, 3), dtype=np.uint8)
    
    # Draw some shapes to detect
    cv2.rectangle(test_image, (100, 100), (200, 200), (0, 255, 0), -1)  # Green rectangle
    cv2.circle(test_image, (300, 150), 50, (255, 0, 0), -1)  # Blue circle
    cv2.rectangle(test_image, (400, 200), (500, 300), (0, 0, 255), -1)  # Red rectangle
    
    # Process with the test image
    print("Processing with test image and microphone input...")
    understanding = processor.process_input_sync(audio_duration=3, image=test_image)
    
    print(f"Interpreted command: {understanding.interpreted_command}")
    print(f"Confidence: {understanding.confidence:.2f}")
    print(f"Relevant objects: {len(understanding.relevant_objects)}")
    print(f"Context: {understanding.context}")
    
    # Show the test image
    cv2.imshow('Test Image for Multimodal Processing', test_image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()