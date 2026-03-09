# SMI (Supreme Market Intelligence) V4.3 - Product Requirements Document

## Original Problem Statement
Upgrade SMI trading application from V4.2 to V4.3 with: Robustness Engine (3/3 windows), Telegram Bot Integration (async), Asset Expansion (SOL, BNB, ARB with Binance global fallback), 24h Automation Loop, and Failure Analysis UI reporting.

## Architecture
- **Backend**: FastAPI (Python) on port 8001 (`/api` prefix)
- **Frontend**: React with Tailwind CSS on port 3000
- **Database**: MongoDB (local)
- **Data Sources**: yfinance (primary), Binance US API, Binance Global API (ARB fallback)
- **Optimization Engine**: Walk-Forward with 3 non-overlapping 60-day windows

## Core Requirements (Static)
1. Multi-asset crypto trading intelligence (BTC, ETH, SOL, BNB, ARB)
2. Real-time price charts (TradingView lightweight-charts)
3. Walk-Forward Optimizer V4.3 with 668 config permutations
4. Robustness validation: WR > 50% AND PF > 1.5 in all 3 windows
5. Paper Trading with auto-trade based on adaptive confidence threshold
6. Signal generation with multi-indicator analysis
7. Telegram notifications for ROBUST configurations
8. 24h periodic optimization loop for all 5 symbols

## User Personas
- **Quantitative Trader**: Uses Walk-Forward Optimizer, reviews robustness reports
- **Active Trader**: Monitors dashboard, uses paper trading, checks signals
- **Analyst**: Reviews technical analysis, sentiment, macro economic data

## What's Been Implemented (V4.3 Upgrade - March 9, 2026)
- [x] **Robustness Engine**: 3/3 window validation strictly enforced (WR>50%, PF>1.5)
- [x] **Telegram Bot Integration**: Async with .env priority for TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
- [x] **Asset Expansion**: ARBUSDT added with Binance global (api.binance.com) fallback
- [x] **Binance Global Fallback**: `fetch_binance_global_klines()` for ARB-USD when yfinance returns empty
- [x] **24h Automation Loop**: Stable periodic_optimization_loop running every 24h for all 5 symbols
- [x] **Failure Analysis**: `failure_analysis_reason` field added to optimization results
- [x] **Failure Analysis UI**: Concise text next to ROBUST badge (e.g., "Failed at W2: Low PF (1.2 <= 1.5)")
- [x] **App.js Router**: Restored with routes for Dashboard, Technical, Signals, Trading, Backtest, Sentiment, Macro, Settings
- [x] **Binance US Price Fallback**: ARBUSDT now tries Binance global first since ARB not on Binance US

## Testing Status
- Backend: API root, Telegram config, optimization report, all 5 symbols verified
- Frontend: All 8 routes working, OptimizationReport with failure analysis, responsive design
- Integration: ARB Binance fallback, failure_analysis_reason in results

## Prioritized Backlog
### P0 (Blocking)
- None

### P1 (High Priority)
- Improve initial load times when optimization is running (show cached data)
- Add Telegram CHAT_ID auto-discovery via `/getUpdates` UI button

### P2 (Medium Priority)
- Add multi-timeframe optimization (4H, 1D in addition to 1H)
- Performance optimization for 668-config sweep (parallelization)
- Export optimization results to CSV/JSON

## Next Tasks
1. Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env to enable notifications
2. Monitor 24h optimization loop stability over multiple cycles
3. Review ARB-USD data quality from Binance global API
