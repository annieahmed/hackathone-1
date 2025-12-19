"""
Complete Voice-to-Action Pipeline for Humanoid Robotics

This module integrates all components from Chapter 2 to create a complete
pipeline that converts voice commands to robot actions, demonstrating
the full vision-language-action loop.
"""

import asyncio
import threading
import time
from typing import Dict, List, Optional, Any
import numpy as np

# Import all Chapter 2 components
from llm_interface import LLMPlanner
from nl_to_action_mapping import NaturalLanguageActionMapper
from action_server import VLAActionServer
from control_command_generation import ControlCommandGenerator
from multi_step_processing import MultiStepCommandProcessor

# Import Chapter 1 components for integration
from ..chapter1.whisper_stt import WhisperSpeechRecognizer
from ..chapter1.cv_pipeline import ComputerVisionPipeline


class VoiceToActionPipeline:
    """
    Complete pipeline that integrates voice recognition, language understanding,
    planning, and action execution for humanoid robots.
    """
    
    def __init__(self):
        """Initialize the complete voice-to-action pipeline."""
        # Initialize all required components
        self.speech_recognizer = WhisperSpeechRecognizer(model_size="base")
        self.cv_pipeline = ComputerVisionPipeline()
        self.llm_planner = LLMPlanner()
        self.action_mapper = NaturalLanguageActionMapper()
        self.command_generator = ControlCommandGenerator()
        self.multi_step_processor = MultiStepCommandProcessor()
        
        # Robot capabilities
        self.robot_capabilities = [
            "move_forward", "move_backward", "turn_left", "turn_right",
            "wave_hand", "speak", "look_at", "grasp_object", "navigate_to_location",
            "move_arm", "move_leg", "head_movement", "gripper_control"
        ]
        
        # Environment context
        self.environment_context = {
            "room_layout": "Unknown",
            "detected_objects": [],
            "robot_position": "Unknown",
            "object_positions": {}
        }
        
        # Pipeline state
        self.is_running = False
        self.pipeline_thread = None
        self.command_queue = []
        self.command_results = {}
        
        print("Complete Voice-to-Action Pipeline initialized")
    
    def process_voice_command(self, command_text: str) -> Dict[str, Any]:
        """
        Process a voice command through the complete pipeline.
        
        Args:
            command_text: The transcribed voice command
            
        Returns:
            Dictionary with results of processing
        """
        start_time = time.time()
        
        # Update environment context with latest visual information
        self._update_environment_context()
        
        result = {
            "original_command": command_text,
            "processing_steps": [],
            "execution_result": None,
            "total_time": 0.0,
            "success": False
        }
        
        try:
            # Step 1: Language Understanding and Planning
            print(f"Step 1: Understanding command - {command_text}")
            llm_response = self.llm_planner.generate_plan(
                command=command_text,
                robot_capabilities=self.robot_capabilities,
                environment_context=self.environment_context
            )
            
            if not llm_response.success:
                result["execution_result"] = f"Planning failed: {llm_response.error_message}"
                return result
            
            result["processing_steps"].append({
                "step": "planning",
                "data": llm_response.plan,
                "time": time.time() - start_time
            })
            
            print(f"Generated plan with {len(llm_response.plan.steps)} steps")
            
            # Step 2: Generate action sequence
            print("Step 2: Mapping to action sequence")
            action_result = self.action_mapper.map_command(command_text)
            
            result["processing_steps"].append({
                "step": "action_mapping",
                "data": action_result,
                "time": time.time() - start_time
            })
            
            print(f"Mapped to {len(action_result.actions)} actions")
            
            # Step 3: Generate control commands
            print("Step 3: Generating control commands")
            control_commands = []
            
            for action_step in llm_response.plan.steps:
                commands = self.command_generator._generate_control_commands(action_step)
                control_commands.extend(commands)
            
            result["processing_steps"].append({
                "step": "control_generation",
                "data": control_commands,
                "time": time.time() - start_time
            })
            
            print(f"Generated {len(control_commands)} control commands")
            
            # Step 4: Execute the commands (in simulation)
            print("Step 4: Executing commands")
            execution_success = self._execute_control_commands(control_commands)
            
            result["execution_result"] = {
                "success": execution_success,
                "commands_executed": len(control_commands),
                "plan_confidence": llm_response.plan.confidence
            }
            
            result["success"] = execution_success
            
        except Exception as e:
            result["execution_result"] = f"Error in pipeline: {str(e)}"
            print(f"Error in voice-to-action pipeline: {e}")
        
        finally:
            result["total_time"] = time.time() - start_time
        
        return result
    
    def _update_environment_context(self):
        """
        Update the environment context using current visual input.
        In a real implementation, this would be called continuously.
        """
        try:
            # Capture a frame from the robot's camera
            # For simulation, we'll create a test image
            import cv2
            test_image = 255 * np.ones((480, 640, 3), dtype=np.uint8)
            cv2.rectangle(test_image, (100, 100), (200, 200), (0, 255, 0), -1)  # Green rectangle
            cv2.circle(test_image, (300, 150), 50, (255, 0, 0), -1)  # Blue circle
            cv2.rectangle(test_image, (400, 200), (500, 300), (0, 0, 255), -1)  # Red rectangle
            
            # Process the image to detect objects
            detections = self.cv_pipeline.detect_objects(test_image)
            
            # Update environment context
            detected_objects = [det.label for det in detections]
            self.environment_context["detected_objects"] = detected_objects
            
            # Store positions of detected objects
            object_positions = {}
            for det in detections:
                x, y, w, h = det.bbox
                # Normalize position for context
                object_positions[det.label] = {
                    "center": det.center,
                    "bbox": det.bbox,
                    "confidence": det.confidence
                }
            
            self.environment_context["object_positions"] = object_positions
            
        except Exception as e:
            print(f"Error updating environment context: {e}")
    
    def _execute_control_commands(self, commands: List[Dict[str, Any]]) -> bool:
        """
        Execute a sequence of control commands.
        In a real implementation, this would interface with the robot's control system.
        """
        print(f"Executing {len(commands)} control commands...")
        
        for i, cmd in enumerate(commands):
            print(f"  {i+1}/{len(commands)}: {cmd['command_type']}")
            
            # Simulate command execution time
            time.sleep(0.2)  # Simulate processing time
        
        print("All commands executed successfully")
        return True
    
    def process_real_time_audio(self, duration: int = 5) -> Dict[str, Any]:
        """
        Process audio from the microphone in real-time.
        
        Args:
            duration: Duration to record audio for (in seconds)
            
        Returns:
            Dictionary with results of processing
        """
        print(f"Listening for voice command ({duration}s)...")
        
        # Record and transcribe audio
        transcription = self.speech_recognizer.transcribe_from_microphone(duration=duration)
        
        if not transcription.strip():
            return {
                "success": False,
                "error": "No speech detected",
                "transcription": ""
            }
        
        print(f"Heard: '{transcription}'")
        
        # Process the transcribed command
        result = self.process_voice_command(transcription)
        
        return result
    
    def run_demo(self):
        """
        Run a demonstration of the complete voice-to-action pipeline.
        """
        print("=" * 60)
        print("Complete Voice-to-Action Pipeline Demo")
        print("=" * 60)
        
        # Demo commands to test
        demo_commands = [
            "Hello robot",
            "Wave to me",
            "Tell me what you see",
            "Look at the red object"
        ]
        
        for command in demo_commands:
            print(f"\n--- Processing Demo Command: '{command}' ---")
            result = self.process_voice_command(command)
            
            print(f"Success: {result['success']}")
            print(f"Total processing time: {result['total_time']:.2f}s")
            
            if result['success']:
                print("Pipeline completed successfully!")
            else:
                print(f"Pipeline failed: {result.get('execution_result', 'Unknown error')}")
    
    async def run_continuous_listening(self):
        """
        Run the pipeline in continuous listening mode.
        """
        print("Starting continuous listening mode...")
        print("Say 'quit' to exit, 'demo' to run demo commands")
        
        self.is_running = True
        
        while self.is_running:
            try:
                # Listen for a command
                result = self.process_real_time_audio(duration=5)
                
                if not result['success']:
                    print(f"Failed to get command: {result.get('error', 'Unknown error')}")
                    continue
                
                transcription = result['transcription']
                print(f"Processing: '{transcription}'")
                
                # Check for quit command
                if 'quit' in transcription.lower():
                    print("Quit command detected, exiting...")
                    break
                elif 'demo' in transcription.lower():
                    # Run demo instead of processing normal command
                    self.run_demo()
                else:
                    # Process the command through the full pipeline
                    pipeline_result = self.process_voice_command(transcription)
                    
                    print(f"Pipeline result: Success = {pipeline_result['success']}")
                    print(f"Time taken: {pipeline_result['total_time']:.2f}s")
                
                # Wait a bit before listening again
                time.sleep(1)
                
            except KeyboardInterrupt:
                print("\nInterrupted by user")
                break
            except Exception as e:
                print(f"Error in continuous listening: {e}")
        
        self.is_running = False
        print("Continuous listening stopped")


def main():
    """Main function to run the complete voice-to-action pipeline."""
    print("Complete Voice-to-Action Pipeline for Humanoid Robotics")
    print("=" * 65)
    
    # Initialize the pipeline
    pipeline = VoiceToActionPipeline()
    
    # Run a demonstration
    pipeline.run_demo()
    
    print("\nDemo completed. Would you like to try continuous listening? (y/n)")
    
    try:
        choice = input().lower().strip()
        if choice in ['y', 'yes']:
            print("\nStarting continuous listening (this will listen to your microphone)...")
            asyncio.run(pipeline.run_continuous_listening())
    except KeyboardInterrupt:
        print("\nProgram interrupted by user.")
    
    print("\nVoice-to-Action Pipeline completed.")


if __name__ == "__main__":
    main()