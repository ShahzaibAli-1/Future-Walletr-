"""
FastAPI Backend for Future Wallet Engine
Provides REST API for financial simulations, reporting, and scenario analysis.
"""

import sys
from pathlib import Path

# Add parent directory to Python path to find future_wallet module
backend_dir = Path(__file__).parent
project_root = backend_dir.parent
sys.path.insert(0, str(project_root))

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import date, datetime, timedelta
from decimal import Decimal
import uuid
import json

# Import Future Wallet components
from future_wallet.core.engine import FutureWalletEngine, SimulationConfig, FinancialState
from future_wallet.currency.exchange import ExchangeRateEngine, CurrencyPair
from future_wallet.assets.portfolio import AssetPortfolio, Asset, AssetType
from future_wallet.memory.metrics import LongTermMemory, FinancialShock
from future_wallet.branching.snapshots import SnapshotManager
from future_wallet.reporting.outputs import ReportGenerator
from future_wallet.validation.validators import SystemValidator


# Initialize FastAPI app
app = FastAPI(
    title="Future Wallet API",
    description="Financial modeling and simulation platform",
    version="1.0.0"
)

# CORS middleware for frontend
# Update these origins after deploying frontend to Vercel/Netlify
allowed_origins = [
    "http://localhost:3000",
    "http://localhost:3001", 
    "http://localhost:5173",
    # Add your production frontend URL here after deployment
    # "https://your-app.vercel.app",
    # "https://your-custom-domain.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (replace with database in production)
simulations: Dict[str, Any] = {}
snapshots_manager = SnapshotManager()


# Pydantic Models
class SimulationConfigRequest(BaseModel):
    start_date: str
    end_date: str
    seed: int = 42
    base_currency: str = "USD"


class InitialStateRequest(BaseModel):
    liquid_assets: Dict[str, float]
    liabilities: Dict[str, float]
    credit_score: float = 700.0


class AssetRequest(BaseModel):
    id: str
    name: str
    asset_type: str
    currency: str
    initial_value: float
    volatility: float = 0.0
    yield_rate: float = 0.0
    liquidity_penalty: float = 0.0
    minimum_hold_days: int = 0


class SimulationRequest(BaseModel):
    config: SimulationConfigRequest
    initial_state: InitialStateRequest
    assets: List[AssetRequest] = []
    currency_pairs: List[Dict[str, Any]] = []


class FinancialShockRequest(BaseModel):
    date: str
    magnitude: float
    type: str
    description: str


class BranchRequest(BaseModel):
    name: str
    snapshot_id: str
    modifications: Dict[str, Any]


# Helper functions
def decimal_to_float(obj):
    """Convert Decimal objects to float for JSON serialization."""
    if isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, dict):
        return {k: decimal_to_float(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [decimal_to_float(item) for item in obj]
    return obj


def date_to_str(obj):
    """Convert date objects to string."""
    if isinstance(obj, date):
        return obj.isoformat()
    elif isinstance(obj, dict):
        return {k: date_to_str(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [date_to_str(item) for item in obj]
    return obj


# API Endpoints

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Future Wallet API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "simulations": "/simulations",
            "reports": "/reports",
            "snapshots": "/snapshots",
            "validation": "/validation"
        }
    }


@app.post("/simulations")
async def create_simulation(request: SimulationRequest):
    """Create and run a new simulation."""
    import traceback
    try:
        sim_id = str(uuid.uuid4())
        
        # Parse dates
        start_date = datetime.fromisoformat(request.config.start_date).date()
        end_date = datetime.fromisoformat(request.config.end_date).date()
        
        # Create simulation config
        config = SimulationConfig(
            start_date=start_date,
            end_date=end_date,
            seed=request.config.seed,
            base_currency=request.config.base_currency
        )
        
        # Initialize engines
        engine = FutureWalletEngine(config)
        exchange_engine = ExchangeRateEngine(
            base_currency=request.config.base_currency,
            seed=request.config.seed
        )
        portfolio = AssetPortfolio(seed=request.config.seed)
        memory = LongTermMemory()
        
        # Setup currency pairs
        for pair_data in request.currency_pairs:
            pair = CurrencyPair(
                from_currency=pair_data["from_currency"],
                to_currency=pair_data["to_currency"],
                base_rate=Decimal(str(pair_data["base_rate"])),
                volatility=Decimal(str(pair_data.get("volatility", 0.005)))
            )
            exchange_engine.register_currency_pair(pair)
        
        # Add assets to portfolio
        for asset_req in request.assets:
            asset = Asset(
                id=asset_req.id,
                name=asset_req.name,
                asset_type=AssetType(asset_req.asset_type),
                currency=asset_req.currency,
                initial_value=Decimal(str(asset_req.initial_value)),
                current_value=Decimal(str(asset_req.initial_value)),
                purchase_date=start_date,
                volatility=Decimal(str(asset_req.volatility)),
                yield_rate=Decimal(str(asset_req.yield_rate)),
                liquidity_penalty=Decimal(str(asset_req.liquidity_penalty)),
                minimum_hold_days=asset_req.minimum_hold_days
            )
            portfolio.add_asset(asset)
        
        # Create initial state
        initial_state = FinancialState(
            date=start_date,
            liquid_assets={k: Decimal(str(v)) for k, v in request.initial_state.liquid_assets.items()},
            liabilities={k: Decimal(str(v)) for k, v in request.initial_state.liabilities.items()},
            credit_score=Decimal(str(request.initial_state.credit_score))
        )
        
        engine.initialize_state(initial_state)
        
        # Run simulation
        current_date = start_date
        trajectory = []
        
        while current_date <= end_date:
            if current_date > start_date:
                engine.advance_day()
            
            portfolio.update_valuations(current_date)
            
            state = engine.get_current_state()
            exchange_rates = {
                request.config.base_currency: Decimal("1")
            }
            
            net_worth = state.net_worth(request.config.base_currency, exchange_rates)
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
            
            # Store daily snapshot
            trajectory.append({
                "date": current_date.isoformat(),
                "net_worth": float(net_worth),
                "liquid_assets": decimal_to_float(state.liquid_assets),
                "credit_score": float(state.credit_score),
                "vibe": memory.current_vibe.value,
                "pet_state": memory.current_pet_state.value
            })
            
            current_date = current_date + timedelta(days=1)
        
        # Generate report
        generator = ReportGenerator()
        final_state = engine.get_current_state()
        
        report = generator.generate_report(
            simulation_start=start_date,
            simulation_end=end_date,
            seed=config.seed,
            states=engine.states,
            memory_summary=memory.get_summary(final_state.date),
            portfolio_summary=portfolio.get_portfolio_summary(final_state.date),
            exchange_rates=exchange_rates
        )
        
        # Store simulation data
        simulations[sim_id] = {
            "id": sim_id,
            "config": config,
            "engine": engine,
            "portfolio": portfolio,
            "memory": memory,
            "exchange_engine": exchange_engine,
            "report": report,
            "trajectory": trajectory,
            "created_at": datetime.now().isoformat()
        }
        
        return {
            "simulation_id": sim_id,
            "status": "completed",
            "trajectory": trajectory,
            "report": decimal_to_float(report.to_dict())
        }
        
    except Exception as e:
        # Log the full traceback for debugging
        error_trace = traceback.format_exc()
        print(f"ERROR in create_simulation: {error_trace}")
        raise HTTPException(status_code=500, detail=f"{str(e)}\n{error_trace}")


@app.get("/simulations/{simulation_id}")
async def get_simulation(simulation_id: str):
    """Get simulation details and trajectory."""
    if simulation_id not in simulations:
        raise HTTPException(status_code=404, detail="Simulation not found")
    
    sim = simulations[simulation_id]
    
    return {
        "simulation_id": simulation_id,
        "trajectory": sim["trajectory"],
        "report": decimal_to_float(sim["report"].to_dict()),
        "created_at": sim["created_at"]
    }


@app.get("/simulations/{simulation_id}/report")
async def get_simulation_report(simulation_id: str):
    """Get detailed simulation report."""
    if simulation_id not in simulations:
        raise HTTPException(status_code=404, detail="Simulation not found")
    
    report = simulations[simulation_id]["report"]
    return decimal_to_float(report.to_dict())


@app.post("/simulations/{simulation_id}/shocks")
async def add_shock(simulation_id: str, shock: FinancialShockRequest):
    """Add a financial shock to the simulation memory."""
    if simulation_id not in simulations:
        raise HTTPException(status_code=404, detail="Simulation not found")
    
    memory = simulations[simulation_id]["memory"]
    
    shock_obj = FinancialShock(
        date=datetime.fromisoformat(shock.date).date(),
        magnitude=Decimal(str(shock.magnitude)),
        type=shock.type,
        description=shock.description
    )
    
    memory.record_shock(shock_obj)
    
    return {"status": "shock recorded", "shock": shock.dict()}


@app.post("/simulations/{simulation_id}/snapshots")
async def create_snapshot(simulation_id: str, description: str = "Manual snapshot"):
    """Create a snapshot of the current simulation state."""
    if simulation_id not in simulations:
        raise HTTPException(status_code=404, detail="Simulation not found")
    
    sim = simulations[simulation_id]
    final_state = sim["engine"].get_current_state()
    
    snapshot = snapshots_manager.create_snapshot(
        timestamp=final_state.date,
        description=description,
        liquid_assets=final_state.liquid_assets,
        illiquid_assets=final_state.illiquid_assets,
        liabilities=final_state.liabilities,
        credit_score=final_state.credit_score,
        portfolio_assets={},
        memory_state=sim["memory"].get_summary(final_state.date)
    )
    
    return {
        "snapshot_id": snapshot.snapshot_id,
        "timestamp": snapshot.timestamp.isoformat(),
        "description": snapshot.description
    }


@app.get("/snapshots")
async def list_snapshots():
    """List all snapshots."""
    snapshots = snapshots_manager.list_snapshots()
    
    return {
        "snapshots": [
            {
                "snapshot_id": s.snapshot_id,
                "timestamp": s.timestamp.isoformat(),
                "description": s.description,
                "parent_snapshot_id": s.parent_snapshot_id
            }
            for s in snapshots
        ]
    }


@app.get("/snapshots/{snapshot_id}")
async def get_snapshot(snapshot_id: str):
    """Get snapshot details."""
    snapshot = snapshots_manager.get_snapshot(snapshot_id)
    
    if not snapshot:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    
    return {
        "snapshot_id": snapshot.snapshot_id,
        "timestamp": snapshot.timestamp.isoformat(),
        "description": snapshot.description,
        "liquid_assets": decimal_to_float(snapshot.liquid_assets),
        "liabilities": decimal_to_float(snapshot.liabilities),
        "credit_score": float(snapshot.credit_score),
        "memory_state": snapshot.memory_state
    }


@app.post("/snapshots/{snapshot_id}/branches")
async def create_branch(snapshot_id: str, branch: BranchRequest):
    """Create a new simulation branch from a snapshot."""
    snapshot = snapshots_manager.get_snapshot(snapshot_id)
    
    if not snapshot:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    
    branch_obj = snapshots_manager.create_branch(
        name=branch.name,
        parent_snapshot_id=snapshot_id,
        modifications=branch.modifications
    )
    
    return {
        "branch_id": branch_obj.branch_id,
        "name": branch_obj.name,
        "parent_snapshot_id": branch_obj.parent_snapshot_id,
        "start_date": branch_obj.start_date.isoformat()
    }


@app.get("/validation")
async def run_validation():
    """Run system validation checks."""
    validator = SystemValidator()
    
    # Create test components
    from future_wallet.currency.exchange import ExchangeRateEngine, CurrencyPair
    from future_wallet.dependencies.enhanced_dag import EnhancedDependencyGraph
    from future_wallet.dependencies.dag import Component, ComponentType
    
    exchange_engine = ExchangeRateEngine(base_currency="USD", seed=999)
    exchange_engine.register_currency_pair(
        CurrencyPair("USD", "EUR", Decimal("0.85"), Decimal("0.003"))
    )
    
    graph = EnhancedDependencyGraph()
    
    def dummy_func(state, dependencies, **kwargs):
        return {}
    
    graph.add_component(Component("a", "A", ComponentType.INCOME, dummy_func))
    graph.add_component(Component("b", "B", ComponentType.EXPENSE, dummy_func, ["a"]))
    graph.add_dependency("b", "a")
    
    # Run validation
    report = validator.run_full_validation(
        exchange_engine=exchange_engine,
        dependency_graph=graph
    )
    
    return decimal_to_float(report.to_dict())


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_simulations": len(simulations),
        "total_snapshots": len(snapshots_manager.snapshots)
    }


if __name__ == "__main__":
    import uvicorn
    
    print("=" * 50)
    print("Future Wallet API Server")
    print("=" * 50)
    print("Starting server on http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    print("=" * 50)
    
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
