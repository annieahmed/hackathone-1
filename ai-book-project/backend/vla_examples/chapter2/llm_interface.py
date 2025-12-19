"""
LLM Interface for Humanoid Robot Planning

This module provides an interface to Large Language Models (LLMs)
for generating action plans based on natural language commands.
"""

import os
import json
import time
import requests
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
import openai


@dataclass
class ActionStep:
    """Represents a single step in an action plan."""
    action_type: str  # e.g., "navigate", "grasp", "speak"
    parameters: Dict[str, Any]
    description: str
    priority: int = 1  # 1 = high priority, 10 = low priority


@dataclass
class Plan:
    """Represents a complete action plan."""
    steps: List[ActionStep]
    confidence: float
    reasoning: str
    estimated_duration: float  # in seconds
    safety_score: float  # 0.0 to 1.0, with 1.0 being safest


@dataclass
class LLMResponse:
    """Represents the response from the LLM planning system."""
    plan: Plan
    raw_response: str
    processing_time: float
    success: bool
    error_message: Optional[str] = None


class LLMPlanner:
    """
    An interface to LLMs for generating action plans for humanoid robots.
    Supports both OpenAI API and local open-source models.
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        """
        Initialize the LLM planner.
        
        Args:
            api_key: API key for the LLM service (defaults to OPENAI_API_KEY env var)
            model: Model to use for planning
        """
        self.model = model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")

        if self.api_key:
            # Use OpenAI API
            self.use_openai = True
        else:
            # Use local model (placeholder - in practice, would use HuggingFace transformers)
            self.use_openai = False
            print("Warning: No API key provided. Using local model placeholder (not implemented in this example).")
    
    def generate_plan(self, command: str, robot_capabilities: List[str], 
                      environment_context: Optional[Dict] = None) -> LLMResponse:
        """
        Generate an action plan for the given command.
        
        Args:
            command: Natural language command to execute
            robot_capabilities: List of actions the robot can perform
            environment_context: Context about the current environment
            
        Returns:
            LLMResponse with the generated plan
        """
        start_time = time.time()
        
        # Construct the prompt for the LLM
        prompt = self._construct_planning_prompt(command, robot_capabilities, environment_context)
        
        try:
            if self.use_openai:
                client = openai.OpenAI(api_key=self.api_key)
                response = client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self._get_system_prompt()},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,  # Lower temperature for more consistent planning
                    max_tokens=1000
                )

                raw_response = response.choices[0].message.content
            else:
                # Placeholder for local model implementation
                raw_response = self._local_model_placeholder(prompt)
            
            # Parse the response into a structured plan
            plan = self._parse_llm_response(raw_response)
            
            processing_time = time.time() - start_time
            return LLMResponse(
                plan=plan,
                raw_response=raw_response,
                processing_time=processing_time,
                success=True
            )
        
        except Exception as e:
            processing_time = time.time() - start_time
            return LLMResponse(
                plan=None,
                raw_response="",
                processing_time=processing_time,
                success=False,
                error_message=str(e)
            )
    
    def _construct_planning_prompt(self, command: str, robot_capabilities: List[str], 
                                   environment_context: Optional[Dict]) -> str:
        """
        Construct the prompt for the LLM planning task.
        
        Args:
            command: The human command to process
            robot_capabilities: Actions the robot can perform
            environment_context: Context about the environment
            
        Returns:
            Formatted prompt string
        """
        prompt = f"Human Command: {command}\n\n"
        
        prompt += "Robot Capabilities:\n"
        for capability in robot_capabilities:
            prompt += f"- {capability}\n"
        prompt += "\n"
        
        if environment_context:
            prompt += "Environment Context:\n"
            for key, value in environment_context.items():
                prompt += f"- {key}: {value}\n"
            prompt += "\n"
        
        prompt += (
            "Generate a detailed action plan to fulfill the human command. "
            "Respond in JSON format with the following structure:\n"
            "{\n"
            "  \"reasoning\": \"Explain your planning process\",\n"
            "  \"safety_score\": 0.0 to 1.0 (higher is safer),\n"
            "  \"estimated_duration\": seconds,\n"
            "  \"confidence\": 0.0 to 1.0 (higher is more confident),\n"
            "  \"steps\": [\n"
            "    {\n"
            "      \"action_type\": \"type of action\",\n"
            "      \"parameters\": {\"param\": \"value\"},\n"
            "      \"description\": \"what the action does\",\n"
            "      \"priority\": 1-10 (lower number is higher priority)\n"
            "    }\n"
            "  ]\n"
            "}"
        )
        
        return prompt
    
    def _get_system_prompt(self) -> str:
        """
        Get the system prompt that guides the LLM's behavior.
        
        Returns:
            System prompt string
        """
        return (
            "You are an expert planner for humanoid robots. Your role is to generate "
            "detailed action plans that fulfill human commands while ensuring safety. "
            "Always consider:\n"
            "1. The robot's physical capabilities\n"
            "2. Safety of humans and environment\n"
            "3. Environmental constraints\n"
            "4. Efficient task completion\n"
            "If a command is unsafe or unclear, respond with an appropriate error plan."
        )
    
    def _parse_llm_response(self, response_text: str) -> Plan:
        """
        Parse the LLM response into a structured Plan.
        
        Args:
            response_text: Raw text response from LLM
            
        Returns:
            Structured Plan object
        """
        # Clean the response to extract JSON
        start = response_text.find('{')
        end = response_text.rfind('}') + 1
        
        if start != -1 and end != 0:
            json_str = response_text[start:end]
            try:
                data = json.loads(json_str)
                
                # Validate required fields
                if not all(k in data for k in ['steps', 'confidence', 'reasoning']):
                    raise ValueError("Response missing required fields")
                
                # Create action steps
                steps = []
                for step_data in data['steps']:
                    step = ActionStep(
                        action_type=step_data['action_type'],
                        parameters=step_data.get('parameters', {}),
                        description=step_data['description'],
                        priority=step_data.get('priority', 1)
                    )
                    steps.append(step)
                
                # Create the plan
                plan = Plan(
                    steps=steps,
                    confidence=data['confidence'],
                    reasoning=data['reasoning'],
                    estimated_duration=data.get('estimated_duration', 0.0),
                    safety_score=data.get('safety_score', 0.5)
                )
                
                return plan
            except json.JSONDecodeError:
                pass  # If JSON parsing fails, use fallback
        
        # Fallback: simple response if JSON parsing fails
        return Plan(
            steps=[ActionStep("speak", {"text": "I couldn't understand the command"}, "Report failure", 1)],
            confidence=0.0,
            reasoning="LLM response was not properly formatted",
            estimated_duration=1.0,
            safety_score=1.0
        )
    
    def _local_model_placeholder(self, prompt: str) -> str:
        """
        Placeholder for local model implementation.
        
        Args:
            prompt: The input prompt
            
        Returns:
            Placeholder response
        """
        # This is a placeholder - in a real implementation,
        # this would call a local model using transformers
        return (
            "{\n"
            "  \"reasoning\": \"Using local model placeholder for demonstration\",\n"
            "  \"safety_score\": 0.9,\n"
            "  \"estimated_duration\": 30.0,\n"
            "  \"confidence\": 0.8,\n"
            "  \"steps\": [\n"
            "    {\n"
            "      \"action_type\": \"speak\",\n"
            "      \"parameters\": {\"text\": \"Local model processing: " + prompt[:50] + " (truncated)\"},\n"
            "      \"description\": \"Report command received\",\n"
            "      \"priority\": 1\n"
            "    }\n"
            "  ]\n"
            "}"
        )


# Example usage and testing function
def test_llm_planner():
    """Test the LLM planner with sample commands."""
    print("Testing LLM Planner...")
    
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
    
    # Initialize the planner (using OpenAI API if key is available)
    planner = LLMPlanner()
    
    # Test commands
    test_commands = [
        "Please wave to me",
        "Go to the table and bring me the red cup",
        "Tell me what you see"
    ]
    
    for command in test_commands:
        print(f"\nProcessing command: '{command}'")
        
        response = planner.generate_plan(
            command=command,
            robot_capabilities=capabilities,
            environment_context=env_context
        )
        
        if response.success:
            print(f"Plan generated with {len(response.plan.steps)} steps:")
            print(f"Reasoning: {response.plan.reasoning}")
            print(f"Confidence: {response.plan.confidence:.2f}")
            print(f"Estimated duration: {response.plan.estimated_duration}s")
            print(f"Safety score: {response.plan.safety_score:.2f}")
            
            print("Action steps:")
            for i, step in enumerate(response.plan.steps):
                print(f"  {i+1}. {step.action_type} - {step.description}")
                if step.parameters:
                    print(f"     Parameters: {step.parameters}")
        else:
            print(f"Error: {response.error_message}")
        
        print(f"Processing time: {response.processing_time:.2f}s")


if __name__ == "__main__":
    test_llm_planner()