---
sidebar_position: 16
title: Chapter 2 Code Examples
---

# Chapter 2 Code Examples

## Overview

This page provides downloadable source code examples for Chapter 2 of Module 4: Planning & Action Execution. These examples demonstrate how to connect natural language processing to robot action planning and execution, covering LLM-based planning, ROS 2 action execution, and bridging high-level commands with low-level robot control.

## Downloadable Examples

### 1. LLM Interface for Planning
- **File**: `llm_interface.py`
- **Description**: Interface to Large Language Models for generating action plans
- **Usage**: Generate robot action plans from natural language commands

[Download llm_interface.py](/files/module4/chapter2/llm_interface.py)

### 2. Natural Language to Action Mapping
- **File**: `nl_to_action_mapping.py`
- **Description**: Mapping system from natural language commands to robot actions
- **Usage**: Convert human commands to sequences of robot behaviors

[Download nl_to_action_mapping.py](/files/module4/chapter2/nl_to_action_mapping.py)

### 3. ROS 2 Action Server Implementation
- **File**: `action_server.py`
- **Description**: Complete ROS 2 action server for humanoid robot control
- **Usage**: Execute commands received from VLA system

[Download action_server.py](/files/module4/chapter2/action_server.py)

### 4. Humanoid Control Command Generation
- **File**: `control_command_generation.py`
- **Description**: Generate low-level control commands for humanoid robots
- **Usage**: Convert high-level actions to joint positions and movements

[Download control_command_generation.py](/files/module4/chapter2/control_command_generation.py)

### 5. Multi-Step Command Processing
- **File**: `multi_step_processing.py`
- **Description**: Processing system for complex, multi-step commands
- **Usage**: Coordinate multiple robot capabilities for complex tasks

[Download multi_step_processing.py](/files/module4/chapter2/multi_step_processing.py)

### 6. Complete Voice-to-Action Pipeline
- **File**: `complete_voice_to_action_pipeline.py`
- **Description**: Complete integration of all Chapter 2 components
- **Usage**: End-to-end pipeline from voice command to robot action

[Download complete_voice_to_action_pipeline.py](/files/module4/chapter2/complete_voice_to_action_pipeline.py)

## How to Use These Examples

1. Download the Python files to your project directory
2. Ensure you have the required dependencies installed:
   ```bash
   pip install openai opencv-python numpy
   ```
3. For ROS 2 components, ensure you have ROS 2 installed (Humble Hawksbill or later)
4. Run any example file directly:
   ```bash
   python llm_interface.py
   python complete_voice_to_action_pipeline.py
   ```
5. Modify the examples to suit your specific use case

## Requirements

- Python 3.8 or higher
- OpenAI library (for LLM interface)
- OpenCV (for vision components)
- NumPy
- ROS 2 (for action server components)
- Compatible with ROS 2 Humble Hawksbill or later

## Dependencies Installation

To install all required dependencies for these examples:

```bash
pip install openai opencv-python numpy rclpy
```

For ROS 2, follow the official installation guide for your operating system.

## Troubleshooting

If you encounter issues with any of the examples:

1. Make sure all dependencies are installed
2. Check that your Python version is compatible
3. For ROS 2 components, ensure ROS 2 is properly sourced
4. For OpenAI components, verify your API key is set correctly
5. Check that your robot or simulation environment is properly configured

## Integration with Chapter 1

These examples build upon the vision-language components from Chapter 1. For full functionality, you may need to combine these with the Chapter 1 components like speech recognition and computer vision.