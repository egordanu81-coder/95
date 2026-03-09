"""
V4 P/L-Focused Optimization Engine Tests
Tests for: total_pl, val_total_pl, configs_tested_per_symbol=378, tp_structure, signal-quality P/L fields
"""
import pytest
import requests
import os

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "").rstrip("/")


class TestOptimizationReportV4:
    """Test /api/analytics/optimization-report for V4 P/L fields"""

    def test_report_returns_200(self):
        r = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        assert r.status_code == 200

    def test_configs_tested_per_symbol_is_378(self):
        r = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        d = r.json()
        assert d.get("configs_tested_per_symbol") == 378, f"Got {d.get('configs_tested_per_symbol')}"

    def test_tp_structure_shows_1_5_to_3_5_atr(self):
        r = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        d = r.json()
        tp = d.get("tp_structure", "")
        assert "1.5" in tp and "3.5" in tp, f"tp_structure={tp}"

    def test_symbol_data_has_total_pl(self):
        r = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        d = r.json()
        for sym in ["BTCUSDT", "ETHUSDT"]:
            sym_data = d.get("symbols", {}).get(sym, {})
            assert "total_pl" in sym_data, f"{sym} missing total_pl"
            assert isinstance(sym_data["total_pl"], (int, float))

    def test_symbol_validation_has_total_pl(self):
        r = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        d = r.json()
        for sym in ["BTCUSDT", "ETHUSDT"]:
            val = d.get("symbols", {}).get(sym, {}).get("validation", {})
            assert "total_pl" in val, f"{sym} validation missing total_pl"

    def test_group_bests_has_total_pl_and_val_total_pl(self):
        r = requests.get(f"{BASE_URL}/api/analytics/optimization-report")
        d = r.json()
        for sym in ["BTCUSDT", "ETHUSDT"]:
            gb = d.get("symbols", {}).get(sym, {}).get("group_bests", {})
            for tier in gb.values():
                if tier:
                    assert "total_pl" in tier, f"{sym} group_best tier missing total_pl"
                    assert "val_total_pl" in tier, f"{sym} group_best tier missing val_total_pl"


class TestSignalQualityV4:
    """Test /api/analytics/signal-quality for V4 P/L fields"""

    @pytest.mark.parametrize("symbol", ["BTCUSDT", "ETHUSDT"])
    def test_signal_quality_returns_200(self, symbol):
        r = requests.get(f"{BASE_URL}/api/analytics/signal-quality/{symbol}")
        assert r.status_code == 200

    @pytest.mark.parametrize("symbol", ["BTCUSDT", "ETHUSDT"])
    def test_by_filter_type_has_avg_total_pl(self, symbol):
        r = requests.get(f"{BASE_URL}/api/analytics/signal-quality/{symbol}")
        d = r.json()
        bft = d.get("by_filter_type", {})
        for k, v in bft.items():
            if v:
                assert "avg_total_pl" in v, f"{symbol} by_filter_type[{k}] missing avg_total_pl"

    @pytest.mark.parametrize("symbol", ["BTCUSDT", "ETHUSDT"])
    def test_top10_has_total_pl_and_val_total_pl(self, symbol):
        r = requests.get(f"{BASE_URL}/api/analytics/signal-quality/{symbol}")
        d = r.json()
        top10 = d.get("top10_by_val_wr", [])
        assert len(top10) > 0, f"{symbol} top10 is empty"
        for row in top10:
            assert "total_pl" in row, f"{symbol} top10 row missing total_pl"
            assert "val_total_pl" in row, f"{symbol} top10 row missing val_total_pl"


class TestRunOptimizationV4:
    """Test /api/analytics/run-optimization-now"""

    def test_run_optimization_returns_configs_378(self):
        r = requests.post(f"{BASE_URL}/api/analytics/run-optimization-now")
        assert r.status_code == 200
        d = r.json()
        assert d.get("status") in ("started", "already_running", "running")
        if d.get("configs_per_symbol"):
            assert d["configs_per_symbol"] == 378
