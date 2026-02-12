"""
Future Wallet Core Engine
Implements deterministic financial state evolution with daily granularity.
"""

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Dict, List, Optional, Any
from decimal import Decimal, getcontext
import random


# Set decimal precision for financial calculations
getcontext().prec = 28


@dataclass
class SimulationConfig:
    """Configuration for simulation parameters."""
    start_date: date
    end_date: date
    seed: int
    base_currency: str = "USD"
    
    def __post_init__(self):
        """Validate configuration."""
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        
    @property
    def total_days(self) -> int:
        """Calculate total simulation days."""
        return (self.end_date - self.start_date).days + 1


@dataclass
class FinancialState:
    """Represents the economic state at a specific point in time."""
    date: date
    liquid_assets: Dict[str, Decimal] = field(default_factory=dict)
    illiquid_assets: Dict[str, Decimal] = field(default_factory=dict)
    liabilities: Dict[str, Decimal] = field(default_factory=dict)
    credit_score: Decimal = Decimal("0")
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def net_worth(self, currency: str, exchange_rates: Dict[str, Decimal]) -> Decimal:
        """Calculate net worth in specified currency."""
        total_assets = Decimal("0")
        total_liabilities = Decimal("0")
        
        # Sum liquid assets
        for curr, amount in self.liquid_assets.items():
            rate = exchange_rates.get(curr, Decimal("1"))
            total_assets += amount * rate
            
        # Sum illiquid assets
        for curr, amount in self.illiquid_assets.items():
            rate = exchange_rates.get(curr, Decimal("1"))
            total_assets += amount * rate
            
        # Sum liabilities
        for curr, amount in self.liabilities.items():
            rate = exchange_rates.get(curr, Decimal("1"))
            total_liabilities += amount * rate
            
        return total_assets - total_liabilities


class FutureWalletEngine:
    """
    Main engine for financial simulation.
    Ensures deterministic execution with daily granularity.
    """
    
    def __init__(self, config: SimulationConfig):
        """Initialize the engine with configuration."""
        self.config = config
        self.random = random.Random(config.seed)
        self.states: List[FinancialState] = []
        self.current_date = config.start_date
        
    def initialize_state(self, initial_state: FinancialState) -> None:
        """Set the initial financial state."""
        if initial_state.date != self.config.start_date:
            raise ValueError("Initial state date must match simulation start date")
        self.states = [initial_state]
        
    def get_current_state(self) -> Optional[FinancialState]:
        """Retrieve the most recent financial state."""
        return self.states[-1] if self.states else None
    
    def get_state_at_date(self, target_date: date) -> Optional[FinancialState]:
        """Retrieve state at a specific date."""
        for state in self.states:
            if state.date == target_date:
                return state
        return None
    
    def advance_day(self, transactions: Optional[List[Any]] = None) -> FinancialState:
        """
        Advance simulation by one day.
        Process all transactions and state transitions for the day.
        """
        if not self.states:
            raise RuntimeError("Engine not initialized. Call initialize_state() first.")
        
        current_state = self.states[-1]
        next_date = current_state.date + timedelta(days=1)
        
        if next_date > self.config.end_date:
            raise RuntimeError("Simulation end date reached")
        
        # Create new state (deep copy of assets/liabilities)
        new_state = FinancialState(
            date=next_date,
            liquid_assets=current_state.liquid_assets.copy(),
            illiquid_assets=current_state.illiquid_assets.copy(),
            liabilities=current_state.liabilities.copy(),
            credit_score=current_state.credit_score,
            metadata=current_state.metadata.copy()
        )
        
        # Process transactions for this day (to be implemented)
        if transactions:
            for transaction in transactions:
                self._process_transaction(new_state, transaction)
        
        self.states.append(new_state)
        self.current_date = next_date
        
        return new_state
    
    def _process_transaction(self, state: FinancialState, transaction: Any) -> None:
        """Process a single transaction (placeholder for transaction logic)."""
        pass
    
    def run_simulation(self) -> List[FinancialState]:
        """
        Run complete simulation from start to end date.
        Returns all daily states.
        """
        if not self.states:
            raise RuntimeError("Engine not initialized. Call initialize_state() first.")
        
        while self.current_date < self.config.end_date:
            self.advance_day()
        
        return self.states
    
    def get_trajectory(self) -> List[FinancialState]:
        """Return the complete trajectory of financial states."""
        return self.states.copy()
