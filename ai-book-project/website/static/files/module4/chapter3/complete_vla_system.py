"""
Complete VLA System for Humanoid Robot

This module integrates all components from Modules 1, 2, and 3 into a complete
Vision-Language-Action system ready for deployment on humanoid robots.
"""

import asyncio
import threading
import time
import logging
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from datetime import datetime
import queue

# Import all necessary components
from ..chapter1.whisper_stt import WhisperSpeechRecognizer
from ..chapter1.cv_pipeline import ComputerVisionPipeline
from ..chapter1.multimodal_input_processing import MultimodalInputProcessor
from ..chapter1.context_awareness import ContextAwareness

from ..chapter2.llm_interface import LLMPlanner
from ..chapter2.nl_to_action_mapping import NaturalLanguageActionMapper
from ..chapter2.control_command_generation import ControlCommandGenerator
from ..chapter2.multi_step_processing import MultiStepCommandProcessor

from .vla_system_integration import VLASystemIntegration
from .state_management import StateManager
from .system_monitoring import VLALogger, SystemMonitor
from .error_detection_handling import ErrorManager
from .graceful_degradation import GracefulDegradationManager
from .hri_safety_layer import HRI_SafetyLayer


@dataclass
class SystemConfiguration:
    """Configuration for the complete VLA system."""
    whisper_model_size: str = "base"
    llm_model: str = "gpt-3.5-turbo"
    enable_vision: bool = True
    enable_audio: bool = True
    enable_safety: bool = True
    logging_directory: str = "logs"
    metrics_interval: float = 1.0


class CompleteVLASystem:
    """
    Complete Vision-Language-Action system for humanoid robots that integrates
    all components from the previous chapters into a cohesive, deployable system.
    """
    
    def __init__(self, config: Optional[SystemConfiguration] = None):
        """
        Initialize the complete VLA system.
        
        Args:
            config: Optional system configuration
        """
        self.config = config or SystemConfiguration()
        
        # Initialize all system components
        self.vla_integration = VLASystemIntegration(
            whisper_model_size=self.config.whisper_model_size,
            llm_model=self.config.llm_model
        )
        self.state_manager = StateManager()
        self.logger = VLALogger(self.config.logging_directory)
        self.system_monitor = SystemMonitor(self.logger, self.config.metrics_interval)
        self.error_manager = ErrorManager()
        self.degradation_manager = GracefulDegradationManager()
        self.hri_safety_layer = HRI_SafetyLayer()
        
        # Additional components specific to the complete system
        self.speech_recognizer = WhisperSpeechRecognizer(model_size=self.config.whisper_model_size)
        self.cv_pipeline = ComputerVisionPipeline()
        self.context_system = ContextAwareness(max_history=10)
        self.command_generator = ControlCommandGenerator()
        
        # System state
        self.is_running = False
        self.system_thread = None
        self.command_queue = queue.Queue()
        self.feedback_queue = queue.Queue()
        
        # Callbacks for system events
        self.command_callbacks: List[Callable] = []
        self.safety_callbacks: List[Callable] = []
        self.error_callbacks: List[Callable] = []
        
        # Initialize logging
        self.logger.info("CompleteVLASystem", "System initialized with configuration", {
            "whisper_model_size": self.config.whisper_model_size,
            "llm_model": self.config.llm_model,
            "enable_vision": self.config.enable_vision,
            "enable_audio": self.config.enable_audio,
            "enable_safety": self.config.enable_safety
        })
        
        print("Complete VLA System initialized")
    
    def add_command_callback(self, callback: Callable[[str, Dict[str, Any]], None]):
        """Add a callback to be called when a command is processed."""
        self.command_callbacks.append(callback)
    
    def add_safety_callback(self, callback: Callable[[str], None]):
        """Add a callback to be called when safety events occur."""
        self.safety_callbacks.append(callback)
    
    def add_error_callback(self, callback: Callable[[Any], None]):
        """Add a callback to be called when errors occur."""
        self.error_callbacks.append(callback)
    
    def start_system(self):
        """Start all system components."""
        if self.is_running:
            self.logger.warning("CompleteVLASystem", "System already running")
            return
        
        # Start monitoring
        self.system_monitor.start_monitoring()
        
        # Start the main system loop
        self.is_running = True
        self.system_thread = threading.Thread(target=self._system_loop, daemon=True)
        self.system_thread.start()
        
        self.logger.info("CompleteVLASystem", "System started successfully")
        print("Complete VLA System started")
    
    def stop_system(self):
        """Stop all system components."""
        self.is_running = False
        
        # Stop monitoring
        self.system_monitor.stop_monitoring()
        
        # Wait for system thread to finish
        if self.system_thread:
            self.system_thread.join(timeout=2.0)
        
        self.logger.info("CompleteVLASystem", "System stopped")
        print("Complete VLA System stopped")
    
    def submit_command(self, command: str, source: str = "user") -> str:
        """
        Submit a command for processing by the VLA system.
        
        Args:
            command: The command to process
            source: Source of the command (user, system, etc.)
            
        Returns:
            Task ID for tracking the command
        """
        task_id = f"cmd_{int(time.time() * 1000000)}"
        
        command_task = {
            "task_id": task_id,
            "command": command,
            "source": source,
            "timestamp": time.time()
        }
        
        self.command_queue.put(command_task)
        self.logger.info("CompleteVLASystem", f"Command submitted: {command[:50]}{'...' if len(command) > 50 else ''}", {
            "task_id": task_id,
            "command_source": source
        })
        
        return task_id
    
    def _system_loop(self):
        """Main system loop that processes commands and manages system state."""
        self.logger.info("CompleteVLASystem", "System loop started")
        
        while self.is_running:
            try:
                # Process commands from queue
                if not self.command_queue.empty():
                    command_task = self.command_queue.get(timeout=0.1)
                    self._process_command_task(command_task)
                
                # Perform periodic system maintenance
                self._perform_system_maintenance()
                
                # Sleep briefly to avoid busy waiting
                time.sleep(0.01)
                
            except queue.Empty:
                # Normal case when queue is empty
                continue
            except Exception as e:
                self.logger.error("CompleteVLASystem", f"Error in system loop: {e}")
                time.sleep(0.1)  # Brief pause before continuing
        
        self.logger.info("CompleteVLASystem", "System loop ended")
    
    def _process_command_task(self, task: Dict[str, Any]):
        """Process a single command task."""
        start_time = time.time()
        
        self.logger.info("CompleteVLASystem", f"Processing command task {task['task_id']}", {
            "command": task['command'][:100] + ("..." if len(task['command']) > 100 else ""),
            "source": task['source']
        })
        
        try:
            # Update system state to processing
            self.state_manager.set_system_state(self.state_manager.SystemState.PROCESSING_COMMAND)
            
            # Create a simple image for vision processing (in real system, this would come from robot's camera)
            image = None
            if self.config.enable_vision:
                # For simulation, we'll create a dummy image
                import numpy as np
                image = 255 * np.ones((480, 640, 3), dtype=np.uint8)
                import cv2
                cv2.rectangle(image, (100, 100), (200, 200), (0, 255, 0), -1)  # Green rectangle
                cv2.circle(image, (300, 150), 50, (255, 0, 0), -1)  # Blue circle
                cv2.rectangle(image, (400, 200), (500, 300), (0, 0, 255), -1)  # Red rectangle
            
            # Process the command using the integrated VLA system
            result = self.vla_integration.process_command(task['command'], image)
            
            # Log the result
            processing_time = time.time() - start_time
            self.system_monitor.log_command_processed(task['command'], processing_time, result['success'])
            
            # Notify command callbacks
            for callback in self.command_callbacks:
                try:
                    callback(task['command'], result)
                except Exception as e:
                    self.logger.error("CompleteVLASystem", f"Error in command callback: {e}")
            
            self.logger.info("CompleteVLASystem", f"Command processing completed", {
                "task_id": task['task_id'],
                "success": result['success'],
                "processing_time": processing_time,
                "stages_completed": len(result['stages'])
            })
        
        except Exception as e:
            self.logger.error("CompleteVLASystem", f"Error processing command task {task['task_id']}: {e}")
            
            # Notify error callbacks
            for callback in self.error_callbacks:
                try:
                    callback(e)
                except Exception as cb_e:
                    self.logger.error("CompleteVLASystem", f"Error in error callback: {cb_e}")
        
        finally:
            # Update system state back to ready
            self.state_manager.set_system_state(self.state_manager.SystemState.READY)
    
    def _perform_system_maintenance(self):
        """Perform periodic system maintenance tasks."""
        # Update robot position in safety layer (simulated)
        robot_pos = self.state_manager.robot_position
        self.hri_safety_layer.update_robot_position(robot_pos.x, robot_pos.y, robot_pos.z)
        
        # Check for safety violations
        safety_status = self.hri_safety_layer.get_safety_status()
        if safety_status['max_violation_severity'] != 'normal':
            self.logger.warning("SafetyLayer", f"Safety concern detected: {safety_status['max_violation_severity']}", safety_status)
            
            # Notify safety callbacks
            for callback in self.safety_callbacks:
                try:
                    callback(safety_status['max_violation_severity'])
                except Exception as e:
                    self.logger.error("CompleteVLASystem", f"Error in safety callback: {e}")
        
        # Check system health
        health = self.state_manager.get_system_health()
        if health['safety_status']['battery_safe'] == False:
            self.logger.warning("PowerSystem", "Battery level low", {"battery_level": health['battery_level']})
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get the overall system status."""
        return {
            "is_running": self.is_running,
            "queue_size": self.command_queue.qsize(),
            "vla_status": self.vla_integration.get_system_status(),
            "state_manager_status": self.state_manager.get_system_health(),
            "logger_stats": self.logger.get_log_stats(),
            "monitoring_status": self.system_monitor.get_performance_summary(),
            "safety_status": self.hri_safety_layer.get_safety_status(),
            "timestamp": time.time()
        }
    
    def process_real_time_audio(self, duration: int = 5) -> Dict[str, Any]:
        """
        Process audio from the microphone in real-time.
        
        Args:
            duration: Duration to record audio for (in seconds)
            
        Returns:
            Dictionary with processing results
        """
        if not self.config.enable_audio:
            return {
                "success": False,
                "error": "Audio processing disabled",
                "command": ""
            }
        
        try:
            self.logger.info("CompleteVLASystem", f"Beginning real-time audio processing for {duration}s")
            
            # Record and transcribe audio
            transcription = self.speech_recognizer.transcribe_from_microphone(duration=duration)
            
            if not transcription.strip():
                self.logger.info("CompleteVLASystem", "No speech detected in audio")
                return {
                    "success": False,
                    "error": "No speech detected",
                    "command": ""
                }
            
            self.logger.info("CompleteVLASystem", f"Transcribed audio: {transcription}")
            
            # Submit the transcribed command for processing
            task_id = self.submit_command(transcription, source="audio_input")
            
            return {
                "success": True,
                "command": transcription,
                "task_id": task_id
            }
        
        except Exception as e:
            self.logger.error("CompleteVLASystem", f"Error in real-time audio processing: {e}")
            return {
                "success": False,
                "error": str(e),
                "command": ""
            }
    
    def run_demo(self):
        """Run a demonstration of the complete VLA system."""
        print("Complete VLA System Demo")
        print("=" * 30)
        
        # Add some callbacks to demonstrate functionality
        def command_callback(command, result):
            print(f"Command processed: '{command[:50]}{'...' if len(command) > 50 else ''}' - Success: {result['success']}")
        
        def safety_callback(severity):
            print(f"Safety alert: {severity}")
        
        self.add_command_callback(command_callback)
        self.add_safety_callback(safety_callback)
        
        # Start the system
        self.start_system()
        
        # Submit some demo commands
        demo_commands = [
            "Hello robot",
            "Wave to me",
            "Tell me what you see",
            "Look at the red object"
        ]
        
        print("\nSubmitting demo commands...")
        for command in demo_commands:
            print(f"Submitting: '{command}'")
            self.submit_command(command)
            time.sleep(2)  # Wait between commands
        
        # Try real-time audio processing (simulated)
        print("\nSimulating real-time audio processing...")
        audio_result = self.process_real_time_audio(duration=3)
        if audio_result['success']:
            print(f"Audio command submitted: '{audio_result['command'][:50]}{'...' if len(audio_result['command']) > 50 else ''}'")
        else:
            print(f"Audio processing failed: {audio_result['error']}")
        
        # Wait a bit more to allow commands to process
        time.sleep(5)
        
        # Show system status
        print("\nSystem Status:")
        status = self.get_system_status()
        print(f"  Running: {status['is_running']}")
        print(f"  Command queue: {status['queue_size']}")
        print(f"  Battery level: {status['state_manager_status']['battery_level']:.1%}")
        print(f"  Safety level: {status['safety_status']['max_violation_severity']}")
        
        # Stop the system
        self.stop_system()
        print("\nDemo completed!")


def main():
    """Main function to run the complete VLA system."""
    print("Complete Vision-Language-Action System for Humanoid Robotics")
    print("=" * 65)
    
    # Create system configuration
    config = SystemConfiguration(
        whisper_model_size="base",
        llm_model="gpt-3.5-turbo",
        enable_vision=True,
        enable_audio=True,
        enable_safety=True
    )
    
    # Initialize the complete VLA system
    vla_system = CompleteVLASystem(config)
    
    # Run a demonstration
    vla_system.run_demo()
    
    print("\nComplete VLA System operational!")


if __name__ == "__main__":
    main()