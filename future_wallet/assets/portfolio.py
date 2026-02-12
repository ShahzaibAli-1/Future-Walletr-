"""
Asset Portfolio & Liquidity Engine
Manages assets with behavioral parameters: liquid, illiquid, yield-generating, volatile.
"""

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Dict, List, Optional, Literal
from decimal import Decimal, getcontext
from enum import Enum
import random


getcontext().prec = 28


class AssetType(Enum):
    """Asset classification types."""
    LIQUID = "liquid"
    ILLIQUID = "illiquid"
    YIELD_GENERATING = "yield_generating"
    VOLATILE = "volatile"
    LOCKED = "locked"


@dataclass
class Asset:
    """Represents a financial asset with behavioral parameters."""
    id: str
    name: str
    asset_type: AssetType
    currency: str
    initial_value: Decimal
    current_value: Decimal
    purchase_date: date
    
    # Behavioral parameters
    liquidity_penalty: Decimal = Decimal("0")  # % penalty on sale (0-1)
    volatility: Decimal = Decimal("0")  # Daily volatility factor
    yield_rate: Decimal = Decimal("0")  # Annual yield rate
    
    # Lock parameters
    locked_until: Optional[date] = None
    minimum_hold_days: int = 0
    
    # Metadata
    metadata: Dict = field(default_factory=dict)
    
    def is_liquid(self) -> bool:
        """Check if asset is liquid."""
        return self.asset_type == AssetType.LIQUID
    
    def is_locked(self, current_date: date) -> bool:
        """Check if asset is currently locked."""
        if self.locked_until and current_date < self.locked_until:
            return True
        
        days_held = (current_date - self.purchase_date).days
        if days_held < self.minimum_hold_days:
            return True
        
        return False
    
    def can_liquidate(self, current_date: date) -> bool:
        """Determine if asset can be liquidated."""
        return not self.is_locked(current_date)


@dataclass
class LiquidationRule:
    """Rules governing automatic asset liquidation under deficit conditions."""
    priority: int  # Lower number = higher priority
    asset_types: List[AssetType]
    max_penalty_threshold: Decimal = Decimal("1")  # Maximum acceptable penalty
    
    def matches_asset(self, asset: Asset) -> bool:
        """Check if rule applies to given asset."""
        if asset.asset_type not in self.asset_types:
            return False
        if asset.liquidity_penalty > self.max_penalty_threshold:
            return False
        return True


class AssetPortfolio:
    """
    Manages collection of assets with daily valuation and liquidation logic.
    """
    
    def __init__(self, seed: Optional[int] = None):
        """Initialize portfolio."""
        self.assets: Dict[str, Asset] = {}
        self.seed = seed
        self.random = random.Random(seed) if seed is not None else random.Random()
        self.liquidation_rules: List[LiquidationRule] = []
        
    def add_asset(self, asset: Asset) -> None:
        """Add asset to portfolio."""
        if asset.id in self.assets:
            raise ValueError(f"Asset with id {asset.id} already exists")
        self.assets[asset.id] = asset
    
    def remove_asset(self, asset_id: str) -> Optional[Asset]:
        """Remove and return asset from portfolio."""
        return self.assets.pop(asset_id, None)
    
    def get_asset(self, asset_id: str) -> Optional[Asset]:
        """Retrieve asset by ID."""
        return self.assets.get(asset_id)
    
    def add_liquidation_rule(self, rule: LiquidationRule) -> None:
        """Add liquidation rule and sort by priority."""
        self.liquidation_rules.append(rule)
        self.liquidation_rules.sort(key=lambda r: r.priority)
    
    def update_valuations(self, current_date: date) -> None:
        """
        Update all asset valuations for the current date.
        Applies volatility and yield calculations.
        """
        for asset in self.assets.values():
            # Calculate days since purchase
            days_held = (current_date - asset.purchase_date).days
            
            if days_held == 0:
                continue
            
            # Apply yield (compounded daily)
            if asset.yield_rate > 0:
                daily_yield = asset.yield_rate / Decimal("365")
                asset.current_value *= (Decimal("1") + daily_yield)
            
            # Apply volatility
            if asset.volatility > 0:
                # Deterministic volatility based on asset id, date, and seed
                date_seed = (current_date - date(2000, 1, 1)).days
                asset_seed = hash(asset.id) % 1000000
                temp_random = random.Random(
                    (self.seed or 0) + date_seed + asset_seed
                )
                
                # Generate daily change
                daily_change = Decimal(str(temp_random.uniform(-1, 1))) * asset.volatility
                asset.current_value *= (Decimal("1") + daily_change)
            
            # Ensure value doesn't go negative
            if asset.current_value < 0:
                asset.current_value = Decimal("0")
    
    def get_total_value(self, 
                        current_date: date,
                        asset_types: Optional[List[AssetType]] = None,
                        currency_filter: Optional[str] = None) -> Decimal:
        """
        Calculate total portfolio value with optional filters.
        Note: Returns sum in original currencies (no conversion).
        """
        total = Decimal("0")
        
        for asset in self.assets.values():
            # Apply filters
            if asset_types and asset.asset_type not in asset_types:
                continue
            if currency_filter and asset.currency != currency_filter:
                continue
            
            total += asset.current_value
        
        return total
    
    def get_liquidatable_assets(self, current_date: date) -> List[Asset]:
        """Get all assets that can be liquidated, sorted by liquidation rules."""
        liquidatable = []
        
        for asset in self.assets.values():
            if not asset.can_liquidate(current_date):
                continue
            
            # Find matching rule with highest priority
            for rule in self.liquidation_rules:
                if rule.matches_asset(asset):
                    liquidatable.append((rule.priority, asset))
                    break
        
        # Sort by priority
        liquidatable.sort(key=lambda x: x[0])
        
        return [asset for _, asset in liquidatable]
    
    def liquidate_asset(self, 
                       asset_id: str, 
                       current_date: date,
                       amount: Optional[Decimal] = None) -> Decimal:
        """
        Liquidate asset (full or partial) and return net proceeds.
        Applies liquidity penalty.
        """
        asset = self.assets.get(asset_id)
        if not asset:
            raise ValueError(f"Asset {asset_id} not found")
        
        if not asset.can_liquidate(current_date):
            raise ValueError(f"Asset {asset_id} cannot be liquidated at {current_date}")
        
        # Determine liquidation amount
        if amount is None or amount >= asset.current_value:
            # Full liquidation
            liquidation_value = asset.current_value
            self.remove_asset(asset_id)
        else:
            # Partial liquidation
            liquidation_value = amount
            asset.current_value -= amount
        
        # Apply penalty
        penalty = liquidation_value * asset.liquidity_penalty
        net_proceeds = liquidation_value - penalty
        
        return net_proceeds
    
    def auto_liquidate_for_deficit(self, 
                                   deficit: Decimal,
                                   current_date: date) -> Decimal:
        """
        Automatically liquidate assets to cover deficit.
        Returns total amount raised.
        """
        liquidatable = self.get_liquidatable_assets(current_date)
        
        total_raised = Decimal("0")
        remaining_deficit = deficit
        
        for asset in liquidatable:
            if remaining_deficit <= 0:
                break
            
            # Calculate how much we need from this asset
            needed = remaining_deficit
            available = asset.current_value
            amount_to_liquidate = min(needed, available)
            
            # Liquidate
            net_proceeds = self.liquidate_asset(
                asset.id, 
                current_date, 
                amount_to_liquidate
            )
            
            total_raised += net_proceeds
            remaining_deficit -= net_proceeds
        
        return total_raised
    
    def get_portfolio_summary(self, current_date: date) -> Dict:
        """Generate portfolio summary statistics."""
        summary = {
            "total_assets": len(self.assets),
            "by_type": {},
            "total_value": Decimal("0"),
            "liquidatable_value": Decimal("0"),
            "locked_value": Decimal("0")
        }
        
        for asset in self.assets.values():
            asset_type = asset.asset_type.value
            
            if asset_type not in summary["by_type"]:
                summary["by_type"][asset_type] = {
                    "count": 0,
                    "value": Decimal("0")
                }
            
            summary["by_type"][asset_type]["count"] += 1
            summary["by_type"][asset_type]["value"] += asset.current_value
            summary["total_value"] += asset.current_value
            
            if asset.can_liquidate(current_date):
                summary["liquidatable_value"] += asset.current_value
            else:
                summary["locked_value"] += asset.current_value
        
        return summary
