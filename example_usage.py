"""
Example usage of the Future Wallet Engine
Demonstrates deterministic financial simulation with multi-currency support.
"""

from datetime import date
from decimal import Decimal

from future_wallet.core.engine import FutureWalletEngine, SimulationConfig, FinancialState
from future_wallet.currency.exchange import ExchangeRateEngine, CurrencyPair
from future_wallet.assets.portfolio import AssetPortfolio, Asset, AssetType, LiquidationRule


def example_basic_simulation():
    """Basic simulation example with single currency."""
    print("=" * 60)
    print("Example 1: Basic Simulation")
    print("=" * 60)
    
    # Configure simulation
    config = SimulationConfig(
        start_date=date(2024, 1, 1),
        end_date=date(2024, 1, 10),
        seed=42,
        base_currency="USD"
    )
    
    # Initialize engine
    engine = FutureWalletEngine(config)
    
    # Set initial state
    initial_state = FinancialState(
        date=config.start_date,
        liquid_assets={"USD": Decimal("10000.00")},
        liabilities={"USD": Decimal("5000.00")},
        credit_score=Decimal("700")
    )
    
    engine.initialize_state(initial_state)
    
    # Run simulation
    print(f"Running simulation from {config.start_date} to {config.end_date}")
    print(f"Seed: {config.seed} (ensures deterministic results)\n")
    
    states = engine.run_simulation()
    
    print(f"Generated {len(states)} daily states")
    print(f"Initial net worth: ${states[0].net_worth('USD', {'USD': Decimal('1')})}")
    print(f"Final net worth: ${states[-1].net_worth('USD', {'USD': Decimal('1')})}")
    print()


def example_multi_currency():
    """Multi-currency example with exchange rate volatility."""
    print("=" * 60)
    print("Example 2: Multi-Currency with Exchange Rates")
    print("=" * 60)
    
    # Initialize exchange rate engine
    exchange_engine = ExchangeRateEngine(base_currency="USD", seed=42)
    
    # Register currency pairs with volatility
    exchange_engine.register_currency_pair(
        CurrencyPair(
            from_currency="USD",
            to_currency="EUR",
            base_rate=Decimal("0.85"),
            volatility=Decimal("0.005")  # 0.5% daily volatility
        )
    )
    
    exchange_engine.register_currency_pair(
        CurrencyPair(
            from_currency="USD",
            to_currency="GBP",
            base_rate=Decimal("0.75"),
            volatility=Decimal("0.008")  # 0.8% daily volatility
        )
    )
    
    # Show rates over multiple days
    test_date = date(2024, 1, 1)
    print(f"Exchange rates (base: USD, seed: 42):\n")
    
    for i in range(5):
        current_date = date(2024, 1, 1 + i)
        usd_to_eur = exchange_engine.get_rate("USD", "EUR", current_date)
        usd_to_gbp = exchange_engine.get_rate("USD", "GBP", current_date)
        
        print(f"{current_date}: USD/EUR = {usd_to_eur:.6f}, USD/GBP = {usd_to_gbp:.6f}")
    
    # Currency conversion example
    print(f"\nConverting $1000 USD to EUR on {test_date}:")
    amount_eur = exchange_engine.convert(
        Decimal("1000"),
        "USD",
        "EUR",
        test_date
    )
    print(f"Result: €{amount_eur:.2f}")
    
    # Verify determinism
    print("\n[Determinism Check]")
    rate1 = exchange_engine.get_rate("USD", "EUR", date(2024, 1, 5))
    exchange_engine.clear_cache()
    rate2 = exchange_engine.get_rate("USD", "EUR", date(2024, 1, 5))
    print(f"Same rate after cache clear: {rate1 == rate2}")
    print()


def example_asset_portfolio():
    """Asset portfolio with liquidation logic."""
    print("=" * 60)
    print("Example 3: Asset Portfolio Management")
    print("=" * 60)
    
    # Create portfolio
    portfolio = AssetPortfolio(seed=42)
    
    # Add various assets
    assets_data = [
        {
            "id": "cash_usd",
            "name": "Cash USD",
            "asset_type": AssetType.LIQUID,
            "currency": "USD",
            "initial_value": Decimal("5000"),
            "liquidity_penalty": Decimal("0")
        },
        {
            "id": "stock_aapl",
            "name": "Apple Stock",
            "asset_type": AssetType.VOLATILE,
            "currency": "USD",
            "initial_value": Decimal("10000"),
            "volatility": Decimal("0.02"),
            "yield_rate": Decimal("0.05"),
            "liquidity_penalty": Decimal("0.01")
        },
        {
            "id": "bond_govt",
            "name": "Government Bond",
            "asset_type": AssetType.YIELD_GENERATING,
            "currency": "USD",
            "initial_value": Decimal("15000"),
            "yield_rate": Decimal("0.04"),
            "liquidity_penalty": Decimal("0.02")
        },
        {
            "id": "real_estate",
            "name": "Real Estate",
            "asset_type": AssetType.ILLIQUID,
            "currency": "USD",
            "initial_value": Decimal("200000"),
            "liquidity_penalty": Decimal("0.06"),
            "minimum_hold_days": 180
        }
    ]
    
    purchase_date = date(2024, 1, 1)
    
    for asset_data in assets_data:
        asset = Asset(
            id=asset_data["id"],
            name=asset_data["name"],
            asset_type=asset_data["asset_type"],
            currency=asset_data["currency"],
            initial_value=asset_data["initial_value"],
            current_value=asset_data["initial_value"],
            purchase_date=purchase_date,
            liquidity_penalty=asset_data.get("liquidity_penalty", Decimal("0")),
            volatility=asset_data.get("volatility", Decimal("0")),
            yield_rate=asset_data.get("yield_rate", Decimal("0")),
            minimum_hold_days=asset_data.get("minimum_hold_days", 0)
        )
        portfolio.add_asset(asset)
    
    # Add liquidation rules (priority order)
    portfolio.add_liquidation_rule(
        LiquidationRule(
            priority=1,
            asset_types=[AssetType.LIQUID],
            max_penalty_threshold=Decimal("0.01")
        )
    )
    
    portfolio.add_liquidation_rule(
        LiquidationRule(
            priority=2,
            asset_types=[AssetType.VOLATILE, AssetType.YIELD_GENERATING],
            max_penalty_threshold=Decimal("0.05")
        )
    )
    
    print(f"Portfolio created with {len(portfolio.assets)} assets\n")
    
    # Simulate 30 days
    current_date = purchase_date
    
    for day in range(30):
        current_date = date(2024, 1, 1 + day)
        portfolio.update_valuations(current_date)
        
        if day == 0 or day == 29:
            summary = portfolio.get_portfolio_summary(current_date)
            print(f"Day {day + 1} ({current_date}):")
            print(f"  Total Value: ${summary['total_value']:,.2f}")
            print(f"  Liquidatable: ${summary['liquidatable_value']:,.2f}")
            print(f"  Locked: ${summary['locked_value']:,.2f}")
            
            # Show individual assets
            for asset_id, asset in portfolio.assets.items():
                change = ((asset.current_value / asset.initial_value) - 1) * 100
                print(f"    {asset.name}: ${asset.current_value:,.2f} ({change:+.2f}%)")
            print()
    
    # Test liquidation
    print("Testing automatic liquidation for $3000 deficit:")
    deficit = Decimal("3000")
    raised = portfolio.auto_liquidate_for_deficit(deficit, current_date)
    print(f"  Amount raised: ${raised:,.2f}")
    print(f"  Remaining assets: {len(portfolio.assets)}")
    print()


def example_complete_system():
    """Complete system integration example."""
    print("=" * 60)
    print("Example 4: Complete System Integration")
    print("=" * 60)
    
    # Setup
    config = SimulationConfig(
        start_date=date(2024, 1, 1),
        end_date=date(2024, 2, 1),
        seed=12345,
        base_currency="USD"
    )
    
    engine = FutureWalletEngine(config)
    exchange_engine = ExchangeRateEngine(base_currency="USD", seed=12345)
    portfolio = AssetPortfolio(seed=12345)
    
    # Register currencies
    exchange_engine.register_currency_pair(
        CurrencyPair("USD", "EUR", Decimal("0.85"), Decimal("0.005"))
    )
    
    # Add assets
    assets = [
        Asset(
            id="savings",
            name="Savings Account",
            asset_type=AssetType.LIQUID,
            currency="USD",
            initial_value=Decimal("20000"),
            current_value=Decimal("20000"),
            purchase_date=config.start_date,
            yield_rate=Decimal("0.02")
        ),
        Asset(
            id="stocks",
            name="Stock Portfolio",
            asset_type=AssetType.VOLATILE,
            currency="USD",
            initial_value=Decimal("50000"),
            current_value=Decimal("50000"),
            purchase_date=config.start_date,
            volatility=Decimal("0.015"),
            yield_rate=Decimal("0.08"),
            liquidity_penalty=Decimal("0.005")
        )
    ]
    
    for asset in assets:
        portfolio.add_asset(asset)
    
    # Initial state
    initial_state = FinancialState(
        date=config.start_date,
        liquid_assets={"USD": Decimal("10000"), "EUR": Decimal("5000")},
        liabilities={"USD": Decimal("100000")},  # Mortgage
        credit_score=Decimal("750")
    )
    
    engine.initialize_state(initial_state)
    
    print(f"Simulating {config.total_days} days with full system integration\n")
    
    # Run simulation with portfolio updates
    current_date = config.start_date
    while current_date <= config.end_date:
        # Update portfolio valuations
        portfolio.update_valuations(current_date)
        
        # Advance engine
        if current_date > config.start_date:
            engine.advance_day()
        
        current_date = current_date + timedelta(days=1)
    
    # Final results
    final_state = engine.get_current_state()
    exchange_rates = {
        "USD": Decimal("1"),
        "EUR": exchange_engine.get_rate("EUR", "USD", final_state.date)
    }
    
    net_worth = final_state.net_worth("USD", exchange_rates)
    portfolio_value = portfolio.get_total_value(final_state.date)
    
    print("Final Results:")
    print(f"  Liquid Assets:")
    for curr, amount in final_state.liquid_assets.items():
        rate = exchange_rates.get(curr, Decimal("1"))
        usd_value = amount * rate
        print(f"    {curr}: {amount:,.2f} (${usd_value:,.2f} USD)")
    
    print(f"  Portfolio Value: ${portfolio_value:,.2f}")
    print(f"  Total Liabilities: ${sum(final_state.liabilities.values()):,.2f}")
    print(f"  Net Worth: ${net_worth:,.2f}")
    print(f"  Credit Score: {final_state.credit_score}")
    print()


if __name__ == "__main__":
    from datetime import timedelta
    
    # Run all examples
    example_basic_simulation()
    example_multi_currency()
    example_asset_portfolio()
    example_complete_system()
    
    print("=" * 60)
    print("All examples completed successfully!")
    print("=" * 60)
