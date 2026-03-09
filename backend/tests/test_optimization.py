"""Tests for SMI Trading Platform optimization endpoints"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestOptimizationReport:
    """Tests for /api/analytics/optimization-report"""

    def test_get_optimization_report_status(self):
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        assert res.status_code == 200, f"Expected 200, got {res.status_code}: {res.text}"

    def test_optimization_report_structure(self):
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        # Check top-level fields
        assert "is_running" in data
        assert "run_count" in data
        assert "last_run" in data
        assert "configs_tested_per_symbol" in data
        assert "optimization_symbols" in data
        assert "symbols" in data
        assert "btc_win_rate" in data
        assert "eth_win_rate" in data

    def test_optimization_report_configs_count(self):
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        assert data["configs_tested_per_symbol"] == 55, f"Expected 55 configs, got {data['configs_tested_per_symbol']}"

    def test_optimization_report_symbols(self):
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        symbols = data.get("optimization_symbols", [])
        assert "BTCUSDT" in symbols
        assert "ETHUSDT" in symbols
        # SOL and BNB should NOT be in optimization symbols by default
        assert "SOLUSDT" not in symbols
        assert "BNBUSDT" not in symbols

    def test_optimization_report_adx_threshold(self):
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        assert data.get("adx_threshold") == 25

    def test_optimization_report_tp_structure(self):
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        tp = data.get("tp_structure", "")
        assert "partial" in tp.lower() or "Partial" in tp

    def test_optimization_report_btc_data(self):
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        symbols = data.get("symbols", {})
        btc = symbols.get("BTCUSDT")
        assert btc is not None, "BTCUSDT data missing"
        assert "win_rate" in btc
        assert "profit_factor" in btc
        assert "max_drawdown" in btc
        assert "ev_per_trade" in btc
        assert "total_trades" in btc

    def test_optimization_report_eth_data(self):
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        symbols = data.get("symbols", {})
        eth = symbols.get("ETHUSDT")
        assert eth is not None, "ETHUSDT data missing"
        assert "win_rate" in eth
        assert "best_config_name" in eth

    def test_optimization_cache_tracking(self):
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        assert isinstance(data["is_running"], bool)
        assert isinstance(data["run_count"], int)
        # run_count should be >= 1 since optimization ran on startup


class TestRunOptimizationNow:
    """Tests for /api/analytics/run-optimization-now"""

    def test_run_optimization_now_status(self):
        res = requests.post(f"{BASE_URL}/api/analytics/run-optimization-now")
        assert res.status_code == 200, f"Expected 200, got {res.status_code}: {res.text}"

    def test_run_optimization_returns_started_or_running(self):
        res = requests.post(f"{BASE_URL}/api/analytics/run-optimization-now")
        data = res.json()
        assert "status" in data
        assert data["status"] in ["started", "already_running"], f"Unexpected status: {data['status']}"


class TestBacktestOptimize:
    """Tests for /api/analytics/backtest-optimize"""

    def test_backtest_optimize_btc_eth_only(self):
        res = requests.post(f"{BASE_URL}/api/analytics/backtest-optimize", json={})
        assert res.status_code == 200, f"Expected 200, got {res.status_code}: {res.text}"
        data = res.json()
        # Should optimize BTC+ETH
        assert "BTCUSDT" in str(data) or "optimization_cache_updated" in data
