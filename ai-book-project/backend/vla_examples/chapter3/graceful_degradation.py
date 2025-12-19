"""
Graceful Degradation Mechanisms for VLA Systems in Humanoid Robotics

This module implements graceful degradation strategies that allow VLA systems
to maintain functionality when components fail or resources are limited.
"""

import time
import threading
import random
from typing import Dict, Any, List, Optional, Callable, Union
from dataclasses import dataclass
from enum import Enum
import logging


class DegradationLevel(Enum):
    """Levels of system degradation."""
    FULL_FUNCTIONAL = "full_functional"
    PARTIAL_FUNCTIONAL = "partial_functional"
    MINIMAL_FUNCTIONAL = "minimal_functional"
    SAFETY_ONLY = "safety_only"
    SHUTDOWN = "shutdown"


class ComponentType(Enum):
    """Types of system components that can degrade."""
    AUDIO = "audio"
    VISUAL = "visual"
    LANGUAGE = "language"
    PLANNING = "planning"
    EXECUTION = "execution"
    NAVIGATION = "navigation"
    MANIPULATION = "manipulation"
    COMMUNICATION = "communication"
    POWER = "power"


@dataclass
class DegradationState:
    """Represents the degradation state of a component."""
    component: ComponentType
    degradation_level: DegradationLevel
    reason: str
    timestamp: float = time.time()
    performance_factor: float = 1.0  # 1.0 = normal, 0.5 = 50% performance, etc.
    backup_available: bool = True


class GracefulDegradationManager:
    """
    Manages graceful degradation of VLA system components when they fail
    or resources become limited.
    """
    
    def __init__(self):
        """Initialize the degradation manager."""
        self.components: Dict[ComponentType, DegradationState] = {}
        self.degradation_callbacks: Dict[ComponentType, List[Callable]] = {}
        self.system_degradation_level = DegradationLevel.FULL_FUNCTIONAL
        
        # Initialize all components as fully functional
        for comp_type in ComponentType:
            self.components[comp_type] = DegradationState(
                component=comp_type,
                degradation_level=DegradationLevel.FULL_FUNCTIONAL,
                reason="Initial state",
                performance_factor=1.0
            )
        
        # Define degradation strategies
        self.degradation_strategies = {
            ComponentType.AUDIO: self._audio_degradation_strategy,
            ComponentType.VISUAL: self._visual_degradation_strategy,
            ComponentType.LANGUAGE: self._language_degradation_strategy,
            ComponentType.PLANNING: self._planning_degradation_strategy,
            ComponentType.EXECUTION: self._execution_degradation_strategy,
            ComponentType.NAVIGATION: self._navigation_degradation_strategy,
            ComponentType.MANIPULATION: self._manipulation_degradation_strategy,
            ComponentType.COMMUNICATION: self._communication_degradation_strategy,
            ComponentType.POWER: self._power_degradation_strategy,
        }
        
        print("Graceful Degradation Manager initialized")
    
    def register_degradation_callback(self, component_type: ComponentType, callback: Callable):
        """Register a callback to be called when a component degrades."""
        if component_type not in self.degradation_callbacks:
            self.degradation_callbacks[component_type] = []
        self.degradation_callbacks[component_type].append(callback)
    
    def trigger_degradation(self, component_type: ComponentType, 
                          degradation_level: DegradationLevel, 
                          reason: str = "External trigger") -> bool:
        """
        Trigger degradation for a specific component.
        
        Args:
            component_type: The component to degrade
            degradation_level: The level to degrade to
            reason: Reason for the degradation
            
        Returns:
            True if degradation was successful, False otherwise
        """
        if component_type not in self.components:
            print(f"Component {component_type} not found")
            return False
        
        # Log the degradation
        old_state = self.components[component_type]
        print(f"Component {component_type.value} degrading from {old_state.degradation_level.value} to {degradation_level.value}: {reason}")
        
        # Update the component state
        self.components[component_type] = DegradationState(
            component=component_type,
            degradation_level=degradation_level,
            reason=reason,
            timestamp=time.time()
        )
        
        # Apply specific degradation strategy
        strategy = self.degradation_strategies.get(component_type)
        if strategy:
            strategy(degradation_level)
        
        # Update system-wide degradation level
        self._update_system_degradation_level()
        
        # Call any registered callbacks
        if component_type in self.degradation_callbacks:
            for callback in self.degradation_callbacks[component_type]:
                try:
                    callback(component_type, old_state.degradation_level, degradation_level, reason)
                except Exception as e:
                    print(f"Error in degradation callback: {e}")
        
        return True
    
    def trigger_recovery(self, component_type: ComponentType) -> bool:
        """
        Trigger recovery for a degraded component.
        
        Args:
            component_type: The component to recover
            
        Returns:
            True if recovery was successful, False otherwise
        """
        if component_type not in self.components:
            print(f"Component {component_type} not found")
            return False
        
        # Log the recovery
        old_state = self.components[component_type]
        print(f"Component {component_type.value} recovering from {old_state.degradation_level.value} to full functional")
        
        # Update the component state
        self.components[component_type] = DegradationState(
            component=component_type,
            degradation_level=DegradationLevel.FULL_FUNCTIONAL,
            reason="Recovery",
            timestamp=time.time()
        )
        
        # Update system-wide degradation level
        self._update_system_degradation_level()
        
        return True
    
    def _update_system_degradation_level(self):
        """Update the overall system degradation level based on component states."""
        # System degradation is determined by the worst component
        worst_level = DegradationLevel.FULL_FUNCTIONAL
        
        for state in self.components.values():
            if state.degradation_level == DegradationLevel.SHUTDOWN:
                worst_level = DegradationLevel.SHUTDOWN
                break
            elif state.degradation_level == DegradationLevel.SAFETY_ONLY and worst_level != DegradationLevel.SHUTDOWN:
                worst_level = DegradationLevel.SAFETY_ONLY
            elif state.degradation_level == DegradationLevel.MINIMAL_FUNCTIONAL and worst_level not in [DegradationLevel.SHUTDOWN, DegradationLevel.SAFETY_ONLY]:
                worst_level = DegradationLevel.MINIMAL_FUNCTIONAL
            elif state.degradation_level == DegradationLevel.PARTIAL_FUNCTIONAL and worst_level not in [DegradationLevel.SHUTDOWN, DegradationLevel.SAFETY_ONLY, DegradationLevel.MINIMAL_FUNCTIONAL]:
                worst_level = DegradationLevel.PARTIAL_FUNCTIONAL
        
        self.system_degradation_level = worst_level
        print(f"System degradation level updated to: {worst_level.value}")
    
    def _audio_degradation_strategy(self, degradation_level: DegradationLevel):
        """Apply specific degradation strategy for audio component."""
        if degradation_level == DegradationLevel.PARTIAL_FUNCTIONAL:
            print("  - Reducing audio processing quality to save resources")
        elif degradation_level == DegradationLevel.MINIMAL_FUNCTIONAL:
            print("  - Using simplified audio processing, reducing sensitivity")
        elif degradation_level == DegradationLevel.SAFETY_ONLY:
            print("  - Audio processing limited to emergency stop commands only")
        elif degradation_level == DegradationLevel.SHUTDOWN:
            print("  - Audio processing completely disabled")
    
    def _visual_degradation_strategy(self, degradation_level: DegradationLevel):
        """Apply specific degradation strategy for visual component."""
        if degradation_level == DegradationLevel.PARTIAL_FUNCTIONAL:
            print("  - Reducing image resolution and frame rate")
        elif degradation_level == DegradationLevel.MINIMAL_FUNCTIONAL:
            print("  - Using only essential visual processing, reducing detection accuracy")
        elif degradation_level == DegradationLevel.SAFETY_ONLY:
            print("  - Visual processing limited to obstacle detection for navigation safety")
        elif degradation_level == DegradationLevel.SHUTDOWN:
            print("  - Visual processing completely disabled")
    
    def _language_degradation_strategy(self, degradation_level: DegradationLevel):
        """Apply specific degradation strategy for language component."""
        if degradation_level == DegradationLevel.PARTIAL_FUNCTIONAL:
            print("  - Using simpler language models, reducing contextual understanding")
        elif degradation_level == DegradationLevel.MINIMAL_FUNCTIONAL:
            print("  - Using keyword-based understanding instead of full NLU")
        elif degradation_level == DegradationLevel.SAFETY_ONLY:
            print("  - Language processing limited to emergency and safety commands")
        elif degradation_level == DegradationLevel.SHUTDOWN:
            print("  - Language processing completely disabled")
    
    def _planning_degradation_strategy(self, degradation_level: DegradationLevel):
        """Apply specific degradation strategy for planning component."""
        if degradation_level == DegradationLevel.PARTIAL_FUNCTIONAL:
            print("  - Using faster but less optimal planning algorithms")
        elif degradation_level == DegradationLevel.MINIMAL_FUNCTIONAL:
            print("  - Using pre-defined simple action sequences")
        elif degradation_level == DegradationLevel.SAFETY_ONLY:
            print("  - Planning limited to emergency stop and safe position")
        elif degradation_level == DegradationLevel.SHUTDOWN:
            print("  - Planning completely disabled, using only safe default behaviors")
    
    def _execution_degradation_strategy(self, degradation_level: DegradationLevel):
        """Apply specific degradation strategy for execution component."""
        if degradation_level == DegradationLevel.PARTIAL_FUNCTIONAL:
            print("  - Reducing execution speed and precision")
        elif degradation_level == DegradationLevel.MINIMAL_FUNCTIONAL:
            print("  - Using simplified execution with reduced error correction")
        elif degradation_level == DegradationLevel.SAFETY_ONLY:
            print("  - Execution limited to emergency stop and safety behaviors")
        elif degradation_level == DegradationLevel.SHUTDOWN:
            print("  - Execution disabled, robot stops all movement")
    
    def _navigation_degradation_strategy(self, degradation_level: DegradationLevel):
        """Apply specific degradation strategy for navigation component."""
        if degradation_level == DegradationLevel.PARTIAL_FUNCTIONAL:
            print("  - Using simpler navigation algorithms, reducing obstacle avoidance precision")
        elif degradation_level == DegradationLevel.MINIMAL_FUNCTIONAL:
            print("  - Using only basic path following with minimal obstacle detection")
        elif degradation_level == DegradationLevel.SAFETY_ONLY:
            print("  - Navigation limited to return to safe position")
        elif degradation_level == DegradationLevel.SHUTDOWN:
            print("  - Navigation disabled, robot stays in place")
    
    def _manipulation_degradation_strategy(self, degradation_level: DegradationLevel):
        """Apply specific degradation strategy for manipulation component."""
        if degradation_level == DegradationLevel.PARTIAL_FUNCTIONAL:
            print("  - Reducing manipulation precision and speed")
        elif degradation_level == DegradationLevel.MINIMAL_FUNCTIONAL:
            print("  - Using only basic manipulation actions")
        elif degradation_level == DegradationLevel.SAFETY_ONLY:
            print("  - Manipulation limited to safe position and release")
        elif degradation_level == DegradationLevel.SHUTDOWN:
            print("  - Manipulation disabled")
    
    def _communication_degradation_strategy(self, degradation_level: DegradationLevel):
        """Apply specific degradation strategy for communication component."""
        if degradation_level == DegradationLevel.PARTIAL_FUNCTIONAL:
            print("  - Reducing communication frequency and data rate")
        elif degradation_level == DegradationLevel.MINIMAL_FUNCTIONAL:
            print("  - Using only essential safety-related communications")
        elif degradation_level == DegradationLevel.SAFETY_ONLY:
            print("  - Communication limited to emergency alerts")
        elif degradation_level == DegradationLevel.SHUTDOWN:
            print("  - Communication completely disabled")
    
    def _power_degradation_strategy(self, degradation_level: DegradationLevel):
        """Apply specific degradation strategy for power component."""
        if degradation_level == DegradationLevel.PARTIAL_FUNCTIONAL:
            print("  - Reducing non-essential functionality to conserve power")
        elif degradation_level == DegradationLevel.MINIMAL_FUNCTIONAL:
            print("  - Operating only essential systems, reducing performance")
        elif degradation_level == DegradationLevel.SAFETY_ONLY:
            print("  - Power conservation mode, only safety systems active")
        elif degradation_level == DegradationLevel.SHUTDOWN:
            print("  - Preparing for power shutdown")
    
    def calculate_degraded_functionality(self) -> Dict[ComponentType, float]:
        """Calculate the current functionality level of each component."""
        functionality = {}
        
        for comp_type, state in self.components.items():
            if state.degradation_level == DegradationLevel.FULL_FUNCTIONAL:
                functionality[comp_type] = 1.0
            elif state.degradation_level == DegradationLevel.PARTIAL_FUNCTIONAL:
                functionality[comp_type] = 0.6
            elif state.degradation_level == DegradationLevel.MINIMAL_FUNCTIONAL:
                functionality[comp_type] = 0.3
            elif state.degradation_level == DegradationLevel.SAFETY_ONLY:
                functionality[comp_type] = 0.1
            else:  # SHUTDOWN
                functionality[comp_type] = 0.0
        
        return functionality
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get the current status of the degradation management system."""
        functionality = self.calculate_degraded_functionality()
        
        return {
            "system_degradation_level": self.system_degradation_level.value,
            "component_status": {
                comp_type.value: {
                    "degradation_level": state.degradation_level.value,
                    "reason": state.reason,
                    "functionality": functionality[comp_type]
                }
                for comp_type, state in self.components.items()
            },
            "timestamp": time.time()
        }
    
    def should_degrade(self, component_type: ComponentType, reason: str = "") -> bool:
        """Check if a component should be degraded based on current conditions."""
        # This is a simplified check - in real implementation, this would check
        # various system metrics like resource usage, error rates, etc.
        return False  # For demo purposes, return False


class DegradationDemo:
    """Demo class to showcase graceful degradation capabilities."""
    
    def __init__(self):
        self.degradation_manager = GracefulDegradationManager()
        
        # Register a callback to demonstrate callback functionality
        self.degradation_manager.register_degradation_callback(
            ComponentType.VISUAL, 
            self._visual_degradation_callback
        )
    
    def _visual_degradation_callback(self, component_type: ComponentType, 
                                   old_level: DegradationLevel, 
                                   new_level: DegradationLevel, 
                                   reason: str):
        """Callback for visual system degradation."""
        print(f"   >>> Visual system callback: {old_level.value} -> {new_level.value} because '{reason}'")
    
    def run_demo(self):
        """Run a demonstration of graceful degradation."""
        print("Graceful Degradation Demo")
        print("=" * 30)
        
        # Show initial system state
        print("\n1. Initial system state:")
        status = self.degradation_manager.get_system_status()
        print(f"   System degradation level: {status['system_degradation_level']}")
        
        # Show component functionality
        functionality = self.degradation_manager.calculate_degraded_functionality()
        print("   Component functionality:")
        for comp_type, func_level in functionality.items():
            print(f"   - {comp_type.value}: {func_level:.0%}")
        
        # 2. Trigger visual system degradation
        print("\n2. Triggering visual system degradation to minimal functionality:")
        self.degradation_manager.trigger_degradation(
            ComponentType.VISUAL,
            DegradationLevel.MINIMAL_FUNCTIONAL,
            "Camera malfunction detected"
        )
        
        # Check system status after degradation
        status = self.degradation_manager.get_system_status()
        print(f"   System degradation level: {status['system_degradation_level']}")
        print(f"   Visual system functionality: {status['component_status']['visual']['functionality']:.0%}")
        
        # 3. Trigger multiple component degradations
        print("\n3. Triggering multiple component degradations:")
        
        # Audio degradation
        self.degradation_manager.trigger_degradation(
            ComponentType.AUDIO,
            DegradationLevel.PARTIAL_FUNCTIONAL,
            "High background noise"
        )
        
        # Power degradation
        self.degradation_manager.trigger_degradation(
            ComponentType.POWER,
            DegradationLevel.PARTIAL_FUNCTIONAL,
            "Low battery level"
        )
        
        # Check system status
        status = self.degradation_manager.get_system_status()
        print(f"   System degradation level: {status['system_degradation_level']}")
        
        # Show which components are degraded
        print("   Degraded components:")
        for comp, comp_status in status['component_status'].items():
            if comp_status['degradation_level'] != 'full_functional':
                print(f"   - {comp}: {comp_status['degradation_level']} ({comp_status['reason']})")
        
        # 4. Trigger a critical degradation that affects the whole system
        print("\n4. Triggering critical navigation system degradation:")
        self.degradation_manager.trigger_degradation(
            ComponentType.NAVIGATION,
            DegradationLevel.SAFETY_ONLY,
            "Navigation sensors completely failed"
        )
        
        # Check system status - should be at safety only level now
        status = self.degradation_manager.get_system_status()
        print(f"   System degradation level: {status['system_degradation_level']}")
        
        # 5. Demonstrate recovery
        print("\n5. Recovering visual system:")
        self.degradation_manager.trigger_recovery(ComponentType.VISUAL)
        
        # Check system status after recovery
        status = self.degradation_manager.get_system_status()
        print(f"   System degradation level: {status['system_degradation_level']}")
        print(f"   Visual system functionality: {status['component_status']['visual']['functionality']:.0%}")
        
        # 6. Simulate complete system stress test
        print("\n6. Simulating system stress test:")
        
        # Degrade several systems to test coordinated response
        self.degradation_manager.trigger_degradation(
            ComponentType.LANGUAGE,
            DegradationLevel.MINIMAL_FUNCTIONAL,
            "Processing overload"
        )
        
        self.degradation_manager.trigger_degradation(
            ComponentType.PLANNING,
            DegradationLevel.PARTIAL_FUNCTIONAL,
            "Planning taking too long"
        )
        
        # Show final system status
        print("\n7. Final system status:")
        status = self.degradation_manager.get_system_status()
        print(f"   System degradation level: {status['system_degradation_level']}")
        
        print("\n8. Summary of all component statuses:")
        for comp, comp_status in status['component_status'].items():
            print(f"   - {comp}: {comp_status['degradation_level']} ({comp_status['functionality']:.0%} functionality)")
        
        print("\nGraceful Degradation Demo Completed!")


def main():
    """Main function to run degradation demo."""
    demo = DegradationDemo()
    demo.run_demo()


if __name__ == "__main__":
    main()