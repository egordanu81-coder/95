"""Tests for SMI Trading Platform optimization V2 - walk-forward, 300-trade min, 254 configs"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestOptimizationReportV2:
    """Tests for /api/analytics/optimization-report with V2 features"""

    def test_get_optimization_report_status(self):
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        assert res.status_code == 200, f"Expected 200, got {res.status_code}: {res.text}"

    def test_optimization_report_v2_fields(self):
        """V2 must include min_trades_required, data_months, validation_split"""
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        assert "min_trades_required" in data, "Missing min_trades_required"
        assert data["min_trades_required"] == 300, f"Expected 300, got {data['min_trades_required']}"
        assert "data_months" in data, "Missing data_months"
        assert data["data_months"] == 24, f"Expected 24, got {data['data_months']}"
        assert "validation_split" in data, "Missing validation_split"
        assert "70%" in data["validation_split"], f"Expected 70% in split, got {data['validation_split']}"

    def test_configs_tested_per_symbol_expanded(self):
        """V2 should have 120-254 configs (not the old 55)"""
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        count = data.get("configs_tested_per_symbol", 0)
        assert count >= 120, f"Expected >=120 configs, got {count}"
        print(f"configs_tested_per_symbol={count}")

    def test_optimization_report_symbols(self):
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        symbols = data.get("optimization_symbols", [])
        assert "BTCUSDT" in symbols
        assert "ETHUSDT" in symbols

    def test_optimization_report_adx_threshold_per_config(self):
        """V2 ADX is per-config (20-25), not a single value"""
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        adx = data.get("adx_threshold", "")
        # Should be string range not single int
        assert "20" in str(adx) or "25" in str(adx), f"Expected per-config ADX, got {adx}"

    def test_btc_symbol_data_with_validation(self):
        """BTC data must include validation section"""
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        btc = data.get("symbols", {}).get("BTCUSDT")
        assert btc is not None, "BTCUSDT data missing"
        assert "win_rate" in btc
        assert "profit_factor" in btc
        assert "max_drawdown" in btc
        assert "ev_per_trade" in btc
        assert "total_trades" in btc
        # V2: validation section
        assert "validation" in btc, "Missing validation section in BTC data"
        val = btc["validation"]
        assert "win_rate" in val, "Missing validation win_rate"
        assert "profit_factor" in val, "Missing validation profit_factor"
        assert "total_trades" in val, "Missing validation total_trades"
        print(f"BTC training: WR={btc.get('win_rate')}% trades={btc.get('total_trades')}")
        print(f"BTC validation: WR={val.get('win_rate')}% trades={val.get('total_trades')}")

    def test_eth_symbol_data_with_validation(self):
        """ETH data must include validation section"""
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        eth = data.get("symbols", {}).get("ETHUSDT")
        assert eth is not None, "ETHUSDT data missing"
        assert "validation" in eth, "Missing validation section in ETH data"
        val = eth["validation"]
        assert "win_rate" in val
        print(f"ETH training: WR={eth.get('win_rate')}% trades={eth.get('total_trades')}")
        print(f"ETH validation: WR={val.get('win_rate')}% trades={val.get('total_trades')}")

    def test_btc_min_trades_300_filter(self):
        """If optimization has run, BTC total_trades should be >= 300"""
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        btc = data.get("symbols", {}).get("BTCUSDT", {})
        if btc.get("source") == "cache":
            trades = btc.get("total_trades", 0)
            assert trades >= 300, f"Expected >=300 trades (min filter), got {trades}"
            print(f"BTC total_trades={trades} (source=cache, passed 300-trade filter)")
        else:
            print(f"BTC source={btc.get('source')}, skipping 300-trade check (no cache yet)")

    def test_optimization_is_running_field(self):
        res = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        data = res.json()
        assert isinstance(data["is_running"], bool)
        assert isinstance(data["run_count"], int)


class TestRunOptimizationNowV2:
    """Tests for POST /api/analytics/run-optimization-now"""

    def test_run_optimization_returns_started_or_running(self):
        res = requests.post(f"{BASE_URL}/api/analytics/run-optimization-now")
        assert res.status_code == 200
        data = res.json()
        assert "status" in data
        assert data["status"] in ["started", "already_running"]
        print(f"Run optimization status: {data['status']}")

    def test_run_optimization_reports_configs_count(self):
        """V2 run-optimization-now should report configs_per_symbol >= 120"""
        res = requests.post(f"{BASE_URL}/api/analytics/run-optimization-now")
        data = res.json()
        if data.get("status") == "started":
            count = data.get("configs_per_symbol", 0)
            assert count >= 120, f"Expected >=120 configs, got {count}"
            print(f"configs_per_symbol={count}")


class TestBacktestOptimizeV2:
    """Tests for POST /api/analytics/backtest-optimize with months=24"""

    def test_backtest_optimize_accepts_months_param(self):
        """Should accept months=24 parameter"""
        res = requests.post(
            f"{BASE_URL}/api/analytics/backtest-optimize",
            json={"symbol": "BTCUSDT", "months": 24},
            timeout=60
        )
        assert res.status_code == 200, f"Expected 200, got {res.status_code}: {res.text[:200]}"
        data = res.json()
        print(f"backtest-optimize response keys: {list(data.keys())}")

    def test_backtest_optimize_default_call(self):
        res = requests.post(f"{BASE_URL}/api/analytics/backtest-optimize", json={}, timeout=60)
        assert res.status_code == 200
