"""
Basic Vision-Language-Action (VLA) Example for Humanoid Robotics

This module demonstrates a basic VLA system that combines vision and language
to perform simple robot actions. It serves as a foundational example of how
these components work together in humanoid robotics.
"""

import time
import cv2
import numpy as np
from typing import Optional, List

# Import our previously created modules
from whisper_stt import WhisperSpeechRecognizer
from cv_pipeline import ComputerVisionPipeline, Detection
from multimodal_input_processing import MultimodalInputProcessor, MultimodalUnderstanding
from context_awareness import ContextAwareness


class BasicVLAExample:
    """
    A basic example of Vision-Language-Action integration for humanoid robots.
    This class demonstrates how to combine vision, language understanding, 
    and action selection to create natural human-robot interaction.
    """
    
    def __init__(self, whisper_model_size: str = "base"):
        """
        Initialize the basic VLA system.
        
        Args:
            whisper_model_size: Size of the Whisper model to use
        """
        self.audio_processor = WhisperSpeechRecognizer(model_size=whisper_model_size)
        self.visual_processor = ComputerVisionPipeline()
        self.multimodal_processor = MultimodalInputProcessor(whisper_model_size=whisper_model_size)
        self.context_system = ContextAwareness(max_history=5)
        
        # Simple action execution simulation
        self.robot_actions_history = []
        self.simulated_robot_position = [0.0, 0.0, 0.0]  # x, y, z
        self.simulated_robot_orientation = [0.0, 0.0, 0.0, 1.0]  # quaternion
        
        print("Basic VLA System initialized")
        print("Available commands: 'move forward', 'turn left', 'turn right', 'wave hand', 'look at [object]', 'pick [object]'")
    
    def process_single_interaction(self) -> Optional[MultimodalUnderstanding]:
        """
        Process a single interaction cycle: capture audio and visual input,
        generate understanding, and simulate action execution.
        
        Returns:
            MultimodalUnderstanding with the robot's interpretation
        """
        print("\n--- Starting new interaction ---")
        
        # 1. Capture visual input
        print("Capturing visual input...")
        cap = cv2.VideoCapture(0)
        ret, frame = cap.read()
        cap.release()
        
        if not ret:
            print("Could not capture video from camera")
            # For testing, create a sample image
            frame = 255 * np.ones((480, 640, 3), dtype=np.uint8)
            # Draw some shapes to detect
            cv2.rectangle(frame, (100, 100), (200, 200), (0, 255, 0), -1)  # Green rectangle
            cv2.circle(frame, (300, 150), 50, (255, 0, 0), -1)  # Blue circle
            cv2.rectangle(frame, (400, 200), (500, 300), (0, 0, 255), -1)  # Red rectangle
            print("Created sample image for testing")
        
        # Process visual input
        visual_detections = self.visual_processor.detect_objects(frame)
        print(f"Detected {len(visual_detections)} objects: {[det.label for det in visual_detections]}")
        
        # Update context with visual information
        self.context_system.update_object_context(object_detections=visual_detections)
        
        # 2. Capture audio input
        print("Say your command (speak within 5 seconds)...")
        audio_transcription = self.audio_processor.transcribe_from_microphone(duration=5)
        print(f"Heard: '{audio_transcription}'")
        
        # Update context with conversational information
        self.context_system.update_conversational_context(user_input=audio_transcription)
        
        # 3. Process multimodal input
        print("Processing multimodal input...")
        understanding = self.multimodal_processor.process_input_sync(
            audio_duration=0,  # Already captured audio separately
            image=frame
        )
        
        print(f"Interpreted command: {understanding.interpreted_command}")
        print(f"Confidence: {understanding.confidence:.2f}")
        
        # 4. Update full context
        self.context_system.update_spatial_context(
            robot_pose=(*self.simulated_robot_position, *self.simulated_robot_orientation)
        )
        self.context_system.update_temporal_context()
        self.context_system.maintain_context_history({
            "audio": audio_transcription,
            "visual": visual_detections,
            "understanding": understanding
        })
        
        # 5. Execute action based on understanding
        self._execute_action(understanding)
        
        print("--- Interaction completed ---\n")
        
        return understanding
    
    def _execute_action(self, understanding: MultimodalUnderstanding):
        """
        Simulate executing an action based on the robot's understanding.
        
        Args:
            understanding: The multimodal understanding of the input
        """
        command = understanding.interpreted_command
        confidence = understanding.confidence
        
        # Threshold for action execution confidence
        if confidence < 0.5:
            print(f"Confidence too low ({confidence:.2f}), not executing command: {command}")
            return
        
        # Execute the command
        if command.startswith("move"):
            direction = understanding.context.get("direction", "forward")
            print(f"Simulating: Moving {direction}")
            # Update simulated robot position
            if direction == "forward":
                self.simulated_robot_position[0] += 0.5  # Move 0.5m forward
            elif direction == "backward":
                self.simulated_robot_position[0] -= 0.5  # Move 0.5m backward
            elif direction == "left":
                self.simulated_robot_position[1] += 0.5  # Move 0.5m left
            elif direction == "right":
                self.simulated_robot_position[1] -= 0.5  # Move 0.5m right
            
        elif command.startswith("turn"):
            print(f"Simulating: Turning {command.split('_')[1] if '_' in command else 'left'}")
        
        elif command == "wave_hand":
            print("Simulating: Waving hand")
        
        elif command.startswith("speak:"):
            text = command.split(":", 1)[1]
            print(f"Simulating: Speaking '{text}'")
        
        elif command.startswith("look_at"):
            # If we have object context, look at the relevant object
            if understanding.relevant_objects:
                obj = understanding.relevant_objects[0]
                print(f"Simulating: Looking at {obj.label}")
            else:
                print("Simulating: Looking at specified location")
        
        elif command.startswith("pick"):
            obj_label = command.split(" ", 1)[1] if " " in command else "object"
            print(f"Simulating: Picking {obj_label}")
        
        else:
            print(f"Simulating: Unknown command - {command}")
        
        # Log the action
        action_log = {
            "timestamp": time.time(),
            "command": command,
            "confidence": confidence,
            "robot_position": self.simulated_robot_position.copy(),
            "robot_orientation": self.simulated_robot_orientation.copy()
        }
        self.robot_actions_history.append(action_log)
    
    def run_demo_loop(self, max_interactions: int = 5):
        """
        Run a demonstration loop of multiple interactions.
        
        Args:
            max_interactions: Maximum number of interactions to run
        """
        print(f"Starting VLA demo - will run up to {max_interactions} interactions")
        print("Press Ctrl+C to exit early")
        
        try:
            for i in range(max_interactions):
                print(f"\nInteraction {i+1}/{max_interactions}")
                
                understanding = self.process_single_interaction()
                
                if understanding:
                    print(f"Robot position after interaction: {self.simulated_robot_position}")
                else:
                    print("No understanding generated, skipping")
                
                # Wait between interactions
                time.sleep(2)
                
        except KeyboardInterrupt:
            print("\nDemo interrupted by user")
        
        print(f"\nDemo completed. Total actions: {len(self.robot_actions_history)}")
        
        # Show summary
        print("\nSummary of actions:")
        for i, action in enumerate(self.robot_actions_history):
            print(f"  {i+1}. {action['command']} (conf: {action['confidence']:.2f})")


def main():
    """Main function to run the basic VLA example."""
    print("Basic Vision-Language-Action (VLA) System for Humanoid Robotics")
    print("=" * 65)
    
    # Initialize the VLA system
    vla_system = BasicVLAExample(whisper_model_size="base")
    
    print("\nYou can now interact with the system:")
    
    # Run a demonstration of several interactions
    vla_system.run_demo_loop(max_interactions=3)
    
    print("\nBasic VLA example completed successfully!")


if __name__ == "__main__":
    main()