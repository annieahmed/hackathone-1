"""
Complete VLA System Integration for Humanoid Robotics

This module integrates all components from Modules 1, 2, and 3 into a complete
Vision-Language-Action system for humanoid robots. This forms the core of a
production-ready VLA system.
"""

import asyncio
import threading
import time
import logging
import json
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum
import queue

# Import components from all chapters
from ..chapter1.whisper_stt import WhisperSpeechRecognizer
from ..chapter1.cv_pipeline import ComputerVisionPipeline
from ..chapter1.multimodal_input_processing import MultimodalInputProcessor
from ..chapter1.context_awareness import ContextAwareness

from ..chapter2.llm_interface import LLMPlanner
from ..chapter2.nl_to_action_mapping import NaturalLanguageActionMapper
from ..chapter2.control_command_generation import ControlCommandGenerator
from ..chapter2.multi_step_processing import MultiStepCommandProcessor

# For simulation purposes
import numpy as np


class SystemState(Enum):
    """States of the VLA system."""
    IDLE = "idle"
    LISTENING = "listening"
    PROCESSING = "processing"
    PLANNING = "planning"
    EXECUTING = "executing"
    ERROR = "error"
    SAFETY_LOCKOUT = "safety_lockout"


@dataclass
class SystemMetrics:
    """Metrics for the VLA system."""
    commands_processed: int = 0
    execution_success_rate: float = 0.0
    average_response_time: float = 0.0
    safety_violations: int = 0
    errors_encountered: int = 0
    uptime_seconds: float = 0.0


class VLASystemIntegration:
    """
    Complete integration of Vision-Language-Action system components
    for humanoid robotics applications.
    """
    
    def __init__(self, whisper_model_size: str = "base", llm_model: str = "gpt-3.5-turbo"):
        """Initialize the complete VLA system."""
        # Initialize all components
        self.speech_recognizer = WhisperSpeechRecognizer(model_size=whisper_model_size)
        self.cv_pipeline = ComputerVisionPipeline()
        self.multimodal_processor = MultimodalInputProcessor(whisper_model_size=whisper_model_size)
        self.context_system = ContextAwareness(max_history=10)
        
        self.llm_planner = LLMPlanner(model=llm_model)
        self.action_mapper = NaturalLanguageActionMapper()
        self.command_generator = ControlCommandGenerator()
        self.multi_step_processor = MultiStepCommandProcessor()
        
        # Robot capabilities
        self.robot_capabilities = [
            "move_forward", "move_backward", "turn_left", "turn_right",
            "wave_hand", "speak", "look_at", "grasp_object", "navigate_to_location",
            "move_arm", "move_leg", "head_movement", "gripper_control"
        ]
        
        # System state
        self.state = SystemState.IDLE
        self.metrics = SystemMetrics()
        self.start_time = time.time()
        
        # Processing queues
        self.command_queue = queue.Queue()
        self.feedback_queue = queue.Queue()
        
        # Event callbacks
        self.state_change_callbacks: List[Callable] = []
        self.command_complete_callbacks: List[Callable] = []
        
        # Safety parameters
        self.safety_enabled = True
        self.max_command_age = 30.0  # seconds
        self.emergency_stop_active = False
        
        # Set up logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        self.logger.info("Complete VLA System Integration initialized")
    
    def add_state_change_callback(self, callback: Callable[[SystemState], None]):
        """Add a callback to be called when system state changes."""
        self.state_change_callbacks.append(callback)
    
    def add_command_complete_callback(self, callback: Callable[[Dict[str, Any]], None]):
        """Add a callback to be called when a command completes."""
        self.command_complete_callbacks.append(callback)
    
    def _notify_state_change(self, new_state: SystemState):
        """Notify all state change callbacks."""
        for callback in self.state_change_callbacks:
            try:
                callback(new_state)
            except Exception as e:
                self.logger.error(f"Error in state change callback: {e}")
    
    def _notify_command_complete(self, result: Dict[str, Any]):
        """Notify all command complete callbacks."""
        for callback in self.command_complete_callbacks:
            try:
                callback(result)
            except Exception as e:
                self.logger.error(f"Error in command complete callback: {e}")
    
    def update_state(self, new_state: SystemState):
        """Update the system state with notification."""
        if self.state != new_state:
            old_state = self.state
            self.state = new_state
            self.logger.info(f"State changed from {old_state.value} to {new_state.value}")
            self._notify_state_change(new_state)
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status and metrics."""
        self.metrics.uptime_seconds = time.time() - self.start_time
        return {
            "state": self.state.value,
            "metrics": self.metrics.__dict__,
            "robot_capabilities": self.robot_capabilities,
            "safety_enabled": self.safety_enabled,
            "emergency_stop_active": self.emergency_stop_active
        }
    
    def process_command(self, command_text: str, image: Optional = None) -> Dict[str, Any]:
        """
        Process a complete command through the integrated VLA system.
        
        Args:
            command_text: The natural language command to process
            image: Optional image to provide visual context
            
        Returns:
            Dictionary with processing results
        """
        start_time = time.time()
        self.update_state(SystemState.PROCESSING)
        
        result = {
            "command": command_text,
            "success": False,
            "stages": {},
            "errors": [],
            "execution_time": 0.0,
            "plan_confidence": 0.0
        }
        
        try:
            # Update environment context with latest visual information
            if image is not None:
                visual_detections = self.cv_pipeline.detect_objects(image)
                self.context_system.update_object_context(object_detections=visual_detections)
                result["stages"]["vision_processing"] = {
                    "detections": len(visual_detections),
                    "objects": [det.label for det in visual_detections]
                }
            
            # Update context with conversational information
            self.context_system.update_conversational_context(user_input=command_text)
            
            # Stage 1: Multimodal Understanding
            self.update_state(SystemState.PROCESSING)
            # Create a placeholder for multimodal input since we don't have real visual input right now
            class InputPlaceholder:
                def __init__(self, command_text, detections):
                    self.audio_transcription = command_text
                    self.visual_detections = detections
                    self.timestamp = time.time()

            input_placeholder = InputPlaceholder(command_text, [])
            understanding = self.multimodal_processor._generate_understanding(input_placeholder)
            result["stages"]["multimodal_understanding"] = understanding.__dict__
            
            # Stage 2: Planning
            self.update_state(SystemState.PLANNING)
            llm_response = self.llm_planner.generate_plan(
                command=command_text,
                robot_capabilities=self.robot_capabilities,
                environment_context=self._get_environment_context()
            )
            
            if not llm_response.success:
                result["errors"].append(f"Planning failed: {llm_response.error_message}")
                return result
            
            result["stages"]["planning"] = {
                "steps": len(llm_response.plan.steps),
                "confidence": llm_response.plan.confidence,
                "reasoning": llm_response.plan.reasoning,
                "estimated_duration": llm_response.plan.estimated_duration,
                "safety_score": llm_response.plan.safety_score
            }
            result["plan_confidence"] = llm_response.plan.confidence
            
            # Safety validation
            if llm_response.plan.safety_score < 0.5:
                result["errors"].append("Plan safety score too low")
                result["execution_blocked"] = True
                return result
            
            # Stage 3: Action Generation
            control_commands = []
            for action_step in llm_response.plan.steps:
                commands = self.command_generator._generate_control_commands(action_step)
                control_commands.extend(commands)
            
            result["stages"]["action_generation"] = {
                "commands_generated": len(control_commands)
            }
            
            # Stage 4: Execution
            self.update_state(SystemState.EXECUTING)
            
            # For simulation, we'll just sleep to represent execution time
            total_execution_time = sum(cmd.get("duration", 0.5) for cmd in control_commands)
            time.sleep(min(total_execution_time, 3.0))  # Cap execution time for simulation
            
            # Simulate execution success/failure based on plan confidence
            execution_success = np.random.random() < llm_response.plan.confidence
            
            result["stages"]["execution"] = {
                "expected_duration": total_execution_time,
                "success": execution_success
            }
            
            if execution_success:
                result["success"] = True
                self.metrics.commands_processed += 1
                self.metrics.execution_success_rate = (
                    (self.metrics.execution_success_rate * (self.metrics.commands_processed - 1) + 1.0) /
                    self.metrics.commands_processed
                )
            else:
                result["errors"].append("Execution failed")
                self.metrics.errors_encountered += 1
        
        except Exception as e:
            result["errors"].append(f"Processing error: {str(e)}")
            self.metrics.errors_encountered += 1
            self.logger.error(f"Error processing command: {e}")
        finally:
            result["execution_time"] = time.time() - start_time
            self.metrics.average_response_time = (
                (self.metrics.average_response_time * (self.metrics.commands_processed - 1 if self.metrics.commands_processed > 0 else 0) + result["execution_time"]) /
                (self.metrics.commands_processed if self.metrics.commands_processed > 0 else 1)
            )
            self.update_state(SystemState.IDLE)
        
        # Notify of command completion
        self._notify_command_complete(result)
        
        return result
    
    def process_real_time_command(self, audio_duration: int = 5, include_vision: bool = True) -> Dict[str, Any]:
        """
        Process a command from real-time audio input with optional vision.
        
        Args:
            audio_duration: Duration to record audio for
            include_vision: Whether to include visual processing
            
        Returns:
            Dictionary with processing results
        """
        self.update_state(SystemState.LISTENING)
        
        try:
            # Record audio
            transcription = self.speech_recognizer.transcribe_from_microphone(duration=audio_duration)
            
            if not transcription.strip():
                return {
                    "success": False,
                    "error": "No speech detected",
                    "command": "",
                    "execution_time": 0.0
                }
            
            # Optionally get visual input
            image = None
            if include_vision:
                # In a real implementation, this would capture from robot's camera
                # For simulation, we'll create a test image
                image = 255 * np.ones((480, 640, 3), dtype=np.uint8)
                import cv2
                cv2.rectangle(image, (100, 100), (200, 200), (0, 255, 0), -1)  # Green rectangle
                cv2.circle(image, (300, 150), 50, (255, 0, 0), -1)  # Blue circle
                cv2.rectangle(image, (400, 200), (500, 300), (0, 0, 255), -1)  # Red rectangle
            
            # Process the command with full pipeline
            result = self.process_command(transcription, image)
            result["transcription"] = transcription
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in real-time processing: {e}")
            return {
                "success": False,
                "error": str(e),
                "command": "",
                "execution_time": 0.0
            }
    
    def _get_environment_context(self) -> Dict[str, Any]:
        """Get environment context for planning."""
        # Get recent context from context system
        recent_context = self.context_system.get_context_for_understanding()
        
        # Create a simplified environment context
        context = {
            "room_layout": "unknown",
            "detected_objects": getattr(recent_context.get("object", None), "salient_objects", []),
            "robot_position": getattr(recent_context.get("spatial", None), "robot_position", [0, 0, 0]),
            "object_positions": {}
        }
        
        # Add object positions if available
        if hasattr(recent_context.get("object", None), "object_properties"):
            for obj_id, props in getattr(recent_context.get("object"), "object_properties", {}).items():
                context["object_positions"][obj_id] = props.get("bbox", [0, 0, 0, 0])
        
        return context
    
    
    def activate_emergency_stop(self):
        """Activate emergency stop, halting all robot motion."""
        self.emergency_stop_active = True
        self.update_state(SystemState.SAFETY_LOCKOUT)
        self.logger.warning("Emergency stop activated")
    
    def deactivate_emergency_stop(self):
        """Deactivate emergency stop, allowing normal operation."""
        self.emergency_stop_active = False
        self.update_state(SystemState.IDLE)
        self.logger.info("Emergency stop deactivated")
    
    def run_continuous_operation(self, check_interval: float = 1.0):
        """
        Run the system in continuous operation mode.
        
        Args:
            check_interval: Interval to check for commands (seconds)
        """
        self.logger.info("Starting continuous operation mode")
        self.update_state(SystemState.IDLE)
        
        try:
            while True:
                if self.emergency_stop_active:
                    time.sleep(0.1)
                    continue
                
                # In a real implementation, this might check for commands from various sources
                # For this simulation, we'll just wait
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            self.logger.info("Continuous operation interrupted by user")
        except Exception as e:
            self.logger.error(f"Error in continuous operation: {e}")
    
    def run_demo(self):
        """Run a demonstration of the complete VLA system."""
        print("Running Complete VLA System Demo...")
        
        # Demo commands
        demo_commands = [
            "Hello robot",
            "Wave to me",
            "Tell me what you see",
            "Look at the red object"
        ]
        
        for command in demo_commands:
            print(f"\nProcessing: '{command}'")
            result = self.process_command(command)
            
            print(f"Success: {result['success']}")
            if result['errors']:
                print(f"Errors: {result['errors']}")
            print(f"Execution time: {result['execution_time']:.2f}s")
            print(f"Plan confidence: {result.get('plan_confidence', 0):.2f}")
            
            # Pause between commands
            time.sleep(1)
        
        print("\nDemo completed!")


def main():
    """Main function to run the complete VLA system."""
    print("Complete VLA System Integration for Humanoid Robotics")
    print("=" * 65)
    
    # Initialize the VLA system
    vla_system = VLASystemIntegration()
    
    # Run a demonstration
    vla_system.run_demo()
    
    # Show system status
    status = vla_system.get_system_status()
    print(f"\nSystem Status: {status}")
    
    print("\nComplete VLA System Integration operational!")


if __name__ == "__main__":
    main()