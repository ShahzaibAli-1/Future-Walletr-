"""
Exchange Rate Management System
Handles multi-currency operations with daily volatility and deterministic conversions.
"""

from dataclasses import dataclass, field
from datetime import date
from typing import Dict, Optional, Callable
from decimal import Decimal, getcontext
import random


getcontext().prec = 28


@dataclass
class ExchangeRate:
    """Single exchange rate with metadata."""
    from_currency: str
    to_currency: str
    rate: Decimal
    date: date
    source: str = "system"


@dataclass
class CurrencyPair:
    """Definition of a currency exchange pair with volatility parameters."""
    from_currency: str
    to_currency: str
    base_rate: Decimal
    volatility: Decimal = Decimal("0.001")  # Daily volatility factor
    
    def __hash__(self):
        return hash((self.from_currency, self.to_currency))


class ExchangeRateEngine:
    """
    Manages exchange rates with daily volatility.
    Ensures deterministic rate generation based on seed.
    """
    
    def __init__(self, base_currency: str = "USD", seed: Optional[int] = None):
        """Initialize exchange rate engine."""
        self.base_currency = base_currency
        self.seed = seed
        self.random = random.Random(seed) if seed is not None else random.Random()
        
        # Store historical rates: {date: {currency_pair: rate}}
        self.historical_rates: Dict[date, Dict[tuple, Decimal]] = {}
        
        # Currency pair definitions
        self.currency_pairs: Dict[tuple, CurrencyPair] = {}
        
        # Custom rate generators
        self.rate_generators: Dict[tuple, Callable] = {}
    
    def register_currency_pair(self, pair: CurrencyPair) -> None:
        """Register a currency pair with volatility parameters."""
        key = (pair.from_currency, pair.to_currency)
        self.currency_pairs[key] = pair
        
        # Also register inverse pair
        inverse_key = (pair.to_currency, pair.from_currency)
        inverse_pair = CurrencyPair(
            from_currency=pair.to_currency,
            to_currency=pair.from_currency,
            base_rate=Decimal("1") / pair.base_rate,
            volatility=pair.volatility
        )
        self.currency_pairs[inverse_key] = inverse_pair
    
    def register_rate_generator(self, 
                                from_currency: str, 
                                to_currency: str,
                                generator: Callable[[date], Decimal]) -> None:
        """Register custom rate generator function for a currency pair."""
        key = (from_currency, to_currency)
        self.rate_generators[key] = generator
    
    def get_rate(self, 
                 from_currency: str, 
                 to_currency: str, 
                 target_date: date) -> Decimal:
        """
        Get exchange rate for a specific date.
        Uses deterministic generation based on seed.
        """
        # Same currency conversion
        if from_currency == to_currency:
            return Decimal("1")
        
        key = (from_currency, to_currency)
        
        # Check if rate exists in historical cache
        if target_date in self.historical_rates:
            if key in self.historical_rates[target_date]:
                return self.historical_rates[target_date][key]
        
        # Generate rate for this date
        rate = self._generate_rate(from_currency, to_currency, target_date)
        
        # Cache the rate
        if target_date not in self.historical_rates:
            self.historical_rates[target_date] = {}
        self.historical_rates[target_date][key] = rate
        
        return rate
    
    def _generate_rate(self, 
                       from_currency: str, 
                       to_currency: str, 
                       target_date: date) -> Decimal:
        """Generate exchange rate for given date using volatility model."""
        key = (from_currency, to_currency)
        
        # Use custom generator if available
        if key in self.rate_generators:
            return self.rate_generators[key](target_date)
        
        # Use defined currency pair
        if key not in self.currency_pairs:
            raise ValueError(f"Currency pair {from_currency}/{to_currency} not registered")
        
        pair = self.currency_pairs[key]
        
        # Deterministic pseudo-random walk based on date and seed
        date_seed = (target_date - date(2000, 1, 1)).days
        temp_random = random.Random(self.seed + date_seed if self.seed else date_seed)
        
        # Generate daily volatility (-volatility to +volatility)
        daily_change = Decimal(str(temp_random.uniform(-1, 1))) * pair.volatility
        
        # Apply change to base rate
        rate = pair.base_rate * (Decimal("1") + daily_change)
        
        return rate
    
    def convert(self, 
                amount: Decimal, 
                from_currency: str, 
                to_currency: str,
                conversion_date: date) -> Decimal:
        """
        Convert amount from one currency to another at specific date.
        Maintains floating-point precision.
        """
        if from_currency == to_currency:
            return amount
        
        rate = self.get_rate(from_currency, to_currency, conversion_date)
        return amount * rate
    
    def get_rates_table(self, 
                       target_date: date, 
                       currencies: Optional[list] = None) -> Dict[tuple, Decimal]:
        """
        Get complete exchange rate table for a given date.
        Returns all registered currency pairs or specified subset.
        """
        if currencies is None:
            pairs = list(self.currency_pairs.keys())
        else:
            pairs = [(f, t) for f in currencies for t in currencies if f != t]
        
        rates = {}
        for pair in pairs:
            from_curr, to_curr = pair
            rates[pair] = self.get_rate(from_curr, to_curr, target_date)
        
        return rates
    
    def set_fixed_rate(self, 
                       from_currency: str, 
                       to_currency: str,
                       rate: Decimal,
                       target_date: date) -> None:
        """Set a fixed exchange rate for a specific date."""
        key = (from_currency, to_currency)
        
        if target_date not in self.historical_rates:
            self.historical_rates[target_date] = {}
        
        self.historical_rates[target_date][key] = rate
        
        # Also set inverse
        inverse_key = (to_currency, from_currency)
        self.historical_rates[target_date][inverse_key] = Decimal("1") / rate
    
    def clear_cache(self) -> None:
        """Clear historical rate cache."""
        self.historical_rates.clear()
