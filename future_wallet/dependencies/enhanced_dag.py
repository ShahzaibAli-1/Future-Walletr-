"""
Enhanced Dependency Graph with Dynamic Updates
Supports structural changes during execution without inconsistent states.
"""

from future_wallet.dependencies.dag import (
    DependencyGraph, Component, ComponentType, 
    ComputationEngine, CyclicDependencyError
)
from typing import Dict, List, Set, Optional, Any
from datetime import date
from threading import Lock
import copy


class EnhancedDependencyGraph(DependencyGraph):
    """
    Enhanced dependency graph supporting safe dynamic updates.
    Prevents inconsistent intermediate states during node updates.
    """
    
    def __init__(self):
        """Initialize enhanced dependency graph."""
        super().__init__()
        self._update_lock = Lock()
        self._update_queue: List[Dict[str, Any]] = []
        self._is_executing = False
    
    def begin_execution(self) -> None:
        """Mark start of execution phase."""
        self._is_executing = True
    
    def end_execution(self) -> None:
        """Mark end of execution and apply queued updates."""
        self._is_executing = False
        self._apply_queued_updates()
    
    def safe_add_component(self, component: Component) -> None:
        """
        Safely add component.
        If executing, queue the update.
        """
        with self._update_lock:
            if self._is_executing:
                self._update_queue.append({
                    "action": "add_component",
                    "component": component
                })
            else:
                self.add_component(component)
    
    def safe_remove_component(self, component_id: str) -> None:
        """
        Safely remove component.
        If executing, queue the update.
        """
        with self._update_lock:
            if self._is_executing:
                self._update_queue.append({
                    "action": "remove_component",
                    "component_id": component_id
                })
            else:
                self.remove_component(component_id)
    
    def safe_add_dependency(self, from_id: str, to_id: str) -> None:
        """
        Safely add dependency.
        If executing, queue the update.
        """
        with self._update_lock:
            if self._is_executing:
                self._update_queue.append({
                    "action": "add_dependency",
                    "from_id": from_id,
                    "to_id": to_id
                })
            else:
                self.add_dependency(from_id, to_id)
    
    def _apply_queued_updates(self) -> None:
        """Apply all queued structural changes."""
        with self._update_lock:
            for update in self._update_queue:
                action = update["action"]
                
                try:
                    if action == "add_component":
                        self.add_component(update["component"])
                    elif action == "remove_component":
                        self.remove_component(update["component_id"])
                    elif action == "add_dependency":
                        self.add_dependency(update["from_id"], update["to_id"])
                except Exception as e:
                    print(f"Warning: Failed to apply queued update: {e}")
            
            self._update_queue.clear()
    
    def validate_update(self, 
                       component_to_add: Optional[Component] = None,
                       component_to_remove: Optional[str] = None) -> bool:
        """
        Validate if an update would maintain DAG validity.
        Returns True if update is safe.
        """
        # Create temporary copy
        temp_graph = copy.deepcopy(self)
        
        try:
            if component_to_add:
                temp_graph.add_component(component_to_add)
                for dep in component_to_add.dependencies:
                    if dep in temp_graph.components:
                        temp_graph.add_dependency(component_to_add.id, dep)
            
            if component_to_remove:
                temp_graph.remove_component(component_to_remove)
            
            # Check for cycles
            if temp_graph.has_cycle():
                return False
            
            # Try topological sort
            temp_graph.topological_sort()
            
            return True
            
        except Exception:
            return False
    
    def get_component_impact(self, component_id: str) -> Dict[str, List[str]]:
        """
        Analyze impact of a component.
        Returns dependencies and dependents.
        """
        if component_id not in self.components:
            return {"dependencies": [], "dependents": [], "transitive_impact": []}
        
        dependencies = self.get_dependencies(component_id)
        dependents = self.get_dependents(component_id)
        
        # Get all transitive dependents
        transitive = set()
        to_visit = list(dependents)
        visited = set()
        
        while to_visit:
            current = to_visit.pop()
            if current in visited:
                continue
            
            visited.add(current)
            transitive.add(current)
            
            for dep in self.get_dependents(current):
                to_visit.append(dep)
        
        return {
            "dependencies": dependencies,
            "dependents": dependents,
            "transitive_impact": list(transitive)
        }
