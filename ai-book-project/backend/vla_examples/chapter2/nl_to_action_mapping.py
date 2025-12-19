"""
Natural Language to Action Sequence Mapping for Humanoid Robotics

This module implements mapping from natural language commands to sequences
of robot actions, bridging the gap between high-level human instructions
and low-level robot behaviors.
"""

import re
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum


class ActionType(Enum):
    """Types of actions that the humanoid robot can perform."""
    NAVIGATE = "navigate"
    GRASP = "grasp"
    PLACE = "place"
    SPEAK = "speak"
    WAVE = "wave"
    LOOK_AT = "look_at"
    TURN = "turn"
    MOVE = "move"
    DETECT = "detect"


@dataclass
class Action:
    """Represents a single robot action."""
    action_type: ActionType
    parameters: Dict[str, Any]
    description: str
    priority: int = 1


@dataclass
class MappingResult:
    """Result of the natural language to action mapping."""
    actions: List[Action]
    confidence: float  # 0.0 to 1.0
    recognized_entities: List[str]
    mapping_reasoning: str


class NaturalLanguageActionMapper:
    """
    Maps natural language commands to sequences of robot actions.
    Uses rule-based and pattern-matching approaches to interpret commands.
    """
    
    def __init__(self):
        """Initialize the action mapper with known patterns and mappings."""
        # Define action patterns with regex
        self.patterns = {
            ActionType.SPEAK: [
                (r'say\s+(.+)', self._map_speak),
                (r'tell\s+(.+)', self._map_speak),
                (r'repeat\s+(.+)', self._map_speak),
            ],
            ActionType.NAVIGATE: [
                (r'go\s+to\s+(.+)', self._map_navigate),
                (r'walk\s+to\s+(.+)', self._map_navigate),
                (r'move\s+to\s+(.+)', self._map_navigate),
                (r'go\s+(forward|backward|left|right)', self._map_move_direction),
            ],
            ActionType.GRASP: [
                (r'pick\s+up\s+(.+)', self._map_grasp),
                (r'take\s+(.+)', self._map_grasp),
                (r'grasp\s+(.+)', self._map_grasp),
            ],
            ActionType.WAVE: [
                (r'wave', self._map_wave),
                (r'wave\s+to', self._map_wave),
                (r'hello', self._map_wave),  # Imply waving for hello
            ],
            ActionType.LOOK_AT: [
                (r'look\s+at\s+(.+)', self._map_look_at),
                (r'focus\s+on\s+(.+)', self._map_look_at),
            ],
        }
        
        # Object synonyms for mapping
        self.object_synonyms = {
            'red cup': ['red cup', 'red mug', 'red drinking cup'],
            'blue book': ['blue book', 'blue textbook', 'blue novel'],
            'table': ['table', 'desk', 'kitchen counter'],
            'chair': ['chair', 'seat', 'stool'],
        }
        
        # Location synonyms
        self.location_synonyms = {
            'kitchen': ['kitchen', 'cooking area', 'dining area'],
            'living room': ['living room', 'lounge', 'sitting room', 'main room'],
            'bedroom': ['bedroom', 'bed room', 'sleeping area'],
        }
    
    def map_command(self, command: str) -> MappingResult:
        """
        Map a natural language command to a sequence of actions.
        
        Args:
            command: Natural language command to map
            
        Returns:
            MappingResult containing the action sequence
        """
        command_lower = command.lower().strip()
        actions = []
        recognized_entities = []
        mapping_reasoning = ""
        
        # Try each action type
        for action_type, pattern_list in self.patterns.items():
            for pattern, mapping_func in pattern_list:
                match = re.search(pattern, command_lower)
                if match:
                    action = mapping_func(match, command)
                    if action:
                        actions.append(action)
                        # Extract entities from the match
                        entity = match.group(1) if len(match.groups()) > 0 else ""
                        if entity:
                            recognized_entities.append(entity)
        
        # If no specific actions were matched, default to speaking
        if not actions:
            actions = [Action(
                action_type=ActionType.SPEAK,
                parameters={"text": f"I don't know how to '{command}'"},
                description="Speak an error message",
                priority=1
            )]
            confidence = 0.3
            mapping_reasoning = "Command not recognized, defaulting to error response"
        else:
            confidence = min(0.9, len(actions) * 0.2 + 0.5)  # Confidence based on number of recognized actions
            mapping_reasoning = f"Recognized {len(actions)} action(s) in command"
        
        # Sort actions by priority
        actions.sort(key=lambda x: x.priority)
        
        return MappingResult(
            actions=actions,
            confidence=confidence,
            recognized_entities=recognized_entities,
            mapping_reasoning=mapping_reasoning
        )
    
    def _map_speak(self, match: re.Match, original_command: str) -> Action:
        """Map a speak command from regex match."""
        text_to_speak = match.group(1)
        return Action(
            action_type=ActionType.SPEAK,
            parameters={"text": text_to_speak},
            description=f"Speak: {text_to_speak}",
            priority=1
        )
    
    def _map_navigate(self, match: re.Match, original_command: str) -> Action:
        """Map a navigation command from regex match."""
        target_location = match.group(1)
        
        # Normalize location using synonyms
        normalized_location = self._normalize_location(target_location)
        
        return Action(
            action_type=ActionType.NAVIGATE,
            parameters={"target_location": normalized_location},
            description=f"Navigate to {normalized_location}",
            priority=2
        )
    
    def _map_grasp(self, match: re.Match, original_command: str) -> Action:
        """Map a grasp command from regex match."""
        target_object = match.group(1)
        
        # Normalize object using synonyms
        normalized_object = self._normalize_object(target_object)
        
        return Action(
            action_type=ActionType.GRASP,
            parameters={"target_object": normalized_object},
            description=f"Grasp {normalized_object}",
            priority=3
        )
    
    def _map_wave(self, match: re.Match, original_command: str) -> Action:
        """Map a wave command from regex match."""
        return Action(
            action_type=ActionType.WAVE,
            parameters={"arm": "right"},
            description="Wave with right arm",
            priority=1
        )
    
    def _map_look_at(self, match: re.Match, original_command: str) -> Action:
        """Map a look-at command from regex match."""
        target = match.group(1)
        return Action(
            action_type=ActionType.LOOK_AT,
            parameters={"target": target},
            description=f"Look at {target}",
            priority=2
        )
    
    def _map_move_direction(self, match: re.Match, original_command: str) -> Action:
        """Map a directional movement command from regex match."""
        direction = match.group(1)
        return Action(
            action_type=ActionType.MOVE,
            parameters={"direction": direction, "distance": 1.0},
            description=f"Move {direction}",
            priority=2
        )
    
    def _normalize_object(self, obj_name: str) -> str:
        """Normalize object name using synonyms."""
        obj_name = obj_name.strip()
        for canonical_name, synonyms in self.object_synonyms.items():
            if any(syn in obj_name for syn in synonyms):
                return canonical_name
        return obj_name  # Return as-is if no synonym found
    
    def _normalize_location(self, loc_name: str) -> str:
        """Normalize location name using synonyms."""
        loc_name = loc_name.strip()
        for canonical_name, synonyms in self.location_synonyms.items():
            if any(syn in loc_name for syn in synonyms):
                return canonical_name
        return loc_name  # Return as-is if no synonym found
    
    def get_supported_commands(self) -> List[str]:
        """Get a list of supported command patterns."""
        commands = []
        for action_type, pattern_list in self.patterns.items():
            for pattern, _ in pattern_list:
                commands.append(f"{action_type.value}: {pattern}")
        return commands


# Example usage and testing function
def test_natural_language_mapper():
    """Test the natural language to action mapper with sample commands."""
    print("Testing Natural Language to Action Mapper...")
    
    mapper = NaturalLanguageActionMapper()
    
    # Test commands
    test_commands = [
        "Please wave to me",
        "Go to the kitchen",
        "Pick up the red cup",
        "Tell me what you see",
        "Look at the blue book",
        "Move forward",
        "I don't understand this command"
    ]
    
    for command in test_commands:
        print(f"\nMapping command: '{command}'")
        
        result = mapper.map_command(command)
        
        print(f"Confidence: {result.confidence:.2f}")
        print(f"Entities recognized: {result.recognized_entities}")
        print(f"Reasoning: {result.mapping_reasoning}")
        print("Generated actions:")
        
        for i, action in enumerate(result.actions):
            print(f"  {i+1}. {action.action_type.value} - {action.description}")
            if action.parameters:
                print(f"     Parameters: {action.parameters}")
    
    print(f"\nSupported command patterns:")
    for cmd in mapper.get_supported_commands():
        print(f"  - {cmd}")


if __name__ == "__main__":
    test_natural_language_mapper()