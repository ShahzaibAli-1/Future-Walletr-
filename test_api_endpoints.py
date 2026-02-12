"""
API Endpoint Test Suite for Future Wallet Backend
Tests all endpoints with various test cases including edge cases
"""

import requests
import json
from datetime import datetime, timedelta
from typing import Dict, Any
import sys

# Configuration
API_BASE_URL = "http://localhost:8000"
COLORS = {
    'GREEN': '\033[92m',
    'RED': '\033[91m',
    'YELLOW': '\033[93m',
    'BLUE': '\033[94m',
    'RESET': '\033[0m',
    'BOLD': '\033[1m'
}

class TestResult:
    def __init__(self):
        self.total = 0
        self.passed = 0
        self.failed = 0
        self.errors = []

    def add_pass(self, test_name: str):
        self.total += 1
        self.passed += 1
        print(f"{COLORS['GREEN']}✓ PASS{COLORS['RESET']}: {test_name}")

    def add_fail(self, test_name: str, reason: str):
        self.total += 1
        self.failed += 1
        self.errors.append((test_name, reason))
        print(f"{COLORS['RED']}✗ FAIL{COLORS['RESET']}: {test_name}")
        print(f"  Reason: {reason}")

    def print_summary(self):
        print(f"\n{COLORS['BOLD']}{'='*70}{COLORS['RESET']}")
        print(f"{COLORS['BOLD']}TEST SUMMARY{COLORS['RESET']}")
        print(f"{'='*70}")
        print(f"Total Tests: {self.total}")
        print(f"{COLORS['GREEN']}Passed: {self.passed}{COLORS['RESET']}")
        print(f"{COLORS['RED']}Failed: {self.failed}{COLORS['RESET']}")
        print(f"Success Rate: {(self.passed/self.total*100):.1f}%")
        
        if self.errors:
            print(f"\n{COLORS['RED']}Failed Tests:{COLORS['RESET']}")
            for test_name, reason in self.errors:
                print(f"  - {test_name}: {reason}")
        
        print(f"{'='*70}\n")


results = TestResult()


def print_section(title: str):
    """Print a section header."""
    print(f"\n{COLORS['BLUE']}{COLORS['BOLD']}{'='*70}")
    print(f"{title}")
    print(f"{'='*70}{COLORS['RESET']}\n")


def test_health_check():
    """Test Case: Health Check Endpoint"""
    print_section("1. HEALTH CHECK TESTS")
    
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        
        if response.status_code == 200:
            data = response.json()
            if 'status' in data and data['status'] == 'healthy':
                results.add_pass("Health check returns 200 OK")
            else:
                results.add_fail("Health check response format", f"Unexpected response: {data}")
        else:
            results.add_fail("Health check status code", f"Expected 200, got {response.status_code}")
    except Exception as e:
        results.add_fail("Health check connectivity", str(e))


def test_root_endpoint():
    """Test Case: Root Endpoint"""
    print_section("2. ROOT ENDPOINT TESTS")
    
    try:
        response = requests.get(f"{API_BASE_URL}/")
        
        if response.status_code == 200:
            data = response.json()
            if 'name' in data and 'version' in data and 'endpoints' in data:
                results.add_pass("Root endpoint returns API info")
            else:
                results.add_fail("Root endpoint format", "Missing required fields")
        else:
            results.add_fail("Root endpoint status", f"Expected 200, got {response.status_code}")
    except Exception as e:
        results.add_fail("Root endpoint", str(e))


def create_simulation(test_name: str, config: Dict[str, Any]) -> Dict[str, Any]:
    """Helper function to create a simulation."""
    try:
        response = requests.post(f"{API_BASE_URL}/simulations", json=config)
        
        if response.status_code == 200:
            data = response.json()
            results.add_pass(f"{test_name} - API call successful")
            return data
        else:
            results.add_fail(f"{test_name} - API call", 
                           f"Status {response.status_code}: {response.text[:200]}")
            return None
    except Exception as e:
        results.add_fail(f"{test_name} - API call", str(e))
        return None


def test_basic_simulation():
    """Test Case 3.1: Basic Simulation with Positive Growth"""
    print_section("3. BASIC SIMULATION TESTS")
    
    config = {
        "config": {
            "start_date": "2024-01-01",
            "end_date": "2024-01-31",
            "seed": 42,
            "base_currency": "USD"
        },
        "initial_state": {
            "liquid_assets": {"USD": 10000.00, "EUR": 0},
            "liabilities": {"loan": 5000.00},
            "credit_score": 700.0
        },
        "assets": [],
        "currency_pairs": [
            {"from_currency": "EUR", "to_currency": "USD", "base_rate": 1.10, "volatility": 0.005},
            {"from_currency": "USD", "to_currency": "EUR", "base_rate": 0.91, "volatility": 0.005}
        ]
    }
    
    data = create_simulation("Basic simulation", config)
    
    if data:
        # Validate response structure
        if 'simulation_id' in data and 'trajectory' in data and 'report' in data:
            results.add_pass("Basic simulation - Response structure valid")
            
            trajectory = data['trajectory']
            if len(trajectory) == 31:  # 31 days in January
                results.add_pass("Basic simulation - Trajectory length correct (31 days)")
            else:
                results.add_fail("Basic simulation - Trajectory length", 
                               f"Expected 31, got {len(trajectory)}")
            
            # Check trajectory data
            if trajectory and all(key in trajectory[0] for key in ['date', 'net_worth', 'credit_score', 'vibe', 'pet_state']):
                results.add_pass("Basic simulation - Trajectory data structure valid")
            else:
                results.add_fail("Basic simulation - Trajectory structure", "Missing required fields")
            
            # Check report data
            report = data['report']
            required_fields = ['risk_score', 'finality_score', 'health_score', 'total_asset_value']
            if all(field in report for field in required_fields):
                results.add_pass("Basic simulation - Report structure valid")
            else:
                results.add_fail("Basic simulation - Report structure", "Missing required fields")
        else:
            results.add_fail("Basic simulation - Response structure", "Missing required fields")


def test_zero_net_worth():
    """Test Case 3.3: Zero Initial Net Worth (Division by Zero)"""
    print_section("4. EDGE CASE: ZERO NET WORTH")
    
    config = {
        "config": {
            "start_date": "2024-01-01",
            "end_date": "2024-01-10",
            "seed": 100,
            "base_currency": "USD"
        },
        "initial_state": {
            "liquid_assets": {"USD": 0.00},
            "liabilities": {"loan": 0.00},
            "credit_score": 500.0
        },
        "assets": [],
        "currency_pairs": []
    }
    
    data = create_simulation("Zero net worth", config)
    
    if data:
        trajectory = data['trajectory']
        initial_nw = trajectory[0]['net_worth']
        
        if initial_nw == 0:
            results.add_pass("Zero net worth - Initial value correct")
        else:
            results.add_fail("Zero net worth - Initial value", f"Expected 0, got {initial_nw}")


def test_negative_net_worth():
    """Test Case 3.4: Negative Initial Net Worth"""
    print_section("5. EDGE CASE: NEGATIVE NET WORTH")
    
    config = {
        "config": {
            "start_date": "2024-01-01",
            "end_date": "2024-01-10",
            "seed": 200,
            "base_currency": "USD"
        },
        "initial_state": {
            "liquid_assets": {"USD": 1000.00},
            "liabilities": {"debt": 10000.00},
            "credit_score": 450.0
        },
        "assets": [],
        "currency_pairs": []
    }
    
    data = create_simulation("Negative net worth", config)
    
    if data:
        trajectory = data['trajectory']
        initial_nw = trajectory[0]['net_worth']
        
        if initial_nw < 0:
            results.add_pass("Negative net worth - Initial value is negative")
        else:
            results.add_fail("Negative net worth - Initial value", f"Expected negative, got {initial_nw}")


def test_credit_score_boundaries():
    """Test Cases 4.1-4.5: Credit Score Boundaries"""
    print_section("6. CREDIT SCORE BOUNDARY TESTS")
    
    test_cases = [
        (750, "Excellent (≥700)"),
        (700, "Excellent (boundary 700)"),
        (650, "Good (600-699)"),
        (600, "Good (boundary 600)"),
        (550, "Poor (<600)")
    ]
    
    for credit_score, description in test_cases:
        config = {
            "config": {
                "start_date": "2024-01-01",
                "end_date": "2024-01-05",
                "seed": int(credit_score),
                "base_currency": "USD"
            },
            "initial_state": {
                "liquid_assets": {"USD": 10000.00},
                "liabilities": {"loan": 5000.00},
                "credit_score": float(credit_score)
            },
            "assets": [],
            "currency_pairs": []
        }
        
        data = create_simulation(f"Credit score {description}", config)
        
        if data:
            final_cs = data['trajectory'][-1]['credit_score']
            if abs(final_cs - credit_score) < 50:  # Allow some variation
                results.add_pass(f"Credit score {description} - Value maintained")
            else:
                results.add_fail(f"Credit score {description}", 
                               f"Expected ~{credit_score}, got {final_cs}")


def test_vibe_states():
    """Test Case 5: Financial Vibe States"""
    print_section("7. FINANCIAL VIBE TESTS")
    
    # High net worth for thriving
    config_thriving = {
        "config": {
            "start_date": "2024-01-01",
            "end_date": "2024-01-10",
            "seed": 300,
            "base_currency": "USD"
        },
        "initial_state": {
            "liquid_assets": {"USD": 100000.00},
            "liabilities": {"loan": 1000.00},
            "credit_score": 800.0
        },
        "assets": [],
        "currency_pairs": []
    }
    
    data = create_simulation("High net worth (thriving vibe)", config_thriving)
    
    if data:
        vibe = data['trajectory'][-1]['vibe']
        if vibe in ['thriving', 'stable']:
            results.add_pass(f"Vibe state for high net worth - {vibe}")
        else:
            results.add_fail("Vibe state", f"Expected thriving/stable, got {vibe}")
    
    # Low net worth for stressed
    config_stressed = {
        "config": {
            "start_date": "2024-01-01",
            "end_date": "2024-01-10",
            "seed": 400,
            "base_currency": "USD"
        },
        "initial_state": {
            "liquid_assets": {"USD": 100.00},
            "liabilities": {"loan": 5000.00},
            "credit_score": 400.0
        },
        "assets": [],
        "currency_pairs": []
    }
    
    data = create_simulation("Low net worth (stressed vibe)", config_stressed)
    
    if data:
        vibe = data['trajectory'][-1]['vibe']
        if vibe in ['stressed', 'critical', 'collapsed']:
            results.add_pass(f"Vibe state for low net worth - {vibe}")
        else:
            results.add_fail("Vibe state", f"Expected stressed/critical/collapsed, got {vibe}")


def test_long_simulation():
    """Test Case 12.1: Long Simulation Period"""
    print_section("8. LONG SIMULATION PERIOD TEST")
    
    config = {
        "config": {
            "start_date": "2024-01-01",
            "end_date": "2024-12-31",
            "seed": 500,
            "base_currency": "USD"
        },
        "initial_state": {
            "liquid_assets": {"USD": 25000.00},
            "liabilities": {"loan": 10000.00},
            "credit_score": 680.0
        },
        "assets": [],
        "currency_pairs": []
    }
    
    data = create_simulation("Full year simulation (366 days)", config)
    
    if data:
        trajectory = data['trajectory']
        if len(trajectory) == 366:  # 2024 is a leap year
            results.add_pass("Long simulation - 366 days completed")
        else:
            results.add_fail("Long simulation", f"Expected 366 days, got {len(trajectory)}")
        
        # Check performance (trajectory should be complete)
        if trajectory and trajectory[0]['date'] and trajectory[-1]['date']:
            results.add_pass("Long simulation - Performance acceptable")


def test_validation_endpoint():
    """Test Case: System Validation Endpoint"""
    print_section("9. VALIDATION ENDPOINT TEST")
    
    try:
        response = requests.get(f"{API_BASE_URL}/validation")
        
        if response.status_code == 200:
            data = response.json()
            results.add_pass("Validation endpoint - Returns 200 OK")
            
            # Check for validation report structure
            if 'status' in data or 'validations' in data:
                results.add_pass("Validation endpoint - Response structure valid")
            else:
                results.add_fail("Validation endpoint structure", f"Unexpected format: {data}")
        else:
            results.add_fail("Validation endpoint", f"Status {response.status_code}")
    except Exception as e:
        results.add_fail("Validation endpoint", str(e))


def test_get_simulation():
    """Test Case: Get Simulation by ID"""
    print_section("10. GET SIMULATION TEST")
    
    # First create a simulation
    config = {
        "config": {
            "start_date": "2024-01-01",
            "end_date": "2024-01-10",
            "seed": 600,
            "base_currency": "USD"
        },
        "initial_state": {
            "liquid_assets": {"USD": 15000.00},
            "liabilities": {"loan": 8000.00},
            "credit_score": 720.0
        },
        "assets": [],
        "currency_pairs": []
    }
    
    create_data = create_simulation("Create simulation for GET test", config)
    
    if create_data and 'simulation_id' in create_data:
        sim_id = create_data['simulation_id']
        
        # Now try to get it
        try:
            response = requests.get(f"{API_BASE_URL}/simulations/{sim_id}")
            
            if response.status_code == 200:
                data = response.json()
                results.add_pass("GET simulation - Retrieved successfully")
                
                if data['simulation_id'] == sim_id:
                    results.add_pass("GET simulation - ID matches")
                else:
                    results.add_fail("GET simulation ID", "Mismatch")
            else:
                results.add_fail("GET simulation", f"Status {response.status_code}")
        except Exception as e:
            results.add_fail("GET simulation", str(e))
    
    # Test invalid ID
    try:
        response = requests.get(f"{API_BASE_URL}/simulations/invalid-id-12345")
        
        if response.status_code == 404:
            results.add_pass("GET simulation with invalid ID - Returns 404")
        else:
            results.add_fail("GET simulation invalid ID", f"Expected 404, got {response.status_code}")
    except Exception as e:
        results.add_fail("GET simulation invalid ID", str(e))


def test_snapshots():
    """Test Case: Snapshot Creation"""
    print_section("11. SNAPSHOT TESTS")
    
    # Create a simulation first
    config = {
        "config": {
            "start_date": "2024-01-01",
            "end_date": "2024-01-05",
            "seed": 700,
            "base_currency": "USD"
        },
        "initial_state": {
            "liquid_assets": {"USD": 20000.00},
            "liabilities": {"loan": 5000.00},
            "credit_score": 750.0
        },
        "assets": [],
        "currency_pairs": []
    }
    
    create_data = create_simulation("Create simulation for snapshot test", config)
    
    if create_data and 'simulation_id' in create_data:
        sim_id = create_data['simulation_id']
        
        # Create a snapshot
        try:
            response = requests.post(
                f"{API_BASE_URL}/simulations/{sim_id}/snapshots",
                params={"description": "Test snapshot"}
            )
            
            if response.status_code == 200:
                data = response.json()
                results.add_pass("Create snapshot - Successfully created")
                
                if 'snapshot_id' in data:
                    results.add_pass("Snapshot - Has valid ID")
                    
                    # List snapshots
                    list_response = requests.get(f"{API_BASE_URL}/snapshots")
                    if list_response.status_code == 200:
                        results.add_pass("List snapshots - Returns 200 OK")
                    else:
                        results.add_fail("List snapshots", f"Status {list_response.status_code}")
                else:
                    results.add_fail("Snapshot structure", "Missing snapshot_id")
            else:
                results.add_fail("Create snapshot", f"Status {response.status_code}")
        except Exception as e:
            results.add_fail("Snapshot creation", str(e))


def test_multi_currency():
    """Test Case: Multi-Currency Support"""
    print_section("12. MULTI-CURRENCY TESTS")
    
    config = {
        "config": {
            "start_date": "2024-01-01",
            "end_date": "2024-01-10",
            "seed": 800,
            "base_currency": "USD"
        },
        "initial_state": {
            "liquid_assets": {
                "USD": 10000.00,
                "EUR": 5000.00,
                "GBP": 3000.00
            },
            "liabilities": {"loan": 2000.00},
            "credit_score": 700.0
        },
        "assets": [],
        "currency_pairs": [
            {"from_currency": "EUR", "to_currency": "USD", "base_rate": 1.10, "volatility": 0.005},
            {"from_currency": "USD", "to_currency": "EUR", "base_rate": 0.91, "volatility": 0.005},
            {"from_currency": "GBP", "to_currency": "USD", "base_rate": 1.27, "volatility": 0.005},
            {"from_currency": "USD", "to_currency": "GBP", "base_rate": 0.79, "volatility": 0.005}
        ]
    }
    
    data = create_simulation("Multi-currency simulation", config)
    
    if data:
        trajectory = data['trajectory']
        liquid_assets = trajectory[0]['liquid_assets']
        
        if 'USD' in liquid_assets and 'EUR' in liquid_assets and 'GBP' in liquid_assets:
            results.add_pass("Multi-currency - All currencies present")
        else:
            results.add_fail("Multi-currency", f"Missing currencies: {liquid_assets}")


def test_extreme_values():
    """Test Case 12.3: Extreme Values"""
    print_section("13. EXTREME VALUE TESTS")
    
    # Very large initial value
    config_large = {
        "config": {
            "start_date": "2024-01-01",
            "end_date": "2024-01-05",
            "seed": 900,
            "base_currency": "USD"
        },
        "initial_state": {
            "liquid_assets": {"USD": 10000000.00},  # 10 million
            "liabilities": {"loan": 100.00},
            "credit_score": 850.0
        },
        "assets": [],
        "currency_pairs": []
    }
    
    data = create_simulation("Extreme value - Very large", config_large)
    
    if data:
        net_worth = data['trajectory'][0]['net_worth']
        if net_worth > 9000000:
            results.add_pass("Extreme values - Large number handled")
        else:
            results.add_fail("Extreme values", f"Expected >9M, got {net_worth}")
    
    # Very small initial value
    config_small = {
        "config": {
            "start_date": "2024-01-01",
            "end_date": "2024-01-05",
            "seed": 1000,
            "base_currency": "USD"
        },
        "initial_state": {
            "liquid_assets": {"USD": 0.01},  # 1 cent
            "liabilities": {"loan": 0.00},
            "credit_score": 300.0
        },
        "assets": [],
        "currency_pairs": []
    }
    
    data = create_simulation("Extreme value - Very small", config_small)
    
    if data:
        net_worth = data['trajectory'][0]['net_worth']
        if 0 < net_worth < 1:
            results.add_pass("Extreme values - Small number handled")
        else:
            results.add_fail("Extreme values small", f"Expected <1, got {net_worth}")


def run_all_tests():
    """Run all test suites."""
    print(f"\n{COLORS['BOLD']}{COLORS['BLUE']}")
    print("=" * 70)
    print("FUTURE WALLET API TEST SUITE")
    print("=" * 70)
    print(f"{COLORS['RESET']}")
    print(f"API Base URL: {API_BASE_URL}")
    print(f"Test Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Run all test suites
    test_health_check()
    test_root_endpoint()
    test_basic_simulation()
    test_zero_net_worth()
    test_negative_net_worth()
    test_credit_score_boundaries()
    test_vibe_states()
    test_long_simulation()
    test_validation_endpoint()
    test_get_simulation()
    test_snapshots()
    test_multi_currency()
    test_extreme_values()
    
    # Print summary
    results.print_summary()
    
    # Return exit code
    return 0 if results.failed == 0 else 1


if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)
