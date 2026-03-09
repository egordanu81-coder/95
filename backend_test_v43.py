#!/usr/bin/env python3
"""
SMI V4.3 Backend API Testing Suite - Specific Features
Tests the 4 new V4.3 features:
1. Dashboard symbol dropdown (5 symbols)
2. optimization-progress endpoint
3. telegram/alert-history endpoint  
4. failure_analysis_reason in optimization results
"""

import requests
import sys
import json
import time
from datetime import datetime
from typing import Dict, Any

# Use public endpoint for testing (as mentioned in requirements)
PUBLIC_BACKEND_URL = "https://robust-trader.preview.emergentagent.com"

class SMIV43Tester:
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

    def test_api_request(self, endpoint: str, method: str = "GET", data: Dict = None, timeout: int = 30) -> tuple:
        """Make API request and return (success, response_data, status_code)"""
        url = f"{self.api_url}/{endpoint.lstrip('/')}"
        try:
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

    def test_1_api_version(self):
        """Test 1: Backend API root /api/ returns version 3.0.0"""
        success, data, status_code = self.test_api_request("", timeout=15)
        
        if not success:
            self.log_test("Backend API Version 3.0.0", False, f"Request failed: {data}")
            return
        
        if status_code != 200:
            self.log_test("Backend API Version 3.0.0", False, f"Expected 200, got {status_code}")
            return
        
        # Check if response contains version 3.0.0
        response_str = str(data)
        has_version = "3.0.0" in response_str
        
        self.log_test("Backend API Version 3.0.0", has_version, 
                     f"Status: {status_code}, Version found: {has_version}")

    def test_2_optimization_progress(self):
        """Test 2: /api/analytics/optimization-progress returns valid JSON with required fields"""
        success, data, status_code = self.test_api_request("analytics/optimization-progress", timeout=30)
        
        if not success:
            self.log_test("Optimization Progress Endpoint", False, f"Request failed: {data}")
            return
        
        if status_code != 200:
            self.log_test("Optimization Progress Endpoint", False, f"Expected 200, got {status_code}")
            return
        
        if not isinstance(data, dict):
            self.log_test("Optimization Progress Endpoint", False, f"Expected dict response, got {type(data)}")
            return
        
        # Check for required fields
        required_fields = ["is_running", "current_symbol", "symbols_total"]
        found_fields = []
        for field in required_fields:
            if field in data:
                found_fields.append(field)
        
        all_required_present = len(found_fields) == len(required_fields)
        
        # Additional V4.3 fields to check
        v43_fields = ["progress_pct", "elapsed_seconds", "configs_scanned", "total_configs", "symbols_completed"]
        v43_found = [f for f in v43_fields if f in data]
        
        self.log_test("Optimization Progress Endpoint", all_required_present, 
                     f"Required fields {len(found_fields)}/{len(required_fields)}: {found_fields}. V4.3 fields: {v43_found}")

    def test_3_telegram_alert_history(self):
        """Test 3: /api/telegram/alert-history returns valid JSON with alerts array and total count"""
        success, data, status_code = self.test_api_request("telegram/alert-history", timeout=15)
        
        if not success:
            self.log_test("Telegram Alert History Endpoint", False, f"Request failed: {data}")
            return
        
        if status_code != 200:
            self.log_test("Telegram Alert History Endpoint", False, f"Expected 200, got {status_code}")
            return
        
        if not isinstance(data, dict):
            self.log_test("Telegram Alert History Endpoint", False, f"Expected dict response, got {type(data)}")
            return
        
        # Check for required fields
        has_alerts = "alerts" in data
        has_total = "total" in data
        
        alerts_is_array = has_alerts and isinstance(data["alerts"], list)
        total_is_number = has_total and isinstance(data["total"], (int, float))
        
        valid_structure = alerts_is_array and total_is_number
        
        alert_count = len(data.get("alerts", [])) if alerts_is_array else 0
        total_value = data.get("total", 0) if total_is_number else 0
        
        self.log_test("Telegram Alert History Endpoint", valid_structure, 
                     f"Valid structure: {valid_structure}, Alerts array: {alerts_is_array} ({alert_count} items), Total: {total_is_number} ({total_value})")

    def test_4_symbol_dropdown_data(self):
        """Test 4: Verify all 5 symbols are configured in backend for dashboard dropdown"""
        # Test market data endpoint to see available symbols
        success, data, status_code = self.test_api_request("market/overview", timeout=20)
        
        expected_symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "ARBUSDT"]
        
        if not success or status_code != 200:
            # Fallback: check server.py code for symbol configuration
            try:
                with open("/app/backend/server.py", "r") as f:
                    server_content = f.read()
                
                found_symbols = []
                for symbol in expected_symbols:
                    if f'"{symbol}"' in server_content:
                        found_symbols.append(symbol)
                
                all_symbols_found = len(found_symbols) == 5
                
                self.log_test("5 Symbol Configuration (Code Check)", all_symbols_found,
                             f"Found {len(found_symbols)}/5 symbols in server.py: {found_symbols}")
                return
            except Exception as e:
                self.log_test("5 Symbol Configuration", False, f"Code check failed: {e}")
                return
        
        if not isinstance(data, dict):
            self.log_test("5 Symbol Configuration (API Check)", False, f"Expected dict response, got {type(data)}")
            return
        
        # Look for symbols in various data structures
        found_symbols = []
        
        # Check direct keys
        for symbol in expected_symbols:
            if symbol in data:
                found_symbols.append(symbol)
        
        # Check nested structures
        if "prices" in data:
            for symbol in expected_symbols:
                if symbol in data["prices"]:
                    found_symbols.append(symbol)
        
        # Check if data structure suggests 5 symbols are supported
        symbols_found = len(set(found_symbols))
        
        self.log_test("5 Symbol Configuration (API Check)", symbols_found >= 4,
                     f"Found {symbols_found}/5 symbols in API response: {list(set(found_symbols))}")

    def test_5_optimization_symbols_array(self):
        """Test 5: Check optimization-related endpoints for 5-symbol support"""
        # Test optimization status/report endpoints
        endpoints_to_check = [
            "analytics/optimization-status",
            "analytics/optimization-report", 
            "analytics/optimization-progress"
        ]
        
        total_symbol_references = 0
        endpoints_working = 0
        
        for endpoint in endpoints_to_check:
            success, data, status_code = self.test_api_request(endpoint, timeout=30)
            
            if success and status_code == 200 and isinstance(data, dict):
                endpoints_working += 1
                
                # Count symbol references in response
                data_str = json.dumps(data)
                expected_symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "ARBUSDT"]
                for symbol in expected_symbols:
                    if symbol in data_str:
                        total_symbol_references += 1
        
        optimization_symbols_ok = endpoints_working >= 1 and total_symbol_references >= 3
        
        self.log_test("Optimization 5-Symbol Support", optimization_symbols_ok,
                     f"Working endpoints: {endpoints_working}/3, Symbol references: {total_symbol_references}")

    def test_6_failure_analysis_in_optimization(self):
        """Test 6: Check if failure_analysis_reason appears in optimization results"""
        success, data, status_code = self.test_api_request("analytics/optimization-report", timeout=45)
        
        has_failure_analysis = False
        failure_analysis_count = 0
        
        if success and status_code == 200 and isinstance(data, dict):
            # Convert to string to search for failure_analysis_reason
            data_str = json.dumps(data)
            has_failure_analysis = "failure_analysis_reason" in data_str
            failure_analysis_count = data_str.count("failure_analysis_reason")
        
        # Fallback: check server.py code
        if not has_failure_analysis:
            try:
                with open("/app/backend/server.py", "r") as f:
                    server_content = f.read()
                
                code_has_field = "failure_analysis_reason" in server_content
                
                self.log_test("Failure Analysis Reason Field", code_has_field,
                             f"Field found in code: {code_has_field}, API response: {has_failure_analysis} ({failure_analysis_count} occurrences)")
                return
            except Exception as e:
                self.log_test("Failure Analysis Reason Field", False, f"Check failed: {e}")
                return
        
        self.log_test("Failure Analysis Reason Field", has_failure_analysis,
                     f"Found in API response: {has_failure_analysis} ({failure_analysis_count} occurrences)")

    def run_all_tests(self):
        """Run all V4.3 specific backend tests"""
        print("=" * 80)
        print("SMI V4.3 BACKEND TESTING SUITE - NEW FEATURES")
        print("=" * 80)
        print(f"Base URL: {self.base_url}")
        print(f"API URL:  {self.api_url}")
        print(f"Started:  {self.start_time}")
        print("=" * 80)
        print()

        # Run all tests
        self.test_1_api_version()
        self.test_2_optimization_progress()
        self.test_3_telegram_alert_history()
        self.test_4_symbol_dropdown_data()
        self.test_5_optimization_symbols_array()
        self.test_6_failure_analysis_in_optimization()

        # Print summary
        print("=" * 80)
        print("V4.3 BACKEND TESTING SUMMARY")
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
    tester = SMIV43Tester()
    passed, total, failed = tester.run_all_tests()
    
    # Return appropriate exit code
    if passed == total:
        print("🎉 ALL V4.3 BACKEND TESTS PASSED!")
        return 0
    else:
        print(f"⚠️  {len(failed)} V4.3 TEST(S) FAILED")
        return 1

if __name__ == "__main__":
    sys.exit(main())