"""
Credit Scoring System
Gradual scoring model based on debt ratios, payment punctuality, and restructuring events.
"""

from dataclasses import dataclass, field
from datetime import date
from typing import List, Dict, Optional
from decimal import Decimal, getcontext
from enum import Enum


getcontext().prec = 28


class PaymentStatus(Enum):
    """Payment status classifications."""
    ON_TIME = "on_time"
    LATE_1_30 = "late_1_30"
    LATE_31_60 = "late_31_60"
    LATE_61_90 = "late_61_90"
    LATE_90_PLUS = "late_90_plus"
    DEFAULT = "default"


@dataclass
class PaymentRecord:
    """Record of a debt payment."""
    date: date
    debt_id: str
    amount_due: Decimal
    amount_paid: Decimal
    days_late: int
    status: PaymentStatus


@dataclass
class RestructuringEvent:
    """Record of debt restructuring."""
    date: date
    debt_id: str
    original_amount: Decimal
    restructured_amount: Decimal
    reason: str


@dataclass
class CreditScoreComponents:
    """Breakdown of credit score components."""
    base_score: Decimal
    debt_ratio_impact: Decimal
    punctuality_impact: Decimal
    restructuring_impact: Decimal
    history_impact: Decimal
    
    @property
    def total_score(self) -> Decimal:
        """Calculate total credit score."""
        score = (
            self.base_score +
            self.debt_ratio_impact +
            self.punctuality_impact +
            self.restructuring_impact +
            self.history_impact
        )
        
        # Clamp between 300 and 850 (FICO range)
        return max(Decimal("300"), min(Decimal("850"), score))


class CreditScoringEngine:
    """
    Credit scoring engine with gradual evolution model.
    
    Score evolves based on:
    - Debt-to-income ratio
    - Payment punctuality
    - Restructuring events
    - Credit history length
    """
    
    def __init__(self, 
                 initial_score: Decimal = Decimal("300"),
                 base_score: Decimal = Decimal("650")):
        """Initialize credit scoring engine."""
        self.current_score = initial_score
        self.base_score = base_score
        
        # Historical records
        self.payment_history: List[PaymentRecord] = []
        self.restructuring_events: List[RestructuringEvent] = []
        
        # Scoring parameters
        self.debt_ratio_thresholds = {
            "excellent": Decimal("0.10"),
            "good": Decimal("0.30"),
            "fair": Decimal("0.50"),
            "poor": Decimal("0.70")
        }
        
        self.punctuality_weights = {
            PaymentStatus.ON_TIME: Decimal("2.0"),
            PaymentStatus.LATE_1_30: Decimal("-5.0"),
            PaymentStatus.LATE_31_60: Decimal("-15.0"),
            PaymentStatus.LATE_61_90: Decimal("-30.0"),
            PaymentStatus.LATE_90_PLUS: Decimal("-50.0"),
            PaymentStatus.DEFAULT: Decimal("-100.0")
        }
    
    def record_payment(self, payment: PaymentRecord) -> None:
        """Record a payment and update score."""
        self.payment_history.append(payment)
        self._update_score()
    
    def record_restructuring(self, event: RestructuringEvent) -> None:
        """Record a restructuring event and update score."""
        self.restructuring_events.append(event)
        self._update_score()
    
    def calculate_debt_ratio_impact(self, 
                                    total_debt: Decimal,
                                    total_income: Decimal) -> Decimal:
        """
        Calculate credit score impact from debt ratio.
        
        Debt ratio = Total Debt / Annual Income
        """
        if total_income <= 0:
            return Decimal("-100")  # No income is very bad
        
        debt_ratio = total_debt / total_income
        
        if debt_ratio <= self.debt_ratio_thresholds["excellent"]:
            return Decimal("50")
        elif debt_ratio <= self.debt_ratio_thresholds["good"]:
            return Decimal("20")
        elif debt_ratio <= self.debt_ratio_thresholds["fair"]:
            return Decimal("-10")
        elif debt_ratio <= self.debt_ratio_thresholds["poor"]:
            return Decimal("-40")
        else:
            return Decimal("-80")
    
    def calculate_punctuality_impact(self, lookback_days: int = 365) -> Decimal:
        """
        Calculate credit score impact from payment punctuality.
        
        Looks at recent payment history and weights by recency.
        """
        if not self.payment_history:
            return Decimal("0")
        
        recent_payments = self.payment_history[-lookback_days:]
        
        if not recent_payments:
            return Decimal("0")
        
        # Calculate weighted average
        total_weight = Decimal("0")
        total_impact = Decimal("0")
        
        for i, payment in enumerate(recent_payments):
            # More recent payments have higher weight
            recency_weight = Decimal(str(i + 1)) / Decimal(str(len(recent_payments)))
            status_weight = self.punctuality_weights.get(
                payment.status, 
                Decimal("0")
            )
            
            total_weight += recency_weight
            total_impact += recency_weight * status_weight
        
        if total_weight == 0:
            return Decimal("0")
        
        return total_impact / total_weight
    
    def calculate_restructuring_impact(self, lookback_days: int = 1825) -> Decimal:
        """
        Calculate credit score impact from restructuring events.
        
        Restructuring events are negative but decay over time (5 years).
        """
        if not self.restructuring_events:
            return Decimal("0")
        
        # Get most recent event
        latest_event = self.restructuring_events[-1]
        event_date = latest_event.date
        
        # Base penalty
        base_penalty = Decimal("-50")
        
        # Count total restructurings
        total_restructurings = len(self.restructuring_events)
        multiplier = Decimal(str(min(total_restructurings, 5)))
        
        impact = base_penalty * multiplier
        
        # Decay over time (linear decay over 5 years)
        # This would need current_date parameter in real implementation
        # For now, return full impact
        
        return impact
    
    def calculate_history_impact(self, account_age_days: int) -> Decimal:
        """
        Calculate credit score impact from credit history length.
        
        Longer history is better (up to a point).
        """
        if account_age_days < 180:  # Less than 6 months
            return Decimal("-20")
        elif account_age_days < 365:  # Less than 1 year
            return Decimal("0")
        elif account_age_days < 1095:  # Less than 3 years
            return Decimal("10")
        elif account_age_days < 2555:  # Less than 7 years
            return Decimal("20")
        else:  # 7+ years
            return Decimal("30")
    
    def _update_score(self) -> None:
        """Internal method to recalculate current score."""
        # This is a simplified version
        # In practice, would need more context (income, debt levels, etc.)
        
        punctuality_impact = self.calculate_punctuality_impact()
        restructuring_impact = self.calculate_restructuring_impact()
        
        self.current_score = self.base_score + punctuality_impact + restructuring_impact
        
        # Clamp to valid range
        self.current_score = max(Decimal("300"), min(Decimal("850"), self.current_score))
    
    def get_score(self,
                  total_debt: Decimal,
                  annual_income: Decimal,
                  account_age_days: int) -> CreditScoreComponents:
        """
        Calculate complete credit score with all components.
        """
        components = CreditScoreComponents(
            base_score=self.base_score,
            debt_ratio_impact=self.calculate_debt_ratio_impact(total_debt, annual_income),
            punctuality_impact=self.calculate_punctuality_impact(),
            restructuring_impact=self.calculate_restructuring_impact(),
            history_impact=self.calculate_history_impact(account_age_days)
        )
        
        return components
    
    def get_score_value(self,
                       total_debt: Decimal,
                       annual_income: Decimal,
                       account_age_days: int) -> Decimal:
        """Get just the score value."""
        components = self.get_score(total_debt, annual_income, account_age_days)
        return components.total_score
    
    def get_payment_summary(self, days: int = 365) -> Dict:
        """Get summary of payment history."""
        recent = self.payment_history[-days:] if days else self.payment_history
        
        summary = {
            "total_payments": len(recent),
            "on_time": 0,
            "late": 0,
            "defaults": 0,
            "total_paid": Decimal("0"),
            "total_due": Decimal("0")
        }
        
        for payment in recent:
            summary["total_paid"] += payment.amount_paid
            summary["total_due"] += payment.amount_due
            
            if payment.status == PaymentStatus.ON_TIME:
                summary["on_time"] += 1
            elif payment.status == PaymentStatus.DEFAULT:
                summary["defaults"] += 1
            else:
                summary["late"] += 1
        
        if summary["total_payments"] > 0:
            summary["on_time_rate"] = summary["on_time"] / summary["total_payments"]
        else:
            summary["on_time_rate"] = Decimal("0")
        
        return summary
