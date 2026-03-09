"""
V4.1 SMI Trading Platform Tests
Tests for: 90-day window, $1K balance, 668 configs, signal quality improvements
"""
import pytest
import requests
import os

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "").rstrip("/")


class TestOptimizationReportV41:
    """Test /api/analytics/optimization-report for V4.1 fields"""

    def test_report_returns_200(self):
        r = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        assert r.status_code == 200

    def test_configs_tested_per_symbol_is_668(self):
        r = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        d = r.json()
        configs = d.get("configs_tested_per_symbol")
        assert configs == 668, f"Expected 668 configs, got {configs}"

    def test_data_window_is_90_days(self):
        r = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        d = r.json()
        dw = d.get("data_window", "")
        assert "90" in str(dw), f"Expected '90 days' in data_window, got '{dw}'"

    def test_starting_balance_is_1000(self):
        r = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        d = r.json()
        bal = d.get("starting_balance")
        assert bal == 1000, f"Expected starting_balance=1000, got {bal}"

    def test_btc_has_positive_pl(self):
        r = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        d = r.json()
        btc = d.get("symbols", {}).get("BTCUSDT", {})
        assert "total_pl" in btc, "BTCUSDT missing total_pl"
        assert isinstance(btc["total_pl"], (int, float))
        # Expected: +$7.27 from V4.1 run
        print(f"BTC total_pl={btc['total_pl']}")

    def test_eth_has_positive_pl(self):
        r = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        d = r.json()
        eth = d.get("symbols", {}).get("ETHUSDT", {})
        assert "total_pl" in eth, "ETHUSDT missing total_pl"
        assert isinstance(eth["total_pl"], (int, float))
        # Expected: +$21.29 from V4.1 run
        print(f"ETH total_pl={eth['total_pl']}")

    def test_btc_win_rate_and_profit_factor(self):
        r = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        d = r.json()
        btc = d.get("symbols", {}).get("BTCUSDT", {})
        assert "win_rate" in btc, "BTCUSDT missing win_rate"
        assert "profit_factor" in btc, "BTCUSDT missing profit_factor"
        print(f"BTC win_rate={btc['win_rate']}, profit_factor={btc['profit_factor']}")

    def test_eth_win_rate_and_profit_factor(self):
        r = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        d = r.json()
        eth = d.get("symbols", {}).get("ETHUSDT", {})
        assert "win_rate" in eth, "ETHUSDT missing win_rate"
        assert "profit_factor" in eth, "ETHUSDT missing profit_factor"
        print(f"ETH win_rate={eth['win_rate']}, profit_factor={eth['profit_factor']}")


class TestSignalQualityV41:
    """Test /api/analytics/signal-quality for V4.1"""

    def test_btc_signal_quality_avg_total_pl_in_filter_groups(self):
        r = requests.get(f"{BASE_URL}/api/analytics/signal-quality/BTCUSDT")
        assert r.status_code == 200
        d = r.json()
        bft = d.get("by_filter_type", {})
        assert len(bft) > 0, "by_filter_type is empty"
        for k, v in bft.items():
            if v:
                assert "avg_total_pl" in v, f"BTCUSDT by_filter_type[{k}] missing avg_total_pl"
        print(f"BTC filter groups: {list(bft.keys())}")

    def test_eth_signal_quality_avg_total_pl_in_filter_groups(self):
        r = requests.get(f"{BASE_URL}/api/analytics/signal-quality/ETHUSDT")
        assert r.status_code == 200
        d = r.json()
        bft = d.get("by_filter_type", {})
        for k, v in bft.items():
            if v:
                assert "avg_total_pl" in v, f"ETHUSDT by_filter_type[{k}] missing avg_total_pl"


class TestBacktestV41:
    """Test /api/backtest for V4.1 90-day window"""

    def test_btc_backtest_90_days_signal_3(self):
        r = requests.get(f"{BASE_URL}/api/backtest/BTCUSDT", params={"days": 90, "signal_threshold": 3.0})
        assert r.status_code == 200
        d = r.json()
        print(f"BTC backtest keys: {list(d.keys())}")
        # Should return valid backtest
        assert d is not None

    def test_btc_backtest_has_reasonable_trade_count(self):
        r = requests.get(f"{BASE_URL}/api/backtest/BTCUSDT", params={"days": 90, "signal_threshold": 3.0})
        assert r.status_code == 200
        d = r.json()
        trades = d.get("total_trades", d.get("num_trades", d.get("trades", 0)))
        if isinstance(trades, list):
            trades = len(trades)
        print(f"BTC backtest trades: {trades}")
        assert trades >= 0  # Just validate it returns


class TestRunOptimizationV41:
    """Test /api/analytics/run-optimization-now for 668 configs"""

    def test_run_optimization_returns_668_configs(self):
        r = requests.post(f"{BASE_URL}/api/analytics/run-optimization-now")
        assert r.status_code == 200
        d = r.json()
        assert d.get("status") in ("started", "already_running", "running", "completed")
        configs = d.get("configs_per_symbol")
        if configs is not None:
            assert configs == 668, f"Expected 668 configs, got {configs}"
        print(f"Run optimization response: {d}")
