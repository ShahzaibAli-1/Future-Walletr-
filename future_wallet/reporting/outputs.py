"""
Output Report Generator
Generates comprehensive simulation output packets with all required metrics.
"""

from dataclasses import dataclass, field
from datetime import date
from typing import List, Dict, Optional, Tuple
from decimal import Decimal
import statistics
from enum import Enum


@dataclass
class FinalityMetrics:
    """Statistical distribution of final state balance."""
    expected_balance: Decimal
    percentile_5th: Decimal
    percentile_95th: Decimal
    median_balance: Decimal
    std_deviation: Decimal


@dataclass
class RiskMetrics:
    """Risk assessment metrics."""
    collapse_probability: Decimal  # Probability of bankruptcy
    collapse_timing_expected: Optional[int] = None  # Expected days to bankruptcy
    collapse_timing_median: Optional[int] = None
    time_to_recovery: Optional[int] = None  # Days to recover from deficit
    max_drawdown: Decimal = Decimal("0")  # Maximum percentage decline


@dataclass
class HealthMetrics:
    """Financial health indicators."""
    financial_vibe: str  # thriving, stable, stressed, critical, collapsed
    pet_state: str  # happy, content, worried, distressed, fainted
    volatility_index: Decimal
    stress_score: Decimal  # 0-100


@dataclass
class ScoreMetrics:
    """Score evolution metrics."""
    final_credit_score: Decimal
    credit_score_change: Decimal
    rsi: Decimal  # Resilience Score Index (0-100)
    rsi_components: Dict[str, Decimal] = field(default_factory=dict)


@dataclass
class AssetMetrics:
    """Asset-related metrics."""
    nav: Decimal  # Net Asset Value
    liquidity_ratio: Decimal  # Liquid assets / total assets
    asset_allocation: Dict[str, Decimal]  # By asset type
    total_assets: Decimal
    total_liabilities: Decimal


@dataclass
class SimulationReport:
    """Complete simulation output report."""
    # Metadata
    report_id: str
    simulation_start: date
    simulation_end: date
    total_days: int
    seed: int
    
    # Core metrics
    finality: FinalityMetrics
    risk: RiskMetrics
    health: HealthMetrics
    scores: ScoreMetrics
    assets: AssetMetrics
    
    # Additional data
    trajectory_summary: Dict[str, any] = field(default_factory=dict)
    warnings: List[str] = field(default_factory=list)
    metadata: Dict[str, any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convert report to dictionary."""
        return {
            "report_id": self.report_id,
            "simulation_period": {
                "start": self.simulation_start.isoformat(),
                "end": self.simulation_end.isoformat(),
                "total_days": self.total_days
            },
            "seed": self.seed,
            "finality": {
                "expected_balance": float(self.finality.expected_balance),
                "percentile_5th": float(self.finality.percentile_5th),
                "percentile_95th": float(self.finality.percentile_95th),
                "median_balance": float(self.finality.median_balance),
                "std_deviation": float(self.finality.std_deviation)
            },
            "risk": {
                "collapse_probability": float(self.risk.collapse_probability),
                "collapse_timing_expected": self.risk.collapse_timing_expected,
                "collapse_timing_median": self.risk.collapse_timing_median,
                "time_to_recovery": self.risk.time_to_recovery,
                "max_drawdown": float(self.risk.max_drawdown)
            },
            "health": {
                "financial_vibe": self.health.financial_vibe,
                "pet_state": self.health.pet_state,
                "volatility_index": float(self.health.volatility_index),
                "stress_score": float(self.health.stress_score)
            },
            "scores": {
                "final_credit_score": float(self.scores.final_credit_score),
                "credit_score_change": float(self.scores.credit_score_change),
                "rsi": float(self.scores.rsi),
                "rsi_components": {k: float(v) for k, v in self.scores.rsi_components.items()}
            },
            "assets": {
                "nav": float(self.assets.nav),
                "liquidity_ratio": float(self.assets.liquidity_ratio),
                "asset_allocation": {k: float(v) for k, v in self.assets.asset_allocation.items()},
                "total_assets": float(self.assets.total_assets),
                "total_liabilities": float(self.assets.total_liabilities)
            },
            "trajectory_summary": self.trajectory_summary,
            "warnings": self.warnings,
            "metadata": self.metadata
        }


class RSICalculator:
    """
    Resilience Score Index (RSI) Calculator.
    Measures ability to withstand and recover from financial shocks.
    """
    
    def calculate_rsi(self,
                     shock_clustering_density: Decimal,
                     recovery_slope: Decimal,
                     liquidity_ratio: Decimal,
                     credit_score: Decimal,
                     max_drawdown: Decimal) -> Tuple[Decimal, Dict[str, Decimal]]:
        """
        Calculate Resilience Score Index (0-100).
        
        Components:
        - Shock resistance (30%): Lower shock clustering = higher score
        - Recovery ability (30%): Faster recovery = higher score
        - Liquidity buffer (20%): Higher liquidity = higher score
        - Credit strength (10%): Better credit = higher score
        - Drawdown control (10%): Lower drawdown = higher score
        """
        # Shock resistance (inverse of clustering)
        # 0 shocks/month = 30, 4+ shocks/month = 0
        shock_score = max(
            Decimal("0"),
            Decimal("30") - (shock_clustering_density * Decimal("7.5"))
        )
        
        # Recovery ability
        # Positive slope up to 1000/day = 30 points
        recovery_score = min(
            Decimal("30"),
            max(Decimal("0"), recovery_slope * Decimal("0.03"))
        )
        
        # Liquidity buffer
        # 0% liquidity = 0, 100% liquidity = 20
        liquidity_score = liquidity_ratio * Decimal("20")
        
        # Credit strength
        # Normalize credit score (300-850) to 0-10
        credit_normalized = (credit_score - Decimal("300")) / Decimal("550")
        credit_score_component = credit_normalized * Decimal("10")
        
        # Drawdown control
        # 0% drawdown = 10, 100%+ drawdown = 0
        drawdown_score = max(
            Decimal("0"),
            Decimal("10") - (max_drawdown * Decimal("10"))
        )
        
        total_rsi = (
            shock_score +
            recovery_score +
            liquidity_score +
            credit_score_component +
            drawdown_score
        )
        
        components = {
            "shock_resistance": shock_score,
            "recovery_ability": recovery_score,
            "liquidity_buffer": liquidity_score,
            "credit_strength": credit_score_component,
            "drawdown_control": drawdown_score
        }
        
        return min(Decimal("100"), max(Decimal("0"), total_rsi)), components


class ReportGenerator:
    """Generates comprehensive simulation reports."""
    
    def __init__(self):
        """Initialize report generator."""
        self.rsi_calculator = RSICalculator()
        self.report_counter = 0
    
    def generate_report(self,
                       simulation_start: date,
                       simulation_end: date,
                       seed: int,
                       states: List,
                       memory_summary: Dict,
                       portfolio_summary: Dict,
                       exchange_rates: Dict[str, Decimal]) -> SimulationReport:
        """
        Generate complete simulation report.
        
        Args:
            states: List of FinancialState objects
            memory_summary: Long-term memory summary
            portfolio_summary: Portfolio summary
            exchange_rates: Currency exchange rates for conversion
        """
        self.report_counter += 1
        report_id = f"report_{self.report_counter:06d}"
        
        # Extract balances over time
        balances = [
            state.net_worth("USD", exchange_rates)
            for state in states
        ]
        
        # Finality metrics
        finality = self._calculate_finality_metrics(balances)
        
        # Risk metrics
        risk = self._calculate_risk_metrics(balances, states)
        
        # Health metrics
        health = self._calculate_health_metrics(
            memory_summary,
            balances
        )
        
        # Score metrics - handle division by zero
        total_value = portfolio_summary.get("total_value", Decimal("0"))
        liquidatable_value = portfolio_summary.get("liquidatable_value", Decimal("0"))
        liquidity_ratio = (
            liquidatable_value / total_value 
            if total_value > 0 
            else Decimal("0")
        )
        
        scores = self._calculate_score_metrics(
            states,
            memory_summary,
            risk.max_drawdown,
            liquidity_ratio
        )
        
        # Asset metrics
        assets = self._calculate_asset_metrics(
            states[-1],
            portfolio_summary,
            exchange_rates
        )
        
        # Trajectory summary
        trajectory = self._calculate_trajectory_summary(balances, states)
        
        # Warnings
        warnings = self._generate_warnings(finality, risk, health, scores, assets)
        
        return SimulationReport(
            report_id=report_id,
            simulation_start=simulation_start,
            simulation_end=simulation_end,
            total_days=len(states),
            seed=seed,
            finality=finality,
            risk=risk,
            health=health,
            scores=scores,
            assets=assets,
            trajectory_summary=trajectory,
            warnings=warnings
        )
    
    def _calculate_finality_metrics(self, balances: List[Decimal]) -> FinalityMetrics:
        """Calculate statistical distribution of final balance."""
        if not balances:
            return FinalityMetrics(
                expected_balance=Decimal("0"),
                percentile_5th=Decimal("0"),
                percentile_95th=Decimal("0"),
                median_balance=Decimal("0"),
                std_deviation=Decimal("0")
            )
        
        float_balances = [float(b) for b in balances]
        
        return FinalityMetrics(
            expected_balance=Decimal(str(statistics.mean(float_balances))),
            percentile_5th=Decimal(str(statistics.quantiles(float_balances, n=20)[0])),
            percentile_95th=Decimal(str(statistics.quantiles(float_balances, n=20)[-1])),
            median_balance=Decimal(str(statistics.median(float_balances))),
            std_deviation=Decimal(str(statistics.stdev(float_balances))) if len(float_balances) > 1 else Decimal("0")
        )
    
    def _calculate_risk_metrics(self, 
                               balances: List[Decimal],
                               states: List) -> RiskMetrics:
        """Calculate risk assessment metrics."""
        # Collapse probability (percentage of time in negative balance)
        negative_days = sum(1 for b in balances if b < 0)
        collapse_prob = Decimal(str(negative_days)) / Decimal(str(len(balances))) if balances else Decimal("0")
        
        # Collapse timing (first occurrence)
        collapse_day = None
        for i, b in enumerate(balances):
            if b < 0:
                collapse_day = i + 1
                break
        
        # Max drawdown
        if not balances:
            max_drawdown = Decimal("0")
        else:
            peak = balances[0]
            max_dd = Decimal("0")
            
            for balance in balances:
                if balance > peak:
                    peak = balance
                else:
                    if peak > 0:
                        drawdown = (peak - balance) / peak
                        max_dd = max(max_dd, drawdown)
            
            max_drawdown = max_dd
        
        return RiskMetrics(
            collapse_probability=collapse_prob,
            collapse_timing_expected=collapse_day,
            collapse_timing_median=collapse_day,
            max_drawdown=max_drawdown
        )
    
    def _calculate_health_metrics(self,
                                  memory_summary: Dict,
                                  balances: List[Decimal]) -> HealthMetrics:
        """Calculate health indicators."""
        # Volatility (std dev / mean)
        if not balances or len(balances) < 2:
            volatility = Decimal("0")
        else:
            float_balances = [float(b) for b in balances]
            mean = statistics.mean(float_balances)
            if mean != 0:
                volatility = Decimal(str(statistics.stdev(float_balances) / abs(mean)))
            else:
                volatility = Decimal("0")
        
        # Stress score from shock clustering
        stress_score = Decimal(str(memory_summary.get("shock_score", 0)))
        
        return HealthMetrics(
            financial_vibe=memory_summary.get("vibe", "stable"),
            pet_state=memory_summary.get("pet_state", "content"),
            volatility_index=volatility,
            stress_score=stress_score
        )
    
    def _calculate_score_metrics(self,
                                states: List,
                                memory_summary: Dict,
                                max_drawdown: Decimal,
                                liquidity_ratio: Decimal) -> ScoreMetrics:
        """Calculate score evolution metrics."""
        initial_score = states[0].credit_score if states else Decimal("700")
        final_score = states[-1].credit_score if states else Decimal("700")
        
        # Calculate RSI
        rsi, rsi_components = self.rsi_calculator.calculate_rsi(
            shock_clustering_density=Decimal(str(memory_summary.get("shock_clustering_density", 0))),
            recovery_slope=Decimal(str(memory_summary.get("recovery_slope", 0) or 0)),
            liquidity_ratio=liquidity_ratio,
            credit_score=final_score,
            max_drawdown=max_drawdown
        )
        
        return ScoreMetrics(
            final_credit_score=final_score,
            credit_score_change=final_score - initial_score,
            rsi=rsi,
            rsi_components=rsi_components
        )
    
    def _calculate_asset_metrics(self,
                                final_state,
                                portfolio_summary: Dict,
                                exchange_rates: Dict[str, Decimal]) -> AssetMetrics:
        """Calculate asset-related metrics."""
        total_assets = Decimal("0")
        
        # Add liquid assets
        for curr, amount in final_state.liquid_assets.items():
            rate = exchange_rates.get(curr, Decimal("1"))
            total_assets += amount * rate
        
        # Add portfolio value
        portfolio_value = portfolio_summary.get("total_value", Decimal("0"))
        total_assets += portfolio_value
        
        # Total liabilities
        total_liabilities = sum(final_state.liabilities.values())
        
        # NAV
        nav = total_assets - total_liabilities
        
        # Liquidity ratio
        liquid_value = portfolio_summary.get("liquidatable_value", Decimal("0"))
        liquidity_ratio = liquid_value / total_assets if total_assets > 0 else Decimal("0")
        
        # Asset allocation (placeholder)
        allocation = {}
        by_type = portfolio_summary.get("by_type", {})
        for asset_type, data in by_type.items():
            allocation[asset_type] = data.get("value", Decimal("0"))
        
        return AssetMetrics(
            nav=nav,
            liquidity_ratio=liquidity_ratio,
            asset_allocation=allocation,
            total_assets=total_assets,
            total_liabilities=total_liabilities
        )
    
    def _calculate_trajectory_summary(self, 
                                     balances: List[Decimal],
                                     states: List) -> Dict:
        """Calculate trajectory summary statistics."""
        if not balances:
            return {}
        
        float_balances = [float(b) for b in balances]
        
        return {
            "starting_balance": float(balances[0]),
            "ending_balance": float(balances[-1]),
            "minimum_balance": float(min(balances)),
            "maximum_balance": float(max(balances)),
            "total_change": float(balances[-1] - balances[0]),
            "total_change_pct": float((balances[-1] - balances[0]) / balances[0] * 100) if balances[0] != 0 else None,
            "average_balance": float(statistics.mean(float_balances))
        }
    
    def _generate_warnings(self,
                          finality: FinalityMetrics,
                          risk: RiskMetrics,
                          health: HealthMetrics,
                          scores: ScoreMetrics,
                          assets: AssetMetrics) -> List[str]:
        """Generate warning messages based on metrics."""
        warnings = []
        
        # Risk warnings
        if risk.collapse_probability > Decimal("0.1"):
            warnings.append(f"High collapse risk: {risk.collapse_probability:.1%} of simulation days in deficit")
        
        if risk.max_drawdown > Decimal("0.5"):
            warnings.append(f"Severe drawdown detected: {risk.max_drawdown:.1%} from peak")
        
        # Health warnings
        if health.financial_vibe in ["critical", "collapsed"]:
            warnings.append(f"Financial health: {health.financial_vibe.upper()}")
        
        if health.stress_score > Decimal("70"):
            warnings.append(f"High stress score: {health.stress_score:.0f}/100")
        
        # Score warnings
        if scores.final_credit_score < Decimal("620"):
            warnings.append(f"Poor credit score: {scores.final_credit_score:.0f}")
        
        if scores.rsi < Decimal("40"):
            warnings.append(f"Low resilience: RSI = {scores.rsi:.0f}/100")
        
        # Asset warnings
        if assets.liquidity_ratio < Decimal("0.1"):
            warnings.append(f"Low liquidity: {assets.liquidity_ratio:.1%} of assets liquid")
        
        if assets.nav < 0:
            warnings.append("Negative net worth")
        
        return warnings
