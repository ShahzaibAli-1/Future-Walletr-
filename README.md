# Future Wallet Engine

A **deterministic financial modeling platform** that simulates the evolution of a user's economic state with daily granularity.

## Overview

The Future Wallet engine processes structured inputs (income, expenses, liabilities, and behavioral attributes) to produce high-resolution financial trajectories. Built with strict determinism guarantees, the engine ensures bit-exact identical outputs given identical seeds and inputs.

## Key Features

### ✅ Core Capabilities

- **Deterministic Execution**: Reproducible results with seed-based randomization
- **Daily Granularity**: All computations and state transitions at day-level precision
- **Multi-Currency Support**: Global financial operations with volatility management
- **Asset Portfolio Management**: Liquid, illiquid, yield-generating, and volatile assets
- **Credit Scoring**: Gradual evolution based on debt ratios and payment patterns
- **Progressive Taxation**: Support for multiple jurisdictions and gain types
- **DAG Dependency Resolution**: Automatic ordering of inter-component dependencies

### 🚀 Advanced Features

- **Long-Term Memory**: Rolling metrics tracking shock clustering, recovery slopes, and behavioral evolution
- **Financial Vibe & Pet State**: Qualitative indicators derived from quantitative volatility
- **Simulation Branching**: State snapshotting for parallel what-if scenario exploration
- **Comprehensive Reporting**: Statistical distributions, risk metrics, health indicators, and resilience scores
- **Dynamic DAG Updates**: Safe structural changes during execution without inconsistent states
- **Validation Framework**: Compliance checking for currency precision, snapshot determinism, tax alignment, and DAG stability

## Architecture

```
future_wallet/
├── core/           # Core engine and simulation logic
├── currency/       # Multi-currency and exchange rate management
├── assets/         # Asset portfolio and liquidity engine
├── credit/         # Credit scoring system
├── tax/            # Taxation with progressive brackets
├── dependencies/   # DAG dependency resolver with dynamic updates
├── memory/         # Long-term memory and behavioral metrics
├── branching/      # Simulation snapshots and branching
├── reporting/      # Comprehensive output generation
└── validation/     # Compliance validation framework
```

## Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

## Quick Start

### Basic Simulation

```python
from datetime import date
from decimal import Decimal
from future_wallet.core.engine import FutureWalletEngine, SimulationConfig, FinancialState

# Configure simulation
config = SimulationConfig(
    start_date=date(2024, 1, 1),
    end_date=date(2024, 12, 31),
    seed=42,
    base_currency="USD"
)

# Initialize engine
engine = FutureWalletEngine(config)

# Set initial state
initial_state = FinancialState(
    date=config.start_date,
    liquid_assets={"USD": Decimal("10000")},
    liabilities={"USD": Decimal("5000")},
    credit_score=Decimal("700")
)

engine.initialize_state(initial_state)

# Run simulation
states = engine.run_simulation()

print(f"Generated {len(states)} daily states")
```

### Multi-Currency Operations

```python
from future_wallet.currency.exchange import ExchangeRateEngine, CurrencyPair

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

# Get exchange rate for specific date
rate = exchange_engine.get_rate("USD", "EUR", date(2024, 6, 15))

# Convert amounts
eur_amount = exchange_engine.convert(
    Decimal("1000"), "USD", "EUR", date(2024, 6, 15)
)
```

### Asset Portfolio Management

```python
from future_wallet.assets.portfolio import AssetPortfolio, Asset, AssetType

portfolio = AssetPortfolio(seed=42)

# Add volatile asset
portfolio.add_asset(Asset(
    id="stock_aapl",
    name="Apple Stock",
    asset_type=AssetType.VOLATILE,
    currency="USD",
    initial_value=Decimal("10000"),
    current_value=Decimal("10000"),
    purchase_date=date(2024, 1, 1),
    volatility=Decimal("0.02"),
    yield_rate=Decimal("0.05"),
    liquidity_penalty=Decimal("0.01")
))

# Update valuations daily
portfolio.update_valuations(date(2024, 1, 2))

# Auto-liquidate for deficit
raised = portfolio.auto_liquidate_for_deficit(
    deficit=Decimal("3000"),
    current_date=date(2024, 1, 2)
)
```

### Credit Scoring

```python
from future_wallet.credit.scoring import CreditScoringEngine, PaymentRecord, PaymentStatus

credit_engine = CreditScoringEngine(initial_score=Decimal("650"))

# Record payment
payment = PaymentRecord(
    date=date(2024, 1, 15),
    debt_id="mortgage_001",
    amount_due=Decimal("1000"),
    amount_paid=Decimal("1000"),
    days_late=0,
    status=PaymentStatus.ON_TIME
)

credit_engine.record_payment(payment)

# Calculate score
score = credit_engine.get_score_value(
    total_debt=Decimal("150000"),
    annual_income=Decimal("80000"),
    account_age_days=365 * 5
)
```

### Taxation

```python
from future_wallet.tax.taxation import TaxEngine, TaxableIncome, create_us_tax_jurisdiction

tax_engine = TaxEngine()
tax_engine.register_jurisdiction(create_us_tax_jurisdiction())

income = TaxableIncome(
    ordinary_income=Decimal("120000"),
    long_term_capital_gains=Decimal("15000")
)

tax_calc = tax_engine.calculate_tax(income, "US_Federal_Single", 2024)
print(f"Total Tax: ${tax_calc.total_tax:,.2f}")
print(f"Effective Rate: {tax_calc.effective_rate:.2%}")
```

## Advanced Features

### Long-Term Memory & Behavioral Metrics

Track rolling metrics for behavioral evolution:

```python
from future_wallet.memory.metrics import LongTermMemory, FinancialShock

memory = LongTermMemory(window_days=365)

# Record financial shock
shock = FinancialShock(
    date=date(2024, 6, 15),
    magnitude=Decimal("0.15"),  # 15% of net worth
    type="expense",
    description="Emergency medical expense"
)
memory.record_shock(shock)

# Update daily
memory.update(
    current_date=date(2024, 6, 15),
    net_worth=Decimal("50000"),
    liquidity_ratio=Decimal("0.7"),
    credit_score=Decimal("720")
)

# Get metrics
summary = memory.get_summary(date(2024, 6, 15))
print(f"Financial Vibe: {summary['vibe']}")  # thriving, stable, stressed, critical
print(f"Pet State: {summary['pet_state']}")  # happy, content, worried, distressed
print(f"Shock Clustering Density: {summary['shock_clustering_density']}")
print(f"Recovery Slope: {summary['recovery_slope']}")
```

### Simulation Branching & Snapshots

Create parallel what-if scenarios:

```python
from future_wallet.branching.snapshots import SnapshotManager

snapshot_mgr = SnapshotManager()

# Create snapshot at day 15
snapshot = snapshot_mgr.create_snapshot(
    timestamp=date(2024, 1, 15),
    description="Baseline before major decision",
    liquid_assets=state.liquid_assets,
    illiquid_assets=state.illiquid_assets,
    liabilities=state.liabilities,
    credit_score=state.credit_score,
    portfolio_assets=portfolio_data,
    memory_state=memory_data
)

# Create alternative branch
branch = snapshot_mgr.create_branch(
    name="High-Risk Investment Scenario",
    parent_snapshot_id=snapshot.snapshot_id,
    modifications={"investment": Decimal("20000")}
)

# Restore and simulate alternate timeline
restored = snapshot_mgr.restore_snapshot(snapshot.snapshot_id)

# Compare outcomes
comparison = snapshot_mgr.compare_snapshots(snapshot_1, snapshot_2)
```

### Comprehensive Output Reports

Generate detailed simulation reports with all required metrics:

```python
from future_wallet.reporting.outputs import ReportGenerator

generator = ReportGenerator()

report = generator.generate_report(
    simulation_start=config.start_date,
    simulation_end=config.end_date,
    seed=config.seed,
    states=engine.states,
    memory_summary=memory.get_summary(final_date),
    portfolio_summary=portfolio.get_portfolio_summary(final_date),
    exchange_rates=exchange_rates
)

# Access comprehensive metrics
print(f"Expected Balance: ${report.finality.expected_balance:,.2f}")
print(f"5th Percentile: ${report.finality.percentile_5th:,.2f}")
print(f"95th Percentile: ${report.finality.percentile_95th:,.2f}")

print(f"Collapse Probability: {report.risk.collapse_probability:.2%}")
print(f"Max Drawdown: {report.risk.max_drawdown:.2%}")

print(f"Financial Vibe: {report.health.financial_vibe}")
print(f"RSI (Resilience): {report.scores.rsi:.1f}/100")
print(f"Liquidity Ratio: {report.assets.liquidity_ratio:.2%}")

# Export to JSON
report_dict = report.to_dict()
```

### Validation Framework

Ensure compliance with system requirements:

```python
from future_wallet.validation.validators import SystemValidator

validator = SystemValidator()

# Run comprehensive validation
validation_report = validator.run_full_validation(
    exchange_engine=exchange_engine,
    states=original_states,
    restored_states=restored_states,
    snapshot_date=snapshot_date,
    realized_gains=capital_gains,
    tax_calculation=tax_calc,
    dependency_graph=dag_graph
)

print(f"Compliant: {validation_report.is_compliant}")
print(f"Passed: {validation_report.passed_checks}/{validation_report.total_checks}")

# Check specific compliance conditions
# ✓ Currency conversion precision
# ✓ Snapshot restoration determinism
# ✓ Tax-asset gain alignment
# ✓ DAG stability (no cycles or infinite loops)
```

### Dynamic Dependency Updates

Safely modify dependency graph during execution:

```python
from future_wallet.dependencies.enhanced_dag import EnhancedDependencyGraph

graph = EnhancedDependencyGraph()

# Start execution
graph.begin_execution()

# Queue updates during execution (applied after)
graph.safe_add_component(new_component)
graph.safe_add_dependency(from_id, to_id)

# End execution (applies queued changes)
graph.end_execution()

# Validate before applying
is_safe = graph.validate_update(component_to_add=test_component)

# Analyze impact
impact = graph.get_component_impact("income")
print(f"Direct dependents: {impact['dependents']}")
print(f"Transitive impact: {impact['transitive_impact']}")
```

## Examples

Run the comprehensive examples:

```bash
# Basic functionality
python example_usage.py
python test_integration.py

# Advanced features
python advanced_examples.py
```

## Key Constraints

### Determinism
Given identical seeds and inputs, the engine produces bit-exact identical outputs. All random processes use seeded RNGs.

### Daily Horizon
All computations, state transitions, and environmental influences are calculated at daily granularity (not monthly or yearly aggregations).

### Structural Complexity
The engine resolves a Directed Acyclic Graph (DAG) of inter-component dependencies to ensure correct computation ordering.

## Technical Details

### Precision
All financial calculations use Python's `Decimal` type with 28-digit precision to avoid floating-point errors.

### Asset Liquidation
Assets are automatically liquidated under deficit conditions according to:
- Priority rules (liquid → volatile → illiquid)
- Liquidity penalties
- Lock constraints

### Credit Score Formula

The credit score evolves based on:

```
CS_{t+1} = f(Debt Ratio, Punctuality, Restructuring, History)
```

Components:
- **Debt Ratio**: Total debt / annual income thresholds
- **Punctuality**: Weighted payment history (recency matters)
- **Restructuring**: Penalties for debt modifications
- **History**: Length of credit history bonus

### Tax Calculation

Progressive brackets with separate treatment for:
- Ordinary income (wages, short-term gains)
- Preferential income (long-term gains, qualified dividends)
- Deductions and exemptions

### Output Schema

Every simulation run returns a comprehensive data packet:

| Category | Metric | Description |
|----------|--------|-------------|
| **Finality** | Balance (Exp, 5th, 95th) | Statistical distribution of final state |
| **Risk** | Collapse Prob. & Timing | Probability and temporal density of bankruptcy |
| **Health** | Financial Vibe & Pet State | Qualitative status of financial ecosystem |
| **Scores** | Credit Score & RSI | Evolution of credibility and Shock Resilience |
| **Assets** | NAV & Liquidity Ratio | Net Asset Value and immediately usable funds |

**Resilience Score Index (RSI)** components:
- Shock Resistance (30%): Lower shock clustering = higher score
- Recovery Ability (30%): Faster balance restoration = higher score  
- Liquidity Buffer (20%): Higher liquidity ratio = higher score
- Credit Strength (10%): Better credit score = higher score
- Drawdown Control (10%): Lower maximum drawdown = higher score

## Dependencies

- `numpy>=1.24.0` - Numerical operations
- `pandas>=2.0.0` - Time-series data
- `pydantic>=2.0.0` - Data validation
- `pytest>=7.4.0` - Testing framework

## Project Status

**Current Version**: 0.2.0

### ✅ Implemented

**Core Systems:**
- Core engine with daily state evolution
- Multi-currency with exchange rate volatility
- Asset portfolio with liquidation logic
- Credit scoring system
- Progressive taxation
- DAG dependency resolver

**Advanced Features:**
- Long-term memory and behavioral metrics
  - Shock clustering density tracking
  - Recovery slope analysis
  - Financial vibe and pet state indicators
- Simulation branching and snapshots
  - State snapshotting at any point
  - Parallel what-if scenario execution
  - Trajectory comparison and merging
- Comprehensive output reporting
  - Finality metrics (statistical distributions)
  - Risk metrics (collapse probability, drawdowns)
  - Health metrics (vibe, volatility, stress)
  - Score metrics (credit, RSI/resilience)
  - Asset metrics (NAV, liquidity ratios)
- Validation framework
  - Currency precision validation
  - Snapshot restoration determinism
  - Tax-asset alignment checks
  - DAG stability verification
- Dynamic dependency management
  - Safe structural updates during execution
  - Impact analysis for components
  - Cycle detection and prevention

### 🚧 Future Enhancements
- Transaction processing layer
- Income/expense stream definitions
- Behavioral parameter learning
- Machine learning forecasting
- API interface (REST/GraphQL)
- Visualization dashboard
- Multi-scenario Monte Carlo analysis
- Custom shock pattern definitions

## Validation Compliance

The implementation ensures compliance with all specified conditions:

✅ **Currency Precision**: Conversion maintains floating-point integrity with <0.01% tolerance  
✅ **Snapshot Determinism**: Restoration produces bit-exact identical trajectories  
✅ **Tax Alignment**: Tax liabilities match realized asset gains within tolerance  
✅ **DAG Stability**: Dependency resolution prevents infinite loops and cycles

## License

MIT License - See LICENSE file for details

## Contributing

Contributions welcome! Please ensure:
- All financial calculations use `Decimal` type
- Determinism is preserved (no unseeded random)
- Tests verify bit-exact reproducibility
- Daily granularity is maintained

---

**Future Wallet Engine** - Deterministic Financial Modeling with Daily Precision
