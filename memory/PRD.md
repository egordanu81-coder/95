# SMI (Supreme Market Intelligence) V4.3 - Product Requirements Document

## Original Problem Statement
Upgrade SMI trading application from V4.2 to V4.3 with: Robustness Engine (3/3 windows), Telegram Bot Integration, Asset Expansion (SOL, BNB, ARB with Binance global fallback), 24h Automation Loop, Failure Analysis UI, Strategy Leaderboard, and auditory notifications.

## Architecture
- **Backend**: FastAPI (Python) on port 8001 (`/api` prefix)
- **Frontend**: React with Tailwind CSS on port 3000
- **Database**: MongoDB (local)
- **Data Sources**: yfinance (primary), Binance US API, Binance Global API (ARB fallback)
- **Optimization Engine**: Walk-Forward with 3 non-overlapping 60-day windows, 668 configs

## What's Been Implemented

### Session 1: V4.3 Core Upgrade (March 9, 2026)
- [x] Robustness Engine 3/3 window validation (WR>50%, PF>1.5)
- [x] Telegram Bot Integration with .env priority
- [x] Asset Expansion: ARBUSDT with Binance global fallback
- [x] 24h Automation Loop for 5 symbols
- [x] Failure Analysis: `failure_analysis_reason` field + UI display
- [x] App.js Router restored (8 routes)

### Session 2: Critical Bug Fix + Telegram Discovery (March 9, 2026)
- [x] Fixed `toUpperCase` crash in IndicatorPanel/Sentiment/Macro
- [x] Added Telegram Chat ID Discovery button (DISCOVER via /getUpdates)

### Session 3: Final Polish (March 9, 2026)
- [x] SOL/BNB/ARB added to Dashboard symbol selector (5 total)
- [x] Optimization Progress Indicator on Dashboard (real-time)
- [x] Telegram Alert History panel in Settings (last 10 alerts)
- [x] Backend endpoints: optimization-progress, alert-history

### Session 4: Strategic Advantage (March 9, 2026)
- [x] **ARB in Backtest**: Added ARB/USDT to Backtest Configuration symbol selector
- [x] **Strategy Leaderboard**: Ranked table on Dashboard comparing all 5 assets
  - Columns: Rank, Asset, Status, Windows (dot indicators), WR%, PF, EV/Trade, Max DD, P/L, Trades, Reliability Score
  - Reliability = Windows(40%) + WR(25%) + PF(25%) + DD(10%)
  - Rank icons: Crown (#1), Medal (#2), Award (#3)
  - Failure Analysis section at bottom for non-robust entries
  - Technical reference footer: "MA + VPVR + Candle Patterns"
- [x] **Auditory Notifications**: Web Audio API chime (C5→E5→G5 rising) on ROBUST 3/3 discovery
  - Sound toggle button with localStorage persistence
  - Also triggers toast notification
- [x] **Performance Fix**: Leaderboard caching during optimization to prevent timeouts
- [x] **Telegram Alert History**: Error-resilient endpoint with try/catch

## Testing Status (4 iterations, all passed)
- Iteration 1: Core V4.3 backend/frontend verified
- Iteration 2: Bug fix + Telegram discovery verified  
- Iteration 3: Progress indicator + alert history verified
- Iteration 4: Leaderboard + 5-symbol Backtest verified

## Prioritized Backlog
### P1 (High)
- Run full Walk-Forward optimization to populate all leaderboard fields (PF, DD, trades)
- Add WebSocket for real-time leaderboard updates during optimization

### P2 (Medium)
- Multi-timeframe optimization (4H, 1D)
- Export leaderboard + optimization results to CSV/JSON
- Desktop push notifications (via Notification API) alongside sound
