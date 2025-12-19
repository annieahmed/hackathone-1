"""
Multi-Step Command Processing for Humanoid Robotics

This module handles the processing of complex, multi-step commands that
require coordination of multiple robot capabilities. It manages the
execution of sequences of actions to accomplish complex tasks.
"""

import time
import threading
from typing import Dict, List, Any, Optional, Callable, Tuple
from dataclasses import dataclass
from enum import Enum
import asyncio
from queue import Queue
import logging

# Import components from other chapters
from llm_interface import LLMPlanner, Plan, ActionStep
from nl_to_action_mapping import NaturalLanguageActionMapper
from control_command_generation import ControlCommandGenerator


class TaskStatus(Enum):
    """Status of a multi-step task."""
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class TaskStep:
    """Represents a single step in a multi-step task."""
    step_id: str
    action: ActionStep
    dependencies: List[str]  # IDs of steps that must complete before this one
    priority: int = 1
    timeout: float = 30.0  # seconds
    max_retries: int = 3


@dataclass
class MultiStepTask:
    """Represents a multi-step task."""
    task_id: str
    steps: List[TaskStep]
    status: TaskStatus = TaskStatus.PENDING
    current_step_index: int = 0
    results: Dict[str, Any] = None
    error_message: Optional[str] = None
    start_time: Optional[float] = None
    completion_time: Optional[float] = None


class MultiStepCommandProcessor:
    """
    Processes complex commands that require multiple steps to complete.
    Coordinates the execution of action plans and manages task dependencies.
    """
    
    def __init__(self):
        """Initialize the multi-step command processor."""
        self.active_tasks = {}  # task_id -> MultiStepTask
        self.task_queue = Queue()
        self.is_running = True
        
        # Initialize required components
        self.llm_planner = LLMPlanner()
        self.action_mapper = NaturalLanguageActionMapper()
        self.command_generator = ControlCommandGenerator()
        
        # Task execution thread
        self.executor_thread = threading.Thread(target=self._execution_worker, daemon=True)
        self.executor_thread.start()
        
        self.logger = logging.getLogger(__name__)
    
    def submit_command(self, command: str, robot_capabilities: List[str], 
                      environment_context: Optional[Dict] = None) -> str:
        """
        Submit a command for multi-step processing.
        
        Args:
            command: Natural language command to process
            robot_capabilities: List of capabilities the robot has
            environment_context: Context about the current environment
            
        Returns:
            Task ID for tracking the command
        """
        # Generate a plan using the LLM
        llm_response = self.llm_planner.generate_plan(
            command=command,
            robot_capabilities=robot_capabilities,
            environment_context=environment_context
        )
        
        if not llm_response.success:
            raise Exception(f"Failed to generate plan: {llm_response.error_message}")
        
        # Convert the plan to task steps
        task_steps = self._plan_to_task_steps(llm_response.plan)
        
        # Create a multi-step task
        task_id = f"task_{int(time.time()*1000)}"
        multi_step_task = MultiStepTask(
            task_id=task_id,
            steps=task_steps,
            results={},
            start_time=time.time()
        )
        
        # Add to active tasks and queue for execution
        self.active_tasks[task_id] = multi_step_task
        self.task_queue.put(task_id)
        
        self.logger.info(f"Submitted command '{command}' as task {task_id} with {len(task_steps)} steps")
        
        return task_id
    
    def _plan_to_task_steps(self, plan: Plan) -> List[TaskStep]:
        """Convert a Plan to a list of TaskSteps."""
        task_steps = []
        
        for i, action_step in enumerate(plan.steps):
            step_id = f"step_{i}_{action_step.action_type}"
            task_step = TaskStep(
                step_id=step_id,
                action=action_step,
                dependencies=[],
                priority=action_step.priority,
                timeout=30.0,
                max_retries=3
            )
            task_steps.append(task_step)
        
        return task_steps
    
    def get_task_status(self, task_id: str) -> Optional[MultiStepTask]:
        """
        Get the status of a multi-step task.
        
        Args:
            task_id: ID of the task to check
            
        Returns:
            Task status information, or None if task doesn't exist
        """
        return self.active_tasks.get(task_id)
    
    def cancel_task(self, task_id: str) -> bool:
        """
        Cancel a multi-step task.
        
        Args:
            task_id: ID of the task to cancel
            
        Returns:
            True if task was cancelled, False if not found
        """
        if task_id in self.active_tasks:
            task = self.active_tasks[task_id]
            task.status = TaskStatus.CANCELLED
            task.completion_time = time.time()
            self.logger.info(f"Task {task_id} cancelled")
            return True
        return False
    
    def _execution_worker(self):
        """Worker thread that executes tasks from the queue."""
        while self.is_running:
            try:
                # Get a task from the queue (blocks until available)
                task_id = self.task_queue.get(timeout=1.0)
                
                # Execute the task
                self._execute_task(task_id)
                
                # Mark task as done
                self.task_queue.task_done()
                
            except Exception as e:
                # Handle queue empty exception or other errors
                if "empty" not in str(e).lower():
                    self.logger.error(f"Error in execution worker: {e}")
    
    def _execute_task(self, task_id: str):
        """Execute a single multi-step task."""
        if task_id not in self.active_tasks:
            return
        
        task = self.active_tasks[task_id]
        task.status = TaskStatus.RUNNING
        
        try:
            self.logger.info(f"Starting execution of task {task_id}")
            
            # Execute each step in sequence
            for i, step in enumerate(task.steps):
                if task.status in [TaskStatus.CANCELLED, TaskStatus.FAILED]:
                    break
                
                task.current_step_index = i
                
                self.logger.info(f"Executing step {i+1}/{len(task.steps)}: {step.step_id}")
                
                # Execute the step with retries
                success = self._execute_step_with_retries(step, task.results)
                
                if not success:
                    task.status = TaskStatus.FAILED
                    task.error_message = f"Failed to execute step {step.step_id}"
                    break
            
            # Update final status
            if task.status != TaskStatus.CANCELLED and task.status != TaskStatus.FAILED:
                task.status = TaskStatus.COMPLETED
                task.completion_time = time.time()
                self.logger.info(f"Task {task_id} completed successfully")
        
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error_message = str(e)
            self.logger.error(f"Error executing task {task_id}: {e}")
    
    def _execute_step_with_retries(self, step: TaskStep, results: Dict[str, Any]) -> bool:
        """Execute a single step with retry logic."""
        for attempt in range(step.max_retries):
            try:
                self.logger.info(f"Executing step {step.step_id}, attempt {attempt+1}")
                
                # Generate control command based on action type
                control_commands = self._generate_control_commands(step.action)
                
                # Execute the control commands
                success = self._execute_control_commands(control_commands, step.timeout)
                
                if success:
                    self.logger.info(f"Step {step.step_id} completed successfully on attempt {attempt+1}")
                    return True
                else:
                    self.logger.warning(f"Step {step.step_id} failed on attempt {attempt+1}")
            
            except Exception as e:
                self.logger.error(f"Exception in step {step.step_id}, attempt {attempt+1}: {e}")
            
            if attempt < step.max_retries - 1:
                # Wait before retrying
                time.sleep(1.0)
        
        return False
    
    def _generate_control_commands(self, action_step: ActionStep) -> List[Dict[str, Any]]:
        """Generate low-level control commands for an action step."""
        action_type = action_step.action_type
        params = action_step.parameters
        
        if action_type == "speak":
            return self.command_generator.generate_speak_command(params.get("text", "Hello"))
        elif action_type == "wave":
            return self.command_generator.generate_wave_command(
                params.get("arm", "right"),
                params.get("duration", 2.0)
            )
        elif action_type == "grasp":
            pos = params.get("position", (1.0, 0.0, 0.8))
            return self.command_generator.generate_grasp_command(pos, params.get("hand", "right"))
        elif action_type == "navigate":
            target = params.get("target_location", (1.0, 1.0, 0.0))
            current = params.get("current_position", (0.0, 0.0, 0.0))
            return self.command_generator.generate_navigation_command(target, current)
        elif action_type == "look_at":
            target = params.get("target_position", (1.0, 1.0, 1.0))
            return self.command_generator.generate_look_at_command(target)
        elif action_type == "move":
            direction = params.get("direction", "forward")
            distance = params.get("distance", 1.0)
            return self.command_generator.generate_move_command(direction, distance)
        else:
            # Default: return a command that just logs the unrecognized action
            return [{
                "command_type": "log",
                "message": f"Unrecognized action type: {action_type}",
                "params": params
            }]
    
    def _execute_control_commands(self, commands: List[Dict[str, Any]], timeout: float) -> bool:
        """Execute a sequence of control commands."""
        # In a real implementation, this would interface with the robot's control system
        # For this example, we'll simulate execution
        
        start_time = time.time()
        total_sleep_time = 0
        
        for command in commands:
            elapsed = time.time() - start_time
            if elapsed > timeout:
                self.logger.error(f"Command execution timed out after {elapsed:.1f}s")
                return False
            
            # Simulate command execution time
            command_duration = command.get("duration", 0.5)
            total_sleep_time += command_duration
            
            # For this simulation, we'll just sleep to represent execution time
            time.sleep(min(command_duration, 0.5))  # Cap at 0.5s per command for simulation
        
        # Check if total time exceeds timeout
        if total_sleep_time > timeout:
            self.logger.error(f"Command sequence would exceed timeout of {timeout}s (estimated {total_sleep_time}s)")
            return False
        
        self.logger.info(f"Executed {len(commands)} control commands successfully")
        return True
    
    def cleanup_completed_tasks(self, max_age_minutes: int = 30):
        """Clean up completed tasks that are older than the specified age."""
        current_time = time.time()
        completed_tasks = [
            task_id for task_id, task in self.active_tasks.items()
            if task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]
            and task.completion_time
            and (current_time - task.completion_time) > (max_age_minutes * 60)
        ]
        
        for task_id in completed_tasks:
            del self.active_tasks[task_id]
            self.logger.info(f"Cleaned up old task {task_id}")
    
    def shutdown(self):
        """Shut down the command processor."""
        self.is_running = False
        self.executor_thread.join(timeout=5.0)  # Wait up to 5 seconds for thread to finish


# Example usage and testing function
def test_multi_step_processor():
    """Test the multi-step command processor with sample commands."""
    print("Testing Multi-Step Command Processor...")
    
    processor = MultiStepCommandProcessor()
    
    # Define robot capabilities
    capabilities = [
        "move_forward", "move_backward", "turn_left", "turn_right",
        "wave_hand", "speak", "look_at", "grasp_object", "navigate_to_location"
    ]
    
    # Define a sample environment context
    env_context = {
        "room_layout": "living room with sofa, table, and TV",
        "detected_objects": ["red cup", "blue book", "remote control"],
        "robot_position": "near entrance"
    }
    
    # Test commands
    test_commands = [
        "Wave to me and then tell me what you see",
        "Go to the table and bring me the red cup",
        "Look at the blue book and then wave"
    ]
    
    task_ids = []
    
    for command in test_commands:
        print(f"\nProcessing command: '{command}'")
        
        try:
            task_id = processor.submit_command(
                command=command,
                robot_capabilities=capabilities,
                environment_context=env_context
            )
            
            task_ids.append((task_id, command))
            print(f"Submitted as task: {task_id}")
            
        except Exception as e:
            print(f"Error submitting command: {e}")
    
    # Wait a bit and check status
    time.sleep(2)
    
    for task_id, command in task_ids:
        status = processor.get_task_status(task_id)
        if status:
            print(f"\nTask {task_id} ('{command[:30]}...') status: {status.status.value}")
            print(f"  Current step: {status.current_step_index + 1}/{len(status.steps)}")
            if status.error_message:
                print(f"  Error: {status.error_message}")
        else:
            print(f"\nTask {task_id} not found")
    
    # Clean up and shutdown
    processor.cleanup_completed_tasks()
    processor.shutdown()
    
    print("\nMulti-step command processing tests completed!")


if __name__ == "__main__":
    test_multi_step_processor()