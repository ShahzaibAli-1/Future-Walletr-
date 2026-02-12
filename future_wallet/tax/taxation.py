"""
Taxation System
Supports progressive tax brackets and distinction between realized/unrealized gains.
"""

from dataclasses import dataclass, field
from datetime import date
from typing import List, Dict, Optional, Literal
from decimal import Decimal, getcontext
from enum import Enum


getcontext().prec = 28


class GainType(Enum):
    """Types of capital gains."""
    REALIZED_SHORT_TERM = "realized_short_term"  # < 1 year
    REALIZED_LONG_TERM = "realized_long_term"    # >= 1 year
    UNREALIZED = "unrealized"                     # Not yet sold


class IncomeType(Enum):
    """Types of income for tax purposes."""
    ORDINARY = "ordinary"           # Wages, salary
    CAPITAL_GAIN_SHORT = "capital_gain_short"
    CAPITAL_GAIN_LONG = "capital_gain_long"
    DIVIDEND_QUALIFIED = "dividend_qualified"
    DIVIDEND_ORDINARY = "dividend_ordinary"
    INTEREST = "interest"


@dataclass
class TaxBracket:
    """Single tax bracket definition."""
    lower_bound: Decimal
    upper_bound: Optional[Decimal]  # None for top bracket
    rate: Decimal  # Tax rate (0-1)
    
    def contains(self, amount: Decimal) -> bool:
        """Check if amount falls in this bracket."""
        if amount < self.lower_bound:
            return False
        if self.upper_bound is None:
            return True
        return amount <= self.upper_bound
    
    def taxable_amount_in_bracket(self, total_income: Decimal) -> Decimal:
        """Calculate how much of income falls in this bracket."""
        if total_income <= self.lower_bound:
            return Decimal("0")
        
        if self.upper_bound is None:
            return total_income - self.lower_bound
        
        return min(total_income, self.upper_bound) - self.lower_bound


@dataclass
class TaxJurisdiction:
    """Tax jurisdiction with progressive brackets."""
    name: str
    currency: str
    brackets: List[TaxBracket] = field(default_factory=list)
    capital_gains_brackets: List[TaxBracket] = field(default_factory=list)
    
    # Deductions and exemptions
    standard_deduction: Decimal = Decimal("0")
    personal_exemption: Decimal = Decimal("0")
    
    def __post_init__(self):
        """Sort brackets by lower bound."""
        self.brackets.sort(key=lambda b: b.lower_bound)
        self.capital_gains_brackets.sort(key=lambda b: b.lower_bound)


@dataclass
class CapitalGain:
    """Record of a capital gain (or loss)."""
    asset_id: str
    asset_name: str
    purchase_date: date
    sale_date: date
    purchase_price: Decimal
    sale_price: Decimal
    currency: str
    
    @property
    def gain_amount(self) -> Decimal:
        """Calculate gain (can be negative for loss)."""
        return self.sale_price - self.purchase_price
    
    @property
    def holding_period_days(self) -> int:
        """Calculate holding period in days."""
        return (self.sale_date - self.purchase_date).days
    
    @property
    def gain_type(self) -> GainType:
        """Determine if short-term or long-term gain."""
        if self.holding_period_days >= 365:
            return GainType.REALIZED_LONG_TERM
        return GainType.REALIZED_SHORT_TERM


@dataclass
class TaxableIncome:
    """Container for various income types."""
    ordinary_income: Decimal = Decimal("0")
    short_term_capital_gains: Decimal = Decimal("0")
    long_term_capital_gains: Decimal = Decimal("0")
    qualified_dividends: Decimal = Decimal("0")
    ordinary_dividends: Decimal = Decimal("0")
    interest_income: Decimal = Decimal("0")
    
    def total_income(self) -> Decimal:
        """Calculate total income."""
        return (
            self.ordinary_income +
            self.short_term_capital_gains +
            self.long_term_capital_gains +
            self.qualified_dividends +
            self.ordinary_dividends +
            self.interest_income
        )
    
    def ordinary_taxable_income(self) -> Decimal:
        """Income taxed at ordinary rates."""
        return (
            self.ordinary_income +
            self.short_term_capital_gains +
            self.ordinary_dividends +
            self.interest_income
        )
    
    def preferential_income(self) -> Decimal:
        """Income taxed at preferential rates."""
        return (
            self.long_term_capital_gains +
            self.qualified_dividends
        )


@dataclass
class TaxCalculation:
    """Result of tax calculation."""
    jurisdiction: str
    tax_year: int
    
    gross_income: Decimal
    deductions: Decimal
    taxable_income: Decimal
    
    ordinary_tax: Decimal
    capital_gains_tax: Decimal
    total_tax: Decimal
    
    effective_rate: Decimal
    marginal_rate: Decimal
    
    breakdown: Dict[str, Decimal] = field(default_factory=dict)


class TaxEngine:
    """
    Tax calculation engine with support for:
    - Progressive tax brackets
    - Multiple income types
    - Capital gains (realized vs unrealized)
    - Different tax treatments across currencies
    """
    
    def __init__(self):
        """Initialize tax engine."""
        self.jurisdictions: Dict[str, TaxJurisdiction] = {}
        self.capital_gains_history: List[CapitalGain] = []
    
    def register_jurisdiction(self, jurisdiction: TaxJurisdiction) -> None:
        """Register a tax jurisdiction."""
        self.jurisdictions[jurisdiction.name] = jurisdiction
    
    def record_capital_gain(self, gain: CapitalGain) -> None:
        """Record a capital gain for tax purposes."""
        self.capital_gains_history.append(gain)
    
    def calculate_progressive_tax(self,
                                 income: Decimal,
                                 brackets: List[TaxBracket]) -> tuple[Decimal, Decimal]:
        """
        Calculate tax using progressive brackets.
        Returns (total_tax, marginal_rate).
        """
        if income <= 0:
            return Decimal("0"), Decimal("0")
        
        total_tax = Decimal("0")
        marginal_rate = Decimal("0")
        
        for bracket in brackets:
            taxable_in_bracket = bracket.taxable_amount_in_bracket(income)
            
            if taxable_in_bracket > 0:
                total_tax += taxable_in_bracket * bracket.rate
                marginal_rate = bracket.rate
        
        return total_tax, marginal_rate
    
    def calculate_tax(self,
                     income: TaxableIncome,
                     jurisdiction_name: str,
                     tax_year: int) -> TaxCalculation:
        """
        Calculate total tax liability.
        """
        jurisdiction = self.jurisdictions.get(jurisdiction_name)
        if not jurisdiction:
            raise ValueError(f"Jurisdiction {jurisdiction_name} not registered")
        
        gross_income = income.total_income()
        
        # Apply deductions
        deductions = jurisdiction.standard_deduction + jurisdiction.personal_exemption
        taxable_income = max(Decimal("0"), gross_income - deductions)
        
        # Calculate ordinary income tax
        ordinary_taxable = max(Decimal("0"), income.ordinary_taxable_income() - deductions)
        ordinary_tax, marginal_rate = self.calculate_progressive_tax(
            ordinary_taxable,
            jurisdiction.brackets
        )
        
        # Calculate capital gains tax
        preferential_income = income.preferential_income()
        capital_gains_tax = Decimal("0")
        
        if preferential_income > 0 and jurisdiction.capital_gains_brackets:
            capital_gains_tax, _ = self.calculate_progressive_tax(
                preferential_income,
                jurisdiction.capital_gains_brackets
            )
        else:
            # If no special capital gains brackets, tax at ordinary rates
            capital_gains_tax, _ = self.calculate_progressive_tax(
                preferential_income,
                jurisdiction.brackets
            )
        
        total_tax = ordinary_tax + capital_gains_tax
        
        # Calculate effective rate
        effective_rate = (
            total_tax / gross_income if gross_income > 0 else Decimal("0")
        )
        
        # Build breakdown
        breakdown = {
            "ordinary_income": income.ordinary_income,
            "short_term_gains": income.short_term_capital_gains,
            "long_term_gains": income.long_term_capital_gains,
            "qualified_dividends": income.qualified_dividends,
            "ordinary_dividends": income.ordinary_dividends,
            "interest": income.interest_income,
            "deductions": deductions,
            "ordinary_tax": ordinary_tax,
            "capital_gains_tax": capital_gains_tax
        }
        
        return TaxCalculation(
            jurisdiction=jurisdiction_name,
            tax_year=tax_year,
            gross_income=gross_income,
            deductions=deductions,
            taxable_income=taxable_income,
            ordinary_tax=ordinary_tax,
            capital_gains_tax=capital_gains_tax,
            total_tax=total_tax,
            effective_rate=effective_rate,
            marginal_rate=marginal_rate,
            breakdown=breakdown
        )
    
    def get_realized_gains(self,
                          tax_year: int,
                          currency: Optional[str] = None) -> List[CapitalGain]:
        """Get all realized gains for a tax year."""
        gains = []
        
        for gain in self.capital_gains_history:
            if gain.sale_date.year == tax_year:
                if currency is None or gain.currency == currency:
                    gains.append(gain)
        
        return gains
    
    def calculate_capital_gains_summary(self,
                                       tax_year: int,
                                       currency: Optional[str] = None) -> Dict:
        """Calculate summary of capital gains for tax year."""
        gains = self.get_realized_gains(tax_year, currency)
        
        summary = {
            "total_gains": len(gains),
            "short_term_gains": Decimal("0"),
            "long_term_gains": Decimal("0"),
            "short_term_losses": Decimal("0"),
            "long_term_losses": Decimal("0"),
            "net_short_term": Decimal("0"),
            "net_long_term": Decimal("0"),
            "net_total": Decimal("0")
        }
        
        for gain in gains:
            amount = gain.gain_amount
            
            if gain.gain_type == GainType.REALIZED_SHORT_TERM:
                if amount >= 0:
                    summary["short_term_gains"] += amount
                else:
                    summary["short_term_losses"] += abs(amount)
            else:  # Long-term
                if amount >= 0:
                    summary["long_term_gains"] += amount
                else:
                    summary["long_term_losses"] += abs(amount)
        
        summary["net_short_term"] = (
            summary["short_term_gains"] - summary["short_term_losses"]
        )
        summary["net_long_term"] = (
            summary["long_term_gains"] - summary["long_term_losses"]
        )
        summary["net_total"] = (
            summary["net_short_term"] + summary["net_long_term"]
        )
        
        return summary


def create_us_tax_jurisdiction() -> TaxJurisdiction:
    """Create US Federal tax jurisdiction (2024 single filer rates)."""
    return TaxJurisdiction(
        name="US_Federal_Single",
        currency="USD",
        brackets=[
            TaxBracket(Decimal("0"), Decimal("11600"), Decimal("0.10")),
            TaxBracket(Decimal("11600"), Decimal("47150"), Decimal("0.12")),
            TaxBracket(Decimal("47150"), Decimal("100525"), Decimal("0.22")),
            TaxBracket(Decimal("100525"), Decimal("191950"), Decimal("0.24")),
            TaxBracket(Decimal("191950"), Decimal("243725"), Decimal("0.32")),
            TaxBracket(Decimal("243725"), Decimal("609350"), Decimal("0.35")),
            TaxBracket(Decimal("609350"), None, Decimal("0.37"))
        ],
        capital_gains_brackets=[
            TaxBracket(Decimal("0"), Decimal("47025"), Decimal("0.00")),
            TaxBracket(Decimal("47025"), Decimal("518900"), Decimal("0.15")),
            TaxBracket(Decimal("518900"), None, Decimal("0.20"))
        ],
        standard_deduction=Decimal("14600"),
        personal_exemption=Decimal("0")
    )
