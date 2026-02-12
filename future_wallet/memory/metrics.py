"""
Long-Term Memory & Metrics System
Tracks rolling metrics to influence behavioral evolution.
"""

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import List, Dict, Optional, Tuple
from decimal import Decimal, getcontext
from collections import deque
from enum import Enum


getcontext().prec = 28


class FinancialVibe(Enum):
    """Qualitative financial health indicators."""
    THRIVING = "thriving"
    STABLE = "stable"
    STRESSED = "stressed"
    CRITICAL = "critical"
    COLLAPSED = "collapsed"


class PetState(Enum):
    """Pet state representing financial ecosystem health."""
    HAPPY = "happy"
    CONTENT = "content"
    WORRIED = "worried"
    DISTRESSED = "distressed"
    FAINTED = "fainted"


@dataclass
class FinancialShock:
    """Record of a financial shock event."""
    date: date
    magnitude: Decimal  # Percentage of net worth
    type: str  # "expense", "loss", "liability"
    description: str
    recovery_days: Optional[int] = None


@dataclass
class RollingMetrics:
    """Rolling window metrics for behavioral analysis."""
    window_days: int
    
    # Balance history
    balance_history: deque = field(default_factory=deque)
    
    # Shock history
    shock_history: List[FinancialShock] = field(default_factory=list)
    
    # Deficit periods
    deficit_periods: List[Tuple[date, date]] = field(default_factory=list)
    
    def add_balance(self, date: date, balance: Decimal) -> None:
        """Add balance observation."""
        self.balance_history.append((date, balance))
        
        # Keep only window_days
        while len(self.balance_history) > self.window_days:
            self.balance_history.popleft()
    
    def add_shock(self, shock: FinancialShock) -> None:
        """Record a financial shock."""
        self.shock_history.append(shock)
    
    def start_deficit_period(self, start_date: date) -> None:
        """Mark start of deficit period."""
        if not self.deficit_periods or self.deficit_periods[-1][1] is not None:
            self.deficit_periods.append((start_date, None))
    
    def end_deficit_period(self, end_date: date) -> None:
        """Mark end of deficit period."""
        if self.deficit_periods and self.deficit_periods[-1][1] is None:
            start = self.deficit_periods[-1][0]
            self.deficit_periods[-1] = (start, end_date)


class ShockClusteringAnalyzer:
    """Analyzes frequency and intensity of financial shocks."""
    
    def __init__(self, lookback_days: int = 365):
        """Initialize analyzer."""
        self.lookback_days = lookback_days
    
    def calculate_density(self, 
                         shocks: List[FinancialShock],
                         current_date: date) -> Decimal:
        """
        Calculate shock clustering density.
        Returns shocks per month within lookback period.
        """
        cutoff_date = current_date - timedelta(days=self.lookback_days)
        
        recent_shocks = [
            s for s in shocks 
            if s.date >= cutoff_date and s.date <= current_date
        ]
        
        if not recent_shocks:
            return Decimal("0")
        
        months = Decimal(str(self.lookback_days)) / Decimal("30")
        return Decimal(str(len(recent_shocks))) / months
    
    def calculate_average_magnitude(self,
                                   shocks: List[FinancialShock],
                                   current_date: date) -> Decimal:
        """Calculate average shock magnitude."""
        cutoff_date = current_date - timedelta(days=self.lookback_days)
        
        recent_shocks = [
            s for s in shocks 
            if s.date >= cutoff_date and s.date <= current_date
        ]
        
        if not recent_shocks:
            return Decimal("0")
        
        total = sum(s.magnitude for s in recent_shocks)
        return total / Decimal(str(len(recent_shocks)))
    
    def get_clustering_score(self,
                           shocks: List[FinancialShock],
                           current_date: date) -> Decimal:
        """
        Calculate clustering score (0-100).
        Higher score = more frequent and intense shocks.
        """
        density = self.calculate_density(shocks, current_date)
        avg_magnitude = self.calculate_average_magnitude(shocks, current_date)
        
        # Normalize: 0 shocks/month = 0, 4+ shocks/month = 50
        density_score = min(density * Decimal("12.5"), Decimal("50"))
        
        # Normalize: 0% magnitude = 0, 50%+ magnitude = 50
        magnitude_score = min(avg_magnitude * Decimal("100"), Decimal("50"))
        
        return density_score + magnitude_score


class RecoverySlopeAnalyzer:
    """Analyzes rate of balance restoration after deficits."""
    
    def calculate_recovery_slope(self,
                                balance_history: deque,
                                deficit_start: date,
                                deficit_end: date) -> Optional[Decimal]:
        """
        Calculate recovery slope.
        Returns percentage points per day of balance restoration.
        """
        if not balance_history or len(balance_history) < 2:
            return None
        
        # Find balances at deficit start and end
        start_balance = None
        end_balance = None
        
        for date_val, balance in balance_history:
            if date_val == deficit_start:
                start_balance = balance
            if date_val == deficit_end:
                end_balance = balance
        
        if start_balance is None or end_balance is None:
            return None
        
        # Calculate slope
        days = (deficit_end - deficit_start).days
        if days == 0:
            return None
        
        change = end_balance - start_balance
        slope = change / Decimal(str(days))
        
        return slope
    
    def calculate_average_recovery_rate(self,
                                       balance_history: deque,
                                       deficit_periods: List[Tuple[date, date]]) -> Decimal:
        """Calculate average recovery rate across all deficit periods."""
        slopes = []
        
        for start, end in deficit_periods:
            if end is None:  # Ongoing deficit
                continue
            
            slope = self.calculate_recovery_slope(balance_history, start, end)
            if slope is not None:
                slopes.append(slope)
        
        if not slopes:
            return Decimal("0")
        
        return sum(slopes) / Decimal(str(len(slopes)))


class VibeCalculator:
    """Calculates qualitative financial vibe from quantitative metrics."""
    
    def calculate_vibe(self,
                      net_worth: Decimal,
                      liquidity_ratio: Decimal,
                      shock_score: Decimal,
                      credit_score: Decimal,
                      is_in_deficit: bool) -> FinancialVibe:
        """
        Calculate financial vibe based on multiple factors.
        
        Args:
            net_worth: Current net worth
            liquidity_ratio: Liquid assets / total assets
            shock_score: Recent shock clustering (0-100)
            credit_score: Credit score (300-850)
            is_in_deficit: Currently in deficit
        """
        # Collapsed state
        if net_worth < 0:
            return FinancialVibe.COLLAPSED
        
        # Critical state
        if is_in_deficit or shock_score > 70 or credit_score < 500:
            return FinancialVibe.CRITICAL
        
        # Stressed state
        if liquidity_ratio < Decimal("0.2") or shock_score > 50 or credit_score < 620:
            return FinancialVibe.STRESSED
        
        # Thriving state
        if (liquidity_ratio > Decimal("0.5") and 
            shock_score < 20 and 
            credit_score > 740 and
            net_worth > Decimal("100000")):
            return FinancialVibe.THRIVING
        
        # Default: Stable
        return FinancialVibe.STABLE
    
    def calculate_pet_state(self, vibe: FinancialVibe) -> PetState:
        """Map financial vibe to pet state."""
        mapping = {
            FinancialVibe.THRIVING: PetState.HAPPY,
            FinancialVibe.STABLE: PetState.CONTENT,
            FinancialVibe.STRESSED: PetState.WORRIED,
            FinancialVibe.CRITICAL: PetState.DISTRESSED,
            FinancialVibe.COLLAPSED: PetState.FAINTED
        }
        return mapping.get(vibe, PetState.CONTENT)


class LongTermMemory:
    """
    Long-term memory system for behavioral evolution.
    Maintains rolling metrics and calculates derived indicators.
    """
    
    def __init__(self, window_days: int = 365):
        """Initialize long-term memory."""
        self.window_days = window_days
        self.metrics = RollingMetrics(window_days)
        
        self.shock_analyzer = ShockClusteringAnalyzer(window_days)
        self.recovery_analyzer = RecoverySlopeAnalyzer()
        self.vibe_calculator = VibeCalculator()
        
        # Current state
        self.current_vibe = FinancialVibe.STABLE
        self.current_pet_state = PetState.CONTENT
        self.is_in_deficit = False
    
    def update(self,
               current_date: date,
               net_worth: Decimal,
               liquidity_ratio: Decimal,
               credit_score: Decimal) -> None:
        """Update memory with new observations."""
        # Update balance history
        self.metrics.add_balance(current_date, net_worth)
        
        # Check for deficit transitions
        if net_worth < 0 and not self.is_in_deficit:
            self.metrics.start_deficit_period(current_date)
            self.is_in_deficit = True
        elif net_worth >= 0 and self.is_in_deficit:
            self.metrics.end_deficit_period(current_date)
            self.is_in_deficit = False
        
        # Calculate shock score
        shock_score = self.shock_analyzer.get_clustering_score(
            self.metrics.shock_history,
            current_date
        )
        
        # Calculate vibe
        self.current_vibe = self.vibe_calculator.calculate_vibe(
            net_worth,
            liquidity_ratio,
            shock_score,
            credit_score,
            self.is_in_deficit
        )
        
        self.current_pet_state = self.vibe_calculator.calculate_pet_state(
            self.current_vibe
        )
    
    def record_shock(self, shock: FinancialShock) -> None:
        """Record a financial shock event."""
        self.metrics.add_shock(shock)
    
    def get_shock_clustering_density(self, current_date: date) -> Decimal:
        """Get shock clustering density (shocks per month)."""
        return self.shock_analyzer.calculate_density(
            self.metrics.shock_history,
            current_date
        )
    
    def get_recovery_slope(self) -> Decimal:
        """Get average recovery slope."""
        return self.recovery_analyzer.calculate_average_recovery_rate(
            self.metrics.balance_history,
            self.metrics.deficit_periods
        )
    
    def get_summary(self, current_date: date) -> Dict:
        """Get comprehensive memory summary."""
        shock_density = self.get_shock_clustering_density(current_date)
        recovery_slope = self.get_recovery_slope()
        
        shock_score = self.shock_analyzer.get_clustering_score(
            self.metrics.shock_history,
            current_date
        )
        
        return {
            "vibe": self.current_vibe.value,
            "pet_state": self.current_pet_state.value,
            "shock_clustering_density": float(shock_density),
            "recovery_slope": float(recovery_slope) if recovery_slope else None,
            "shock_score": float(shock_score),
            "total_shocks": len(self.metrics.shock_history),
            "deficit_periods": len(self.metrics.deficit_periods),
            "is_in_deficit": self.is_in_deficit
        }
