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

## What's Been Implemented

### Session 1: V4.3 Core Upgrade (March 9, 2026)
- [x] **Robustness Engine**: 3/3 window validation strictly enforced (WR>50%, PF>1.5)
- [x] **Telegram Bot Integration**: Async with .env priority for TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
- [x] **Asset Expansion**: ARBUSDT added with Binance global (api.binance.com) fallback
- [x] **Binance Global Fallback**: `fetch_binance_global_klines()` for ARB-USD when yfinance returns empty
- [x] **24h Automation Loop**: Stable periodic_optimization_loop running every 24h for all 5 symbols
- [x] **Failure Analysis**: `failure_analysis_reason` field added to optimization results
- [x] **Failure Analysis UI**: Concise text next to ROBUST badge (e.g., "Failed at W2: Low PF (1.2 <= 1.5)")
- [x] **App.js Router**: Restored with all 8 routes

### Session 2: Critical Bug Fix + Telegram Discovery (March 9, 2026)
- [x] **CRITICAL FIX**: Fixed `Cannot read properties of undefined (reading 'toUpperCase')` crash in IndicatorPanel.jsx
  - Root cause: `getIndicatorStatus()` returned `{label, color}` but component expected `{status, sentiment}`
  - Fix: Updated utility to return all 4 fields, added optional chaining as safety net
- [x] **Defensive fixes**: Added optional chaining for `.toUpperCase()` calls in Sentiment.jsx, Macro.jsx
- [x] **Telegram Chat ID Discovery**: Added DISCOVER button in Settings → Telegram tab
  - Uses backend `/api/telegram/discover-chat-id` endpoint (calls Telegram `/getUpdates`)
  - 3-step instructions: Save token → Send /start → Click DISCOVER
  - Auto-saves discovered chat_id and enables notifications

## Testing Status
- Backend: 100% - all endpoints functional, live Binance data flowing
- Frontend: 100% - all 8 routes working, no runtime errors, all components rendering
- Integration: ARB Binance fallback verified, Telegram discover endpoint working

## Prioritized Backlog
### P0 (Blocking)
- None

### P1 (High Priority)
- Add SOL, BNB, ARB to default symbol selector in Settings
- Add optimization progress indicator on Dashboard

### P2 (Medium Priority)
- Multi-timeframe optimization (4H, 1D)
- Export optimization results to CSV/JSON
- Parallelized config sweep for faster optimization

## Next Tasks
1. Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID to enable notifications
2. Monitor 24h optimization loop stability
3. Review ARB-USD data quality from Binance global
