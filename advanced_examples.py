"""
Advanced Features Demonstration
Shows long-term memory, simulation branching, reporting, and validation.
"""

from datetime import date, timedelta
from decimal import Decimal
import json

# Core components
from future_wallet.core.engine import (
    FutureWalletEngine, SimulationConfig, FinancialState
)
from future_wallet.currency.exchange import ExchangeRateEngine, CurrencyPair
from future_wallet.assets.portfolio import AssetPortfolio, Asset, AssetType

# Advanced features
from future_wallet.memory.metrics import (
    LongTermMemory, FinancialShock, FinancialVibe, PetState
)
from future_wallet.branching.snapshots import SnapshotManager
from future_wallet.reporting.outputs import ReportGenerator
from future_wallet.validation.validators import SystemValidator
from future_wallet.dependencies.enhanced_dag import EnhancedDependencyGraph


def example_long_term_memory():
    """Demonstrate long-term memory and behavioral metrics."""
    print("=" * 70)
    print("Long-Term Memory & Behavioral Metrics")
    print("=" * 70)
    
    memory = LongTermMemory(window_days=365)
    
    # Simulate 90 days with various events
    current_date = date(2024, 1, 1)
    
    print("\nSimulating 90 days with financial events...\n")
    
    for day in range(90):
        current_date = date(2024, 1, 1) + timedelta(days=day)
        
        # Base state
        net_worth = Decimal("50000") + Decimal(str(day * 100))
        liquidity_ratio = Decimal("0.7")
        credit_score = Decimal("720")
        
        # Simulate shocks on specific days
        if day == 15:
            shock = FinancialShock(
                date=current_date,
                magnitude=Decimal("0.15"),
                type="expense",
                description="Emergency medical expense"
            )
            memory.record_shock(shock)
            net_worth -= Decimal("7500")
            print(f"Day {day}: ⚠️  Financial shock - medical emergency")
        
        if day == 45:
            shock = FinancialShock(
                date=current_date,
                magnitude=Decimal("0.10"),
                type="loss",
                description="Investment loss"
            )
            memory.record_shock(shock)
            net_worth -= Decimal("5000")
            print(f"Day {day}: ⚠️  Financial shock - investment loss")
        
        if day == 70:
            shock = FinancialShock(
                date=current_date,
                magnitude=Decimal("0.08"),
                type="expense",
                description="Car repair"
            )
            memory.record_shock(shock)
            net_worth -= Decimal("4000")
            print(f"Day {day}: ⚠️  Financial shock - car repair")
        
        # Update memory
        memory.update(
            current_date=current_date,
            net_worth=net_worth,
            liquidity_ratio=liquidity_ratio,
            credit_score=credit_score
        )
    
    # Get final summary
    summary = memory.get_summary(current_date)
    
    print(f"\nMemory Summary (after 90 days):")
    print(f"  Financial Vibe: {summary['vibe'].upper()}")
    print(f"  Pet State: {summary['pet_state'].title()}")
    print(f"  Shock Clustering Density: {summary['shock_clustering_density']:.2f} shocks/month")
    print(f"  Shock Score: {summary['shock_score']:.1f}/100")
    print(f"  Total Shocks Recorded: {summary['total_shocks']}")
    print(f"  Deficit Periods: {summary['deficit_periods']}")
    print(f"  Currently in Deficit: {summary['is_in_deficit']}")
    print()


def example_simulation_branching():
    """Demonstrate simulation branching and what-if scenarios."""
    print("=" * 70)
    print("Simulation Branching & What-If Scenarios")
    print("=" * 70)
    
    # Run main simulation
    config = SimulationConfig(
        start_date=date(2024, 1, 1),
        end_date=date(2024, 1, 30),
        seed=42
    )
    
    engine = FutureWalletEngine(config)
    initial_state = FinancialState(
        date=config.start_date,
        liquid_assets={"USD": Decimal("20000")},
        liabilities={"USD": Decimal("50000")},
        credit_score=Decimal("720")
    )
    
    engine.initialize_state(initial_state)
    
    # Create snapshot manager
    snapshot_mgr = SnapshotManager()
    
    # Run to day 15 and create snapshot
    print("\nRunning baseline simulation to day 15...")
    
    for day in range(14):
        engine.advance_day()
    
    # Create snapshot at day 15
    state_day_15 = engine.get_current_state()
    
    snapshot = snapshot_mgr.create_snapshot(
        timestamp=state_day_15.date,
        description="Baseline at day 15",
        liquid_assets=state_day_15.liquid_assets,
        illiquid_assets=state_day_15.illiquid_assets,
        liabilities=state_day_15.liabilities,
        credit_score=state_day_15.credit_score,
        portfolio_assets={},
        memory_state={}
    )
    
    print(f"✓ Created snapshot: {snapshot.snapshot_id}")
    print(f"  Date: {snapshot.timestamp}")
    print(f"  Liquid Assets: ${snapshot.liquid_assets['USD']:,.2f}")
    print(f"  Liabilities: ${snapshot.liabilities['USD']:,.2f}")
    
    # Continue baseline to day 30
    for day in range(15):
        engine.advance_day()
    
    final_state = engine.get_current_state()
    
    print(f"\n✓ Baseline simulation completed")
    print(f"  Final Liquid Assets: ${final_state.liquid_assets['USD']:,.2f}")
    print(f"  Final Credit Score: {final_state.credit_score}")
    
    # Create alternative branch - "What if we received a $10,000 bonus?"
    print("\n\nCreating alternative branch: '$10,000 bonus scenario'")
    
    branch = snapshot_mgr.create_branch(
        name="Bonus Scenario",
        parent_snapshot_id=snapshot.snapshot_id,
        modifications={
            "bonus": Decimal("10000"),
            "description": "Received unexpected bonus"
        }
    )
    
    print(f"✓ Created branch: {branch.branch_id}")
    print(f"  Parent: {branch.parent_snapshot_id}")
    print(f"  Modification: +$10,000 bonus")
    
    # Restore snapshot and simulate alternate path
    restored_snapshot = snapshot_mgr.restore_snapshot(snapshot.snapshot_id)
    
    # Create new engine from snapshot
    branch_config = SimulationConfig(
        start_date=restored_snapshot.timestamp + timedelta(days=1),
        end_date=date(2024, 1, 30),
        seed=42
    )
    
    branch_engine = FutureWalletEngine(branch_config)
    
    # Apply bonus
    branch_state = FinancialState(
        date=branch_config.start_date,
        liquid_assets={
            "USD": restored_snapshot.liquid_assets["USD"] + Decimal("10000")
        },
        liabilities=restored_snapshot.liabilities.copy(),
        credit_score=restored_snapshot.credit_score
    )
    
    branch_engine.initialize_state(branch_state)
    
    # Run branch simulation
    for day in range(14):
        branch_engine.advance_day()
    
    branch_final = branch_engine.get_current_state()
    
    print(f"\n✓ Branch simulation completed")
    print(f"  Final Liquid Assets: ${branch_final.liquid_assets['USD']:,.2f}")
    print(f"  Final Credit Score: {branch_final.credit_score}")
    
    # Compare outcomes
    print(f"\n\nScenario Comparison:")
    print(f"  {'Metric':<25} {'Baseline':<15} {'Bonus Scenario':<15} {'Difference':<15}")
    print(f"  {'-'*70}")
    
    baseline_assets = final_state.liquid_assets.get("USD", Decimal("0"))
    branch_assets = branch_final.liquid_assets.get("USD", Decimal("0"))
    
    print(f"  {'Liquid Assets':<25} ${baseline_assets:>13,.2f} ${branch_assets:>13,.2f} ${branch_assets - baseline_assets:>13,.2f}")
    print(f"  {'Credit Score':<25} {final_state.credit_score:>14.0f} {branch_final.credit_score:>14.0f} {branch_final.credit_score - final_state.credit_score:>14.0f}")
    
    # List all snapshots
    print(f"\n\nSnapshot Inventory:")
    snapshots = snapshot_mgr.list_snapshots()
    for snap in snapshots:
        print(f"  {snap.snapshot_id}: {snap.description} ({snap.timestamp})")
    
    print()


def example_comprehensive_reporting():
    """Demonstrate comprehensive output reporting."""
    print("=" * 70)
    print("Comprehensive Output Reporting")
    print("=" * 70)
    
    # Setup simulation
    config = SimulationConfig(
        start_date=date(2024, 1, 1),
        end_date=date(2024, 3, 31),
        seed=12345
    )
    
    engine = FutureWalletEngine(config)
    exchange_engine = ExchangeRateEngine(base_currency="USD", seed=12345)
    portfolio = AssetPortfolio(seed=12345)
    memory = LongTermMemory()
    
    # Setup
    exchange_engine.register_currency_pair(
        CurrencyPair("USD", "EUR", Decimal("0.85"), Decimal("0.003"))
    )
    
    portfolio.add_asset(Asset(
        id="stocks",
        name="Stock Portfolio",
        asset_type=AssetType.VOLATILE,
        currency="USD",
        initial_value=Decimal("50000"),
        current_value=Decimal("50000"),
        purchase_date=config.start_date,
        volatility=Decimal("0.015"),
        yield_rate=Decimal("0.08")
    ))
    
    initial_state = FinancialState(
        date=config.start_date,
        liquid_assets={"USD": Decimal("30000")},
        liabilities={"USD": Decimal("150000")},
        credit_score=Decimal("720")
    )
    
    engine.initialize_state(initial_state)
    
    print(f"\nRunning {config.total_days}-day simulation...")
    
    # Run simulation with memory updates
    current_date = config.start_date
    
    while current_date <= config.end_date:
        if current_date > config.start_date:
            engine.advance_day()
        
        portfolio.update_valuations(current_date)
        
        # Update memory
        state = engine.get_current_state()
        exchange_rates = {
            "USD": Decimal("1"),
            "EUR": exchange_engine.get_rate("EUR", "USD", current_date)
        }
        
        net_worth = state.net_worth("USD", exchange_rates)
        portfolio_summary = portfolio.get_portfolio_summary(current_date)
        total_assets = net_worth + sum(state.liabilities.values())
        liquidity_ratio = (
            portfolio_summary.get("liquidatable_value", Decimal("0")) / total_assets 
            if total_assets > 0 else Decimal("0")
        )
        
        memory.update(
            current_date=current_date,
            net_worth=net_worth,
            liquidity_ratio=liquidity_ratio,
            credit_score=state.credit_score
        )
        
        current_date = current_date + timedelta(days=1)
    
    print(f"✓ Simulation complete\n")
    
    # Generate comprehensive report
    print("Generating comprehensive report...")
    
    generator = ReportGenerator()
    
    final_state = engine.get_current_state()
    final_exchange_rates = {
        "USD": Decimal("1"),
        "EUR": exchange_engine.get_rate("EUR", "USD", final_state.date)
    }
    
    report = generator.generate_report(
        simulation_start=config.start_date,
        simulation_end=config.end_date,
        seed=config.seed,
        states=engine.states,
        memory_summary=memory.get_summary(final_state.date),
        portfolio_summary=portfolio.get_portfolio_summary(final_state.date),
        exchange_rates=final_exchange_rates
    )
    
    print(f"✓ Report generated: {report.report_id}\n")
    
    # Display report
    print("=" * 70)
    print("SIMULATION REPORT")
    print("=" * 70)
    
    print(f"\n📊 FINALITY METRICS")
    print(f"  Expected Balance: ${report.finality.expected_balance:,.2f}")
    print(f"  5th Percentile:   ${report.finality.percentile_5th:,.2f}")
    print(f"  95th Percentile:  ${report.finality.percentile_95th:,.2f}")
    print(f"  Median Balance:   ${report.finality.median_balance:,.2f}")
    print(f"  Std Deviation:    ${report.finality.std_deviation:,.2f}")
    
    print(f"\n⚠️  RISK METRICS")
    print(f"  Collapse Probability: {report.risk.collapse_probability:.2%}")
    print(f"  Max Drawdown:         {report.risk.max_drawdown:.2%}")
    if report.risk.collapse_timing_expected:
        print(f"  Collapse Timing:      Day {report.risk.collapse_timing_expected}")
    
    print(f"\n💚 HEALTH METRICS")
    print(f"  Financial Vibe:   {report.health.financial_vibe.upper()}")
    print(f"  Pet State:        {report.health.pet_state.title()}")
    print(f"  Volatility Index: {report.health.volatility_index:.4f}")
    print(f"  Stress Score:     {report.health.stress_score:.1f}/100")
    
    print(f"\n📈 SCORE METRICS")
    print(f"  Final Credit Score: {report.scores.final_credit_score:.0f}")
    print(f"  Credit Change:      {report.scores.credit_score_change:+.0f}")
    print(f"  RSI (Resilience):   {report.scores.rsi:.1f}/100")
    print(f"    - Shock Resistance: {report.scores.rsi_components['shock_resistance']:.1f}")
    print(f"    - Recovery Ability: {report.scores.rsi_components['recovery_ability']:.1f}")
    print(f"    - Liquidity Buffer: {report.scores.rsi_components['liquidity_buffer']:.1f}")
    
    print(f"\n💼 ASSET METRICS")
    print(f"  Net Asset Value:  ${report.assets.nav:,.2f}")
    print(f"  Liquidity Ratio:  {report.assets.liquidity_ratio:.2%}")
    print(f"  Total Assets:     ${report.assets.total_assets:,.2f}")
    print(f"  Total Liabilities: ${report.assets.total_liabilities:,.2f}")
    
    if report.warnings:
        print(f"\n⚠️  WARNINGS ({len(report.warnings)})")
        for warning in report.warnings[:5]:
            print(f"  • {warning}")
    
    # Export report to JSON
    report_dict = report.to_dict()
    
    print(f"\n✓ Report can be exported to JSON")
    print(f"  Keys: {', '.join(list(report_dict.keys())[:8])}...")
    print()


def example_validation_framework():
    """Demonstrate validation framework."""
    print("=" * 70)
    print("Validation Framework")
    print("=" * 70)
    
    validator = SystemValidator()
    
    # Setup components to validate
    exchange_engine = ExchangeRateEngine(base_currency="USD", seed=999)
    exchange_engine.register_currency_pair(
        CurrencyPair("USD", "EUR", Decimal("0.85"), Decimal("0.003"))
    )
    
    # Create dependency graph
    from future_wallet.dependencies.dag import Component, ComponentType
    
    graph = EnhancedDependencyGraph()
    
    def dummy_func(state, dependencies, **kwargs):
        return {}
    
    graph.add_component(Component("a", "A", ComponentType.INCOME, dummy_func))
    graph.add_component(Component("b", "B", ComponentType.EXPENSE, dummy_func, ["a"]))
    graph.add_component(Component("c", "C", ComponentType.TAX, dummy_func, ["b"]))
    
    graph.add_dependency("b", "a")
    graph.add_dependency("c", "b")
    
    print("\nRunning validation checks...\n")
    
    # Run validation
    report = validator.run_full_validation(
        exchange_engine=exchange_engine,
        dependency_graph=graph
    )
    
    # Display results
    print(f"Validation Report:")
    print(f"  Total Checks: {report.total_checks}")
    print(f"  Passed: {report.passed_checks}")
    print(f"  Failed: {report.failed_checks}")
    print(f"  Compliant: {'✓ YES' if report.is_compliant else '✗ NO'}")
    
    print(f"\n✓ Passed Checks:")
    for result in report.info:
        if result.passed:
            print(f"  • {result.check_name}: {result.message}")
    
    if report.errors:
        print(f"\n✗ Failed Checks:")
        for result in report.errors:
            print(f"  • {result.check_name}: {result.message}")
            if result.details:
                print(f"    Details: {result.details}")
    
    if report.warnings:
        print(f"\n⚠️  Warnings:")
        for result in report.warnings:
            print(f"  • {result.check_name}: {result.message}")
    
    print()


def example_dynamic_dag():
    """Demonstrate dynamic DAG updates."""
    print("=" * 70)
    print("Dynamic Dependency Graph Updates")
    print("=" * 70)
    
    from future_wallet.dependencies.dag import Component, ComponentType
    
    graph = EnhancedDependencyGraph()
    
    def dummy_func(state, dependencies, **kwargs):
        return {"value": 100}
    
    # Add initial components
    print("\nBuilding initial dependency graph...")
    
    components = [
        Component("income", "Income", ComponentType.INCOME, dummy_func),
        Component("expenses", "Expenses", ComponentType.EXPENSE, dummy_func),
        Component("taxes", "Taxes", ComponentType.TAX, dummy_func, ["income"])
    ]
    
    for comp in components:
        graph.add_component(comp)
    
    graph.add_dependency("taxes", "income")
    
    print(f"✓ Initial graph: {len(graph.components)} components")
    print(f"  Execution order: {' → '.join(graph.get_execution_order())}")
    
    # Simulate execution
    print("\n\nSimulating execution...")
    graph.begin_execution()
    print(f"✓ Execution started (updates will be queued)")
    
    # Try to add component during execution
    new_comp = Component("savings", "Savings", ComponentType.CUSTOM, dummy_func, ["income", "expenses"])
    graph.safe_add_component(new_comp)
    graph.safe_add_dependency("savings", "income")
    graph.safe_add_dependency("savings", "expenses")
    
    print(f"  Queued: Add 'savings' component")
    print(f"  Current components: {len(graph.components)} (unchanged during execution)")
    
    # End execution
    graph.end_execution()
    print(f"\n✓ Execution completed, applying queued updates...")
    print(f"  Updated components: {len(graph.components)}")
    print(f"  New execution order: {' → '.join(graph.get_execution_order())}")
    
    # Analyze impact
    impact = graph.get_component_impact("income")
    print(f"\n\nComponent Impact Analysis for 'income':")
    print(f"  Direct dependents: {', '.join(impact['dependents'])}")
    print(f"  Transitive impact: {', '.join(impact['transitive_impact'])}")
    
    # Validate potential update
    test_comp = Component("debt", "Debt", ComponentType.LIABILITY, dummy_func, ["savings"])
    
    is_valid= graph.validate_update(component_to_add=test_comp)
    print(f"\n\nValidating potential addition of 'debt' component:")
    print(f"  Would create cycle: {not is_valid}")
    print(f"  Safe to add: {'✓ YES' if is_valid else '✗ NO'}")
    
    print()


if __name__ == "__main__":
    example_long_term_memory()
    example_simulation_branching()
    example_comprehensive_reporting()
    example_validation_framework()
    example_dynamic_dag()
    
    print("=" * 70)
    print("All advanced examples completed successfully!")
    print("=" * 70)
