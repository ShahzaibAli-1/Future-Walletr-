"""
Simulation Branching & Snapshot System
Supports state snapshotting, parallel what-if scenarios, and trajectory merging.
"""

from dataclasses import dataclass, field, asdict
from datetime import date
from typing import Dict, List, Optional, Any
from decimal import Decimal
from copy import deepcopy
import json


@dataclass
class Snapshot:
    """Complete state snapshot at a point in time."""
    snapshot_id: str
    timestamp: date
    description: str
    
    # Financial state
    liquid_assets: Dict[str, Decimal]
    illiquid_assets: Dict[str, Decimal]
    liabilities: Dict[str, Decimal]
    credit_score: Decimal
    
    # Portfolio state (asset IDs and values)
    portfolio_assets: Dict[str, Dict[str, Any]]
    
    # Memory state
    memory_state: Dict[str, Any]
    
    # Metadata
    parent_snapshot_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convert snapshot to dictionary."""
        data = {
            "snapshot_id": self.snapshot_id,
            "timestamp": self.timestamp.isoformat(),
            "description": self.description,
            "liquid_assets": {k: str(v) for k, v in self.liquid_assets.items()},
            "illiquid_assets": {k: str(v) for k, v in self.illiquid_assets.items()},
            "liabilities": {k: str(v) for k, v in self.liabilities.items()},
            "credit_score": str(self.credit_score),
            "portfolio_assets": self.portfolio_assets,
            "memory_state": self.memory_state,
            "parent_snapshot_id": self.parent_snapshot_id,
            "metadata": self.metadata
        }
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Snapshot':
        """Create snapshot from dictionary."""
        return cls(
            snapshot_id=data["snapshot_id"],
            timestamp=date.fromisoformat(data["timestamp"]),
            description=data["description"],
            liquid_assets={k: Decimal(v) for k, v in data["liquid_assets"].items()},
            illiquid_assets={k: Decimal(v) for k, v in data["illiquid_assets"].items()},
            liabilities={k: Decimal(v) for k, v in data["liabilities"].items()},
            credit_score=Decimal(data["credit_score"]),
            portfolio_assets=data["portfolio_assets"],
            memory_state=data["memory_state"],
            parent_snapshot_id=data.get("parent_snapshot_id"),
            metadata=data.get("metadata", {})
        )


@dataclass
class Branch:
    """Represents a simulation branch (what-if scenario)."""
    branch_id: str
    name: str
    parent_snapshot_id: str
    start_date: date
    modifications: Dict[str, Any]
    
    # Results
    final_snapshot: Optional[Snapshot] = None
    trajectory: List[Any] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class SnapshotManager:
    """
    Manages snapshots and simulation branches.
    Enables parallel what-if scenario exploration.
    """
    
    def __init__(self):
        """Initialize snapshot manager."""
        self.snapshots: Dict[str, Snapshot] = {}
        self.branches: Dict[str, Branch] = {}
        self.snapshot_counter = 0
        self.branch_counter = 0
    
    def create_snapshot(self,
                       timestamp: date,
                       description: str,
                       liquid_assets: Dict[str, Decimal],
                       illiquid_assets: Dict[str, Decimal],
                       liabilities: Dict[str, Decimal],
                       credit_score: Decimal,
                       portfolio_assets: Dict[str, Dict[str, Any]],
                       memory_state: Dict[str, Any],
                       parent_snapshot_id: Optional[str] = None) -> Snapshot:
        """Create and store a new snapshot."""
        self.snapshot_counter += 1
        snapshot_id = f"snapshot_{self.snapshot_counter:06d}"
        
        snapshot = Snapshot(
            snapshot_id=snapshot_id,
            timestamp=timestamp,
            description=description,
            liquid_assets=deepcopy(liquid_assets),
            illiquid_assets=deepcopy(illiquid_assets),
            liabilities=deepcopy(liabilities),
            credit_score=credit_score,
            portfolio_assets=deepcopy(portfolio_assets),
            memory_state=deepcopy(memory_state),
            parent_snapshot_id=parent_snapshot_id
        )
        
        self.snapshots[snapshot_id] = snapshot
        return snapshot
    
    def get_snapshot(self, snapshot_id: str) -> Optional[Snapshot]:
        """Retrieve a snapshot by ID."""
        return self.snapshots.get(snapshot_id)
    
    def restore_snapshot(self, snapshot_id: str) -> Snapshot:
        """Restore a snapshot (returns deep copy)."""
        snapshot = self.snapshots.get(snapshot_id)
        if not snapshot:
            raise ValueError(f"Snapshot {snapshot_id} not found")
        
        # Return deep copy to prevent modifications
        return Snapshot(
            snapshot_id=snapshot.snapshot_id,
            timestamp=snapshot.timestamp,
            description=snapshot.description,
            liquid_assets=deepcopy(snapshot.liquid_assets),
            illiquid_assets=deepcopy(snapshot.illiquid_assets),
            liabilities=deepcopy(snapshot.liabilities),
            credit_score=snapshot.credit_score,
            portfolio_assets=deepcopy(snapshot.portfolio_assets),
            memory_state=deepcopy(snapshot.memory_state),
            parent_snapshot_id=snapshot.parent_snapshot_id,
            metadata=deepcopy(snapshot.metadata)
        )
    
    def create_branch(self,
                     name: str,
                     parent_snapshot_id: str,
                     modifications: Dict[str, Any]) -> Branch:
        """Create a new simulation branch."""
        if parent_snapshot_id not in self.snapshots:
            raise ValueError(f"Parent snapshot {parent_snapshot_id} not found")
        
        parent = self.snapshots[parent_snapshot_id]
        
        self.branch_counter += 1
        branch_id = f"branch_{self.branch_counter:06d}"
        
        branch = Branch(
            branch_id=branch_id,
            name=name,
            parent_snapshot_id=parent_snapshot_id,
            start_date=parent.timestamp,
            modifications=deepcopy(modifications)
        )
        
        self.branches[branch_id] = branch
        return branch
    
    def get_branch(self, branch_id: str) -> Optional[Branch]:
        """Retrieve a branch by ID."""
        return self.branches.get(branch_id)
    
    def compare_snapshots(self, 
                         snapshot_id_1: str,
                         snapshot_id_2: str) -> Dict[str, Any]:
        """Compare two snapshots and return differences."""
        snap1 = self.snapshots.get(snapshot_id_1)
        snap2 = self.snapshots.get(snapshot_id_2)
        
        if not snap1 or not snap2:
            raise ValueError("One or both snapshots not found")
        
        comparison = {
            "snapshot_1": snapshot_id_1,
            "snapshot_2": snapshot_id_2,
            "time_difference_days": (snap2.timestamp - snap1.timestamp).days,
            "differences": {}
        }
        
        # Compare liquid assets
        liquid_diff = {}
        all_currencies = set(snap1.liquid_assets.keys()) | set(snap2.liquid_assets.keys())
        for curr in all_currencies:
            val1 = snap1.liquid_assets.get(curr, Decimal("0"))
            val2 = snap2.liquid_assets.get(curr, Decimal("0"))
            if val1 != val2:
                liquid_diff[curr] = {
                    "before": float(val1),
                    "after": float(val2),
                    "change": float(val2 - val1),
                    "pct_change": float((val2 - val1) / val1 * 100) if val1 != 0 else None
                }
        
        if liquid_diff:
            comparison["differences"]["liquid_assets"] = liquid_diff
        
        # Compare credit score
        if snap1.credit_score != snap2.credit_score:
            comparison["differences"]["credit_score"] = {
                "before": float(snap1.credit_score),
                "after": float(snap2.credit_score),
                "change": float(snap2.credit_score - snap1.credit_score)
            }
        
        # Compare portfolio size
        portfolio_diff = {
            "before": len(snap1.portfolio_assets),
            "after": len(snap2.portfolio_assets),
            "change": len(snap2.portfolio_assets) - len(snap1.portfolio_assets)
        }
        comparison["differences"]["portfolio_size"] = portfolio_diff
        
        return comparison
    
    def get_snapshot_chain(self, snapshot_id: str) -> List[str]:
        """Get chain of snapshots leading to this snapshot."""
        chain = []
        current_id = snapshot_id
        
        while current_id:
            chain.append(current_id)
            snapshot = self.snapshots.get(current_id)
            if not snapshot:
                break
            current_id = snapshot.parent_snapshot_id
        
        return list(reversed(chain))
    
    def export_snapshot(self, snapshot_id: str, filepath: str) -> None:
        """Export snapshot to JSON file."""
        snapshot = self.snapshots.get(snapshot_id)
        if not snapshot:
            raise ValueError(f"Snapshot {snapshot_id} not found")
        
        with open(filepath, 'w') as f:
            json.dump(snapshot.to_dict(), f, indent=2)
    
    def import_snapshot(self, filepath: str) -> Snapshot:
        """Import snapshot from JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        snapshot = Snapshot.from_dict(data)
        self.snapshots[snapshot.snapshot_id] = snapshot
        return snapshot
    
    def list_snapshots(self, 
                      start_date: Optional[date] = None,
                      end_date: Optional[date] = None) -> List[Snapshot]:
        """List snapshots within date range."""
        snapshots = list(self.snapshots.values())
        
        if start_date:
            snapshots = [s for s in snapshots if s.timestamp >= start_date]
        
        if end_date:
            snapshots = [s for s in snapshots if s.timestamp <= end_date]
        
        return sorted(snapshots, key=lambda s: s.timestamp)
    
    def clear_old_snapshots(self, before_date: date) -> int:
        """Remove snapshots before specified date."""
        to_remove = [
            sid for sid, snap in self.snapshots.items()
            if snap.timestamp < before_date
        ]
        
        for sid in to_remove:
            del self.snapshots[sid]
        
        return len(to_remove)
