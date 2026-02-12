"""
Directed Acyclic Graph (DAG) Dependency Resolver
Resolves inter-component dependencies for correct computation order.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Set, Optional, Callable, Any
from enum import Enum
from collections import deque


class ComponentType(Enum):
    """Types of financial components."""
    INCOME = "income"
    EXPENSE = "expense"
    ASSET = "asset"
    LIABILITY = "liability"
    TAX = "tax"
    CREDIT = "credit"
    EXCHANGE_RATE = "exchange_rate"
    CUSTOM = "custom"


@dataclass
class Component:
    """Represents a computational component in the financial model."""
    id: str
    name: str
    component_type: ComponentType
    compute_function: Callable
    dependencies: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __hash__(self):
        return hash(self.id)
    
    def __eq__(self, other):
        if isinstance(other, Component):
            return self.id == other.id
        return False


class CyclicDependencyError(Exception):
    """Raised when a cycle is detected in the dependency graph."""
    pass


class MissingDependencyError(Exception):
    """Raised when a required dependency is not found."""
    pass


class DependencyGraph:
    """
    Manages dependency relationships between components.
    Ensures DAG structure and provides topological ordering.
    """
    
    def __init__(self):
        """Initialize empty dependency graph."""
        self.components: Dict[str, Component] = {}
        self.adjacency_list: Dict[str, Set[str]] = {}
        self.reverse_adjacency_list: Dict[str, Set[str]] = {}
        self._execution_order: Optional[List[str]] = None
        self._is_dirty = True
    
    def add_component(self, component: Component) -> None:
        """Add a component to the graph."""
        if component.id in self.components:
            raise ValueError(f"Component {component.id} already exists")
        
        self.components[component.id] = component
        self.adjacency_list[component.id] = set()
        self.reverse_adjacency_list[component.id] = set()
        self._is_dirty = True
    
    def add_dependency(self, from_id: str, to_id: str) -> None:
        """
        Add dependency: from_id depends on to_id.
        This means to_id must be computed before from_id.
        """
        if from_id not in self.components:
            raise MissingDependencyError(f"Component {from_id} not found")
        if to_id not in self.components:
            raise MissingDependencyError(f"Component {to_id} not found")
        
        # Add edge: from depends on to (so to -> from)
        self.adjacency_list[to_id].add(from_id)
        self.reverse_adjacency_list[from_id].add(to_id)
        
        # Update component's dependency list
        if to_id not in self.components[from_id].dependencies:
            self.components[from_id].dependencies.append(to_id)
        
        self._is_dirty = True
    
    def remove_component(self, component_id: str) -> None:
        """Remove a component from the graph."""
        if component_id not in self.components:
            return
        
        # Remove all edges
        for dependent in self.adjacency_list[component_id]:
            self.reverse_adjacency_list[dependent].discard(component_id)
        
        for dependency in self.reverse_adjacency_list[component_id]:
            self.adjacency_list[dependency].discard(component_id)
        
        # Remove from collections
        del self.components[component_id]
        del self.adjacency_list[component_id]
        del self.reverse_adjacency_list[component_id]
        
        self._is_dirty = True
    
    def has_cycle(self) -> bool:
        """Check if the graph contains a cycle using DFS."""
        visited = set()
        rec_stack = set()
        
        def dfs(node: str) -> bool:
            visited.add(node)
            rec_stack.add(node)
            
            for neighbor in self.adjacency_list.get(node, []):
                if neighbor not in visited:
                    if dfs(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
            
            rec_stack.remove(node)
            return False
        
        for component_id in self.components:
            if component_id not in visited:
                if dfs(component_id):
                    return True
        
        return False
    
    def topological_sort(self) -> List[str]:
        """
        Perform topological sort using Kahn's algorithm.
        Returns ordered list of component IDs.
        """
        # Check for cycles first
        if self.has_cycle():
            raise CyclicDependencyError("Dependency graph contains a cycle")
        
        # Calculate in-degrees
        in_degree = {comp_id: 0 for comp_id in self.components}
        
        for comp_id in self.components:
            for dependent in self.adjacency_list[comp_id]:
                in_degree[dependent] += 1
        
        # Queue of nodes with no dependencies
        queue = deque([comp_id for comp_id, degree in in_degree.items() if degree == 0])
        
        result = []
        
        while queue:
            current = queue.popleft()
            result.append(current)
            
            # Reduce in-degree for dependent nodes
            for dependent in self.adjacency_list[current]:
                in_degree[dependent] -= 1
                if in_degree[dependent] == 0:
                    queue.append(dependent)
        
        # If result doesn't contain all nodes, there's a cycle
        if len(result) != len(self.components):
            raise CyclicDependencyError("Dependency graph contains a cycle")
        
        return result
    
    def get_execution_order(self, force_recompute: bool = False) -> List[str]:
        """
        Get execution order for components.
        Caches result unless graph is modified.
        """
        if self._is_dirty or force_recompute or self._execution_order is None:
            self._execution_order = self.topological_sort()
            self._is_dirty = False
        
        return self._execution_order.copy()
    
    def get_dependencies(self, component_id: str) -> List[str]:
        """Get direct dependencies of a component."""
        if component_id not in self.components:
            raise MissingDependencyError(f"Component {component_id} not found")
        
        return list(self.reverse_adjacency_list[component_id])
    
    def get_dependents(self, component_id: str) -> List[str]:
        """Get components that depend on this component."""
        if component_id not in self.components:
            raise MissingDependencyError(f"Component {component_id} not found")
        
        return list(self.adjacency_list[component_id])
    
    def get_all_dependencies(self, component_id: str) -> Set[str]:
        """Get all dependencies (transitive) of a component."""
        if component_id not in self.components:
            raise MissingDependencyError(f"Component {component_id} not found")
        
        all_deps = set()
        to_visit = deque([component_id])
        visited = set()
        
        while to_visit:
            current = to_visit.popleft()
            if current in visited:
                continue
            
            visited.add(current)
            
            for dep in self.reverse_adjacency_list.get(current, []):
                all_deps.add(dep)
                to_visit.append(dep)
        
        return all_deps
    
    def visualize(self) -> str:
        """Generate text visualization of the dependency graph."""
        lines = ["Dependency Graph:", "=" * 50]
        
        execution_order = self.get_execution_order()
        
        lines.append("\nExecution Order:")
        for i, comp_id in enumerate(execution_order, 1):
            component = self.components[comp_id]
            lines.append(f"{i}. {comp_id} ({component.component_type.value})")
        
        lines.append("\nDependencies:")
        for comp_id in execution_order:
            component = self.components[comp_id]
            deps = self.get_dependencies(comp_id)
            
            if deps:
                dep_str = ", ".join(deps)
                lines.append(f"{comp_id} depends on: {dep_str}")
            else:
                lines.append(f"{comp_id} (no dependencies)")
        
        return "\n".join(lines)


class ComputationEngine:
    """
    Executes components in dependency order.
    Manages state and ensures correct computation sequence.
    """
    
    def __init__(self, dependency_graph: DependencyGraph):
        """Initialize computation engine with dependency graph."""
        self.graph = dependency_graph
        self.state: Dict[str, Any] = {}
        self.execution_results: Dict[str, Any] = {}
    
    def set_state(self, key: str, value: Any) -> None:
        """Set a state variable."""
        self.state[key] = value
    
    def get_state(self, key: str, default: Any = None) -> Any:
        """Get a state variable."""
        return self.state.get(key, default)
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute all components in dependency order.
        Returns dictionary of results.
        """
        execution_order = self.graph.get_execution_order()
        self.execution_results.clear()
        
        # Add kwargs to state
        for key, value in kwargs.items():
            self.state[key] = value
        
        for comp_id in execution_order:
            component = self.graph.components[comp_id]
            
            # Gather dependency results
            dep_results = {}
            for dep_id in component.dependencies:
                if dep_id in self.execution_results:
                    dep_results[dep_id] = self.execution_results[dep_id]
            
            # Execute component
            result = component.compute_function(
                state=self.state,
                dependencies=dep_results,
                **kwargs
            )
            
            self.execution_results[comp_id] = result
            
            # Optionally update state
            if isinstance(result, dict) and "_state_update" in result:
                self.state.update(result["_state_update"])
        
        return self.execution_results.copy()
    
    def execute_component(self, component_id: str, **kwargs) -> Any:
        """
        Execute a single component and its dependencies.
        """
        if component_id not in self.graph.components:
            raise MissingDependencyError(f"Component {component_id} not found")
        
        # Get all dependencies
        all_deps = self.graph.get_all_dependencies(component_id)
        
        # Get execution order for just these components
        relevant_components = all_deps | {component_id}
        
        # Execute in order
        full_order = self.graph.get_execution_order()
        filtered_order = [c for c in full_order if c in relevant_components]
        
        for comp_id in filtered_order:
            component = self.graph.components[comp_id]
            
            dep_results = {}
            for dep_id in component.dependencies:
                if dep_id in self.execution_results:
                    dep_results[dep_id] = self.execution_results[dep_id]
            
            result = component.compute_function(
                state=self.state,
                dependencies=dep_results,
                **kwargs
            )
            
            self.execution_results[comp_id] = result
        
        return self.execution_results[component_id]
