"""
Complete integration test demonstrating all Future Wallet Engine components.
"""

from datetime import date, timedelta
from decimal import Decimal

# Core engine
from future_wallet.core.engine import (
    FutureWalletEngine, SimulationConfig, FinancialState
)

# Currency management
from future_wallet.currency.exchange import (
    ExchangeRateEngine, CurrencyPair
)

# Asset management
from future_wallet.assets.portfolio import (
    AssetPortfolio, Asset, AssetType, LiquidationRule
)

# Credit scoring
from future_wallet.credit.scoring import (
    CreditScoringEngine, PaymentRecord, PaymentStatus,
    RestructuringEvent
)

# Taxation
from future_wallet.tax.taxation import (
    TaxEngine, TaxableIncome, CapitalGain,
    create_us_tax_jurisdiction
)

# DAG dependencies
from future_wallet.dependencies.dag import (
    DependencyGraph, ComputationEngine, Component, ComponentType
)


def example_dag_system():
    """Demonstrate DAG dependency resolution."""
    print("=" * 60)
    print("DAG Dependency Resolution Example")
    print("=" * 60)
    
    # Create dependency graph
    graph = DependencyGraph()
    
    # Define components with compute functions
    def compute_income(state, dependencies, **kwargs):
        """Compute daily income."""
        return {"daily": Decimal("500")}
    
    def compute_expenses(state, dependencies, **kwargs):
        """Compute daily expenses."""
        return {"daily": Decimal("300")}
    
    def compute_net_cashflow(state, dependencies, **kwargs):
        """Compute net cash flow (depends on income and expenses)."""
        income = dependencies["income"]["daily"]
        expenses = dependencies["expenses"]["daily"]
        return {"net": income - expenses}
    
    def compute_taxes(state, dependencies, **kwargs):
        """Compute taxes (depends on income)."""
        income = dependencies["income"]["daily"]
        tax_rate = Decimal("0.25")
        return {"tax": income * tax_rate}
    
    def compute_savings(state, dependencies, **kwargs):
        """Compute savings (depends on net cashflow and taxes)."""
        net_cf = dependencies["net_cashflow"]["net"]
        taxes = dependencies["taxes"]["tax"]
        return {"savings": net_cf - taxes}
    
    # Add components
    components = [
        Component("income", "Income", ComponentType.INCOME, compute_income),
        Component("expenses", "Expenses", ComponentType.EXPENSE, compute_expenses),
        Component("net_cashflow", "Net Cash Flow", ComponentType.CUSTOM, 
                 compute_net_cashflow, dependencies=["income", "expenses"]),
        Component("taxes", "Taxes", ComponentType.TAX, 
                 compute_taxes, dependencies=["income"]),
        Component("savings", "Savings", ComponentType.CUSTOM, 
                 compute_savings, dependencies=["net_cashflow", "taxes"])
    ]
    
    for comp in components:
        graph.add_component(comp)
    
    # Add dependencies
    graph.add_dependency("net_cashflow", "income")
    graph.add_dependency("net_cashflow", "expenses")
    graph.add_dependency("taxes", "income")
    graph.add_dependency("savings", "net_cashflow")
    graph.add_dependency("savings", "taxes")
    
    # Display graph
    print(graph.visualize())
    
    # Create computation engine
    engine = ComputationEngine(graph)
    
    # Execute
    print("\nExecuting computation:")
    results = engine.execute()
    
    for comp_id, result in results.items():
        print(f"  {comp_id}: {result}")
    
    print()


def example_credit_scoring():
    """Demonstrate credit scoring system."""
    print("=" * 60)
    print("Credit Scoring System Example")
    print("=" * 60)
    
    # Initialize credit engine
    credit_engine = CreditScoringEngine(
        initial_score=Decimal("650"),
        base_score=Decimal("650")
    )
    
    # Simulate payment history
    current_date = date(2024, 1, 1)
    
    print("Recording payment history:")
    
    payment_scenarios = [
        (0, Decimal("1000"), Decimal("1000"), 0, PaymentStatus.ON_TIME, "✓ On time"),
        (30, Decimal("1000"), Decimal("1000"), 0, PaymentStatus.ON_TIME, "✓ On time"),
        (60, Decimal("1000"), Decimal("1000"), 5, PaymentStatus.LATE_1_30, "⚠ 5 days late"),
        (90, Decimal("1000"), Decimal("1000"), 0, PaymentStatus.ON_TIME, "✓ On time"),
        (120, Decimal("1000"), Decimal("1000"), 0, PaymentStatus.ON_TIME, "✓ On time"),
        (150, Decimal("1000"), Decimal("1000"), 35, PaymentStatus.LATE_31_60, "⚠ 35 days late")
    ]
    
    for days_offset, amount_due, amount_paid, days_late, status, desc in payment_scenarios:
        payment_date = current_date + timedelta(days=days_offset)
        
        payment = PaymentRecord(
            date=payment_date,
            debt_id="mortgage_001",
            amount_due=amount_due,
            amount_paid=amount_paid,
            days_late=days_late,
            status=status
        )
        
        credit_engine.record_payment(payment)
        print(f"  {payment_date}: {desc}")
    
    # Calculate credit score
    total_debt = Decimal("150000")
    annual_income = Decimal("80000")
    account_age_days = 365 * 5  # 5 years
    
    score_components = credit_engine.get_score(
        total_debt, annual_income, account_age_days
    )
    
    print(f"\nCredit Score Breakdown:")
    print(f"  Base Score: {score_components.base_score}")
    print(f"  Debt Ratio Impact: {score_components.debt_ratio_impact:+.2f}")
    print(f"  Punctuality Impact: {score_components.punctuality_impact:+.2f}")
    print(f"  Restructuring Impact: {score_components.restructuring_impact:+.2f}")
    print(f"  History Impact: {score_components.history_impact:+.2f}")
    print(f"  " + "=" * 40)
    print(f"  Total Score: {score_components.total_score}")
    
    # Payment summary
    summary = credit_engine.get_payment_summary()
    print(f"\nPayment Summary:")
    print(f"  Total Payments: {summary['total_payments']}")
    print(f"  On Time: {summary['on_time']}")
    print(f"  Late: {summary['late']}")
    print(f"  On-Time Rate: {summary['on_time_rate']:.1%}")
    print()


def example_taxation():
    """Demonstrate taxation system."""
    print("=" * 60)
    print("Taxation System Example")
    print("=" * 60)
    
    # Initialize tax engine
    tax_engine = TaxEngine()
    
    # Register US Federal jurisdiction
    us_federal = create_us_tax_jurisdiction()
    tax_engine.register_jurisdiction(us_federal)
    
    # Example income
    income = TaxableIncome(
        ordinary_income=Decimal("120000"),
        short_term_capital_gains=Decimal("5000"),
        long_term_capital_gains=Decimal("15000"),
        qualified_dividends=Decimal("3000"),
        interest_income=Decimal("500")
    )
    
    print("Taxable Income:")
    print(f"  Ordinary Income: ${income.ordinary_income:,.2f}")
    print(f"  Short-Term Capital Gains: ${income.short_term_capital_gains:,.2f}")
    print(f"  Long-Term Capital Gains: ${income.long_term_capital_gains:,.2f}")
    print(f"  Qualified Dividends: ${income.qualified_dividends:,.2f}")
    print(f"  Interest Income: ${income.interest_income:,.2f}")
    print(f"  Total: ${income.total_income():,.2f}")
    
    # Calculate taxes
    tax_calc = tax_engine.calculate_tax(income, "US_Federal_Single", 2024)
    
    print(f"\nTax Calculation (US Federal, Single Filer):")
    print(f"  Gross Income: ${tax_calc.gross_income:,.2f}")
    print(f"  Deductions: ${tax_calc.deductions:,.2f}")
    print(f"  Taxable Income: ${tax_calc.taxable_income:,.2f}")
    print(f"  Ordinary Tax: ${tax_calc.ordinary_tax:,.2f}")
    print(f"  Capital Gains Tax: ${tax_calc.capital_gains_tax:,.2f}")
    print(f"  " + "=" * 40)
    print(f"  Total Tax: ${tax_calc.total_tax:,.2f}")
    print(f"  Effective Rate: {tax_calc.effective_rate:.2%}")
    print(f"  Marginal Rate: {tax_calc.marginal_rate:.2%}")
    
    # Record capital gains
    print("\n\nCapital Gains Example:")
    
    gains = [
        CapitalGain(
            asset_id="stock_1",
            asset_name="Tech Stock A",
            purchase_date=date(2023, 1, 1),
            sale_date=date(2024, 6, 1),
            purchase_price=Decimal("10000"),
            sale_price=Decimal("15000"),
            currency="USD"
        ),
        CapitalGain(
            asset_id="stock_2",
            asset_name="Tech Stock B",
            purchase_date=date(2024, 3, 1),
            sale_date=date(2024, 9, 1),
            purchase_price=Decimal("8000"),
            sale_price=Decimal("7000"),
            currency="USD"
        )
    ]
    
    for gain in gains:
        tax_engine.record_capital_gain(gain)
        print(f"  {gain.asset_name}:")
        print(f"    Held: {gain.holding_period_days} days")
        print(f"    Type: {gain.gain_type.value}")
        print(f"    Gain/Loss: ${gain.gain_amount:,.2f}")
    
    # Summary
    summary = tax_engine.calculate_capital_gains_summary(2024)
    print(f"\n  Capital Gains Summary (2024):")
    print(f"    Short-Term Gains: ${summary['short_term_gains']:,.2f}")
    print(f"    Short-Term Losses: ${summary['short_term_losses']:,.2f}")
    print(f"    Long-Term Gains: ${summary['long_term_gains']:,.2f}")
    print(f"    Long-Term Losses: ${summary['long_term_losses']:,.2f}")
    print(f"    Net Total: ${summary['net_total']:,.2f}")
    print()


def example_full_integration():
    """Complete integration of all systems."""
    print("=" * 60)
    print("Full System Integration Example")
    print("=" * 60)
    
    # Configuration
    config = SimulationConfig(
        start_date=date(2024, 1, 1),
        end_date=date(2024, 1, 31),
        seed=99999
    )
    
    # Initialize all engines
    wallet_engine = FutureWalletEngine(config)
    exchange_engine = ExchangeRateEngine(base_currency="USD", seed=99999)
    portfolio = AssetPortfolio(seed=99999)
    credit_engine = CreditScoringEngine(initial_score=Decimal("720"))
    tax_engine = TaxEngine()
    
    # Setup currency pairs
    exchange_engine.register_currency_pair(
        CurrencyPair("USD", "EUR", Decimal("0.85"), Decimal("0.003"))
    )
    
    # Setup portfolio
    portfolio.add_asset(Asset(
        id="savings",
        name="Savings",
        asset_type=AssetType.LIQUID,
        currency="USD",
        initial_value=Decimal("50000"),
        current_value=Decimal("50000"),
        purchase_date=config.start_date,
        yield_rate=Decimal("0.03")
    ))
    
    # Setup tax jurisdiction
    tax_engine.register_jurisdiction(create_us_tax_jurisdiction())
    
    # Initial state
    initial_state = FinancialState(
        date=config.start_date,
        liquid_assets={"USD": Decimal("25000")},
        liabilities={"USD": Decimal("200000")},
        credit_score=Decimal("720")
    )
    
    wallet_engine.initialize_state(initial_state)
    
    print(f"Simulating {config.total_days} days")
    print(f"Initial State:")
    print(f"  Liquid Assets: ${initial_state.liquid_assets['USD']:,.2f}")
    print(f"  Liabilities: ${initial_state.liabilities['USD']:,.2f}")
    print(f"  Credit Score: {initial_state.credit_score}")
    
    # Run simulation
    current_date = config.start_date
    day_count = 0
    
    while current_date <= config.end_date:
        # Update portfolio valuations
        portfolio.update_valuations(current_date)
        
        # Simulate monthly payment on day 15
        if current_date.day == 15:
            payment = PaymentRecord(
                date=current_date,
                debt_id="mortgage",
                amount_due=Decimal("1500"),
                amount_paid=Decimal("1500"),
                days_late=0,
                status=PaymentStatus.ON_TIME
            )
            credit_engine.record_payment(payment)
        
        # Advance engine
        if current_date > config.start_date:
            wallet_engine.advance_day()
        
        current_date = current_date + timedelta(days=1)
        day_count += 1
    
    # Final results
    final_state = wallet_engine.get_current_state()
    portfolio_summary = portfolio.get_portfolio_summary(final_state.date)
    
    # Calculate final credit score
    final_credit_score = credit_engine.get_score_value(
        total_debt=Decimal("200000"),
        annual_income=Decimal("120000"),
        account_age_days=365 * 7
    )
    
    print(f"\nFinal State (after {day_count} days):")
    print(f"  Liquid Assets: ${final_state.liquid_assets['USD']:,.2f}")
    print(f"  Portfolio Value: ${portfolio_summary['total_value']:,.2f}")
    print(f"  Total Assets: ${final_state.liquid_assets['USD'] + portfolio_summary['total_value']:,.2f}")
    print(f"  Liabilities: ${final_state.liabilities['USD']:,.2f}")
    print(f"  Credit Score: {final_credit_score}")
    
    # Exchange rate on final day
    final_rate = exchange_engine.get_rate("USD", "EUR", final_state.date)
    print(f"  USD/EUR Rate: {final_rate:.6f}")
    
    print()


if __name__ == "__main__":
    example_dag_system()
    example_credit_scoring()
    example_taxation()
    example_full_integration()
    
    print("=" * 60)
    print("All integration tests completed successfully!")
    print("=" * 60)
