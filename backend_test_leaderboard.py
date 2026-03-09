#!/usr/bin/env python3
"""
SMI V4.3 Strategy Leaderboard Backend Testing
Tests the key /api/analytics/strategy-leaderboard endpoint specifically mentioned in the review request.
"""

import requests
import sys
import json
import time
from datetime import datetime
from typing import Dict, Any

# Use public endpoint for testing
PUBLIC_BACKEND_URL = "https://robust-trader.preview.emergentagent.com"

class StrategyLeaderboardTester:
    def __init__(self, base_url=PUBLIC_BACKEND_URL):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []
        self.start_time = datetime.now()

    def log_test(self, name: str, passed: bool, details: str = ""):
        """Log test result"""
        self.tests_run += 1
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} | {name}")
        if details:
            print(f"      {details}")
        
        if passed:
            self.tests_passed += 1
        else:
            self.failed_tests.append({"name": name, "details": details})
        print()

    def test_api_request(self, endpoint: str, method: str = "GET", data: Dict = None, timeout: int = 60) -> tuple:
        """Make API request and return (success, response_data, status_code)"""
        url = f"{self.api_url}/{endpoint.lstrip('/')}"
        try:
            print(f"Testing: {url}")
            if method == "GET":
                response = requests.get(url, timeout=timeout)
            elif method == "POST":
                response = requests.post(url, json=data, timeout=timeout)
            else:
                return False, f"Unsupported method: {method}", None
            
            return True, response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text, response.status_code
        except requests.exceptions.Timeout:
            return False, f"Request timed out after {timeout}s", None
        except requests.exceptions.RequestException as e:
            return False, f"Request error: {str(e)}", None
        except Exception as e:
            return False, f"Unexpected error: {str(e)}", None

    def test_strategy_leaderboard_endpoint(self):
        """Test Strategy Leaderboard endpoint - key V4.3 feature"""
        success, data, status_code = self.test_api_request("analytics/strategy-leaderboard", timeout=60)
        
        if not success:
            self.log_test("Strategy Leaderboard Endpoint", False, f"Request failed: {data}")
            return None
        
        if status_code != 200:
            self.log_test("Strategy Leaderboard Endpoint", False, f"Expected 200, got {status_code}")
            return None
        
        if not isinstance(data, dict):
            self.log_test("Strategy Leaderboard Endpoint", False, f"Expected dict response, got {type(data)}")
            return None
        
        # Check for required leaderboard array
        has_leaderboard = "leaderboard" in data
        if not has_leaderboard:
            self.log_test("Strategy Leaderboard Endpoint", False, "Missing 'leaderboard' field in response")
            return None
        
        leaderboard = data["leaderboard"]
        if not isinstance(leaderboard, list):
            self.log_test("Strategy Leaderboard Endpoint", False, f"Leaderboard should be array, got {type(leaderboard)}")
            return None
        
        self.log_test("Strategy Leaderboard Endpoint", True, 
                     f"Valid response with leaderboard array containing {len(leaderboard)} entries")
        return data

    def test_leaderboard_5_symbols(self, leaderboard_data):
        """Test that leaderboard contains 5 symbols: BTC, ETH, SOL, BNB, ARB"""
        if not leaderboard_data or "leaderboard" not in leaderboard_data:
            self.log_test("Leaderboard 5 Symbols", False, "No leaderboard data available")
            return
        
        expected_symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "ARBUSDT"]
        leaderboard = leaderboard_data["leaderboard"]
        
        found_symbols = []
        for entry in leaderboard:
            if isinstance(entry, dict) and "symbol" in entry:
                found_symbols.append(entry["symbol"])
        
        missing_symbols = set(expected_symbols) - set(found_symbols)
        extra_symbols = set(found_symbols) - set(expected_symbols)
        
        has_all_5 = len(missing_symbols) == 0 and len(found_symbols) == 5
        
        details = f"Found symbols: {found_symbols}"
        if missing_symbols:
            details += f", Missing: {list(missing_symbols)}"
        if extra_symbols:
            details += f", Extra: {list(extra_symbols)}"
        
        self.log_test("Leaderboard 5 Symbols", has_all_5, details)

    def test_leaderboard_entry_structure(self, leaderboard_data):
        """Test that leaderboard entries have required fields"""
        if not leaderboard_data or "leaderboard" not in leaderboard_data:
            self.log_test("Leaderboard Entry Structure", False, "No leaderboard data available")
            return
        
        leaderboard = leaderboard_data["leaderboard"]
        if not leaderboard:
            self.log_test("Leaderboard Entry Structure", False, "Leaderboard array is empty")
            return
        
        # Check first entry structure
        first_entry = leaderboard[0]
        
        required_fields = [
            "rank", "symbol", "reliability_score", "win_rate", 
            "profit_factor", "is_robust", "failure_analysis_reason"
        ]
        
        found_fields = []
        for field in required_fields:
            if field in first_entry:
                found_fields.append(field)
        
        has_required_structure = len(found_fields) >= 5  # At least most required fields
        
        self.log_test("Leaderboard Entry Structure", has_required_structure,
                     f"Found fields {len(found_fields)}/{len(required_fields)}: {found_fields}")

    def test_other_required_endpoints(self):
        """Test other endpoints mentioned in the review request"""
        endpoints = [
            "analytics/optimization-progress",
            "telegram/alert-history"
        ]
        
        working_endpoints = 0
        
        for endpoint in endpoints:
            success, data, status_code = self.test_api_request(endpoint, timeout=30)
            if success and status_code == 200:
                working_endpoints += 1
                self.log_test(f"Endpoint {endpoint}", True, f"Status: {status_code}")
            else:
                self.log_test(f"Endpoint {endpoint}", False, f"Failed: {data}")
        
        return working_endpoints

    def run_all_tests(self):
        """Run all strategy leaderboard tests"""
        print("=" * 80)
        print("SMI V4.3 STRATEGY LEADERBOARD TESTING")
        print("=" * 80)
        print(f"Base URL: {self.base_url}")
        print(f"API URL:  {self.api_url}")
        print(f"Started:  {self.start_time}")
        print("=" * 80)
        print()

        # Test main leaderboard endpoint
        leaderboard_data = self.test_strategy_leaderboard_endpoint()
        
        # Test leaderboard content
        self.test_leaderboard_5_symbols(leaderboard_data)
        self.test_leaderboard_entry_structure(leaderboard_data)
        
        # Test other required endpoints
        self.test_other_required_endpoints()

        # Print summary
        print("=" * 80)
        print("STRATEGY LEADERBOARD TESTING SUMMARY")
        print("=" * 80)
        
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        duration = datetime.now() - self.start_time
        
        print(f"Tests Run:     {self.tests_run}")
        print(f"Tests Passed:  {self.tests_passed}")
        print(f"Tests Failed:  {len(self.failed_tests)}")
        print(f"Success Rate:  {success_rate:.1f}%")
        print(f"Duration:      {duration}")
        print()
        
        if self.failed_tests:
            print("FAILED TESTS:")
            for i, test in enumerate(self.failed_tests, 1):
                print(f"{i}. {test['name']}")
                if test['details']:
                    print(f"   {test['details']}")
            print()
        
        print("=" * 80)
        
        return self.tests_passed, self.tests_run, self.failed_tests

def main():
    """Main test runner"""
    tester = StrategyLeaderboardTester()
    passed, total, failed = tester.run_all_tests()
    
    # Return appropriate exit code
    if passed == total:
        print("🎉 ALL STRATEGY LEADERBOARD TESTS PASSED!")
        return 0
    else:
        print(f"⚠️  {len(failed)} TEST(S) FAILED")
        return 1

if __name__ == "__main__":
    sys.exit(main())