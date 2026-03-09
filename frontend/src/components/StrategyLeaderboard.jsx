import { useState, useEffect, useRef, useCallback } from "react";
import axios from "axios";
import { cn } from "@/lib/utils";
import {
  Trophy, ShieldCheck, AlertTriangle, TrendingUp, TrendingDown,
  RefreshCw, Volume2, VolumeX, Crown, Medal, Award, Wifi, WifiOff
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { toast } from "sonner";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;
const WS_URL = process.env.REACT_APP_BACKEND_URL?.replace("https://", "wss://").replace("http://", "ws://");

const RANK_ICONS = [Crown, Medal, Award];
const RANK_COLORS = ["#FFD600", "#C0C0C0", "#CD7F32"];

function ReliabilityBar({ score, baseScore, adjustment }) {
  const color = score >= 80 ? "#00FF94" : score >= 50 ? "#FFD600" : score >= 25 ? "#FF8C00" : "#FF0055";
  return (
    <div className="flex items-center gap-1.5 min-w-[130px]">
      <div className="flex-1 h-1.5 bg-[#1c1c1e] overflow-hidden">
        <div
          className="h-full transition-all duration-700"
          style={{ width: `${Math.min(score, 100)}%`, backgroundColor: color }}
        />
      </div>
      <span className="text-xs font-mono font-bold" style={{ color }}>{score.toFixed(0)}</span>
      {adjustment !== 0 && (
        <span className={cn("text-[8px] font-mono", adjustment > 0 ? "text-[#00FF94]" : "text-[#FF0055]")}>
          {adjustment > 0 ? "+" : ""}{adjustment.toFixed(0)}
        </span>
      )}
    </div>
  );
}

function WindowDots({ windows }) {
  if (!windows || windows.length === 0) return <span className="text-[10px] text-[#555]">—</span>;
  return (
    <div className="flex gap-0.5">
      {windows.map((w, i) => (
        <div
          key={i}
          className={cn(
            "w-3 h-3 flex items-center justify-center text-[8px] font-mono font-bold",
            w.passed ? "bg-[#00FF94]/20 text-[#00FF94]" : "bg-[#FF0055]/20 text-[#FF0055]"
          )}
          title={`W${w.window}: WR ${w.wr}% PF ${w.pf}`}
        >
          {w.passed ? "+" : "-"}
        </div>
      ))}
    </div>
  );
}

function Sparkline({ data, width = 80, height = 24 }) {
  if (!data || data.length < 2) return <span className="text-[10px] text-[#555]">—</span>;
  const min = Math.min(...data);
  const max = Math.max(...data);
  const range = max - min || 1;
  const points = data.map((v, i) => {
    const x = (i / (data.length - 1)) * width;
    const y = height - ((v - min) / range) * (height - 4) - 2;
    return `${x},${y}`;
  }).join(" ");
  const lastVal = data[data.length - 1];
  const color = lastVal >= 0 ? "#00FF94" : "#FF0055";
  return (
    <svg width={width} height={height} className="inline-block">
      <polyline fill="none" stroke={color} strokeWidth="1.5" points={points} />
      <circle cx={(data.length - 1) / (data.length - 1) * width} cy={height - ((lastVal - min) / range) * (height - 4) - 2} r="2" fill={color} />
    </svg>
  );
}

function LiveDeviation({ deviation, liveWr, livePf }) {
  if (liveWr === 0 && livePf === 0) return <span className="text-[10px] text-[#555]">N/A</span>;
  const isPositive = deviation >= 0;
  return (
    <div className="text-center">
      <span className={cn("text-[11px] font-mono font-bold",
        isPositive ? "text-[#00FF94]" : "text-[#FF0055]"
      )}>
        {isPositive ? "+" : ""}{deviation.toFixed(1)}%
      </span>
      <div className="text-[8px] text-[#555]">
        L:{liveWr}% / PF:{livePf}
      </div>
    </div>
  );
}

export default function StrategyLeaderboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [wsConnected, setWsConnected] = useState(false);
  const [soundEnabled, setSoundEnabled] = useState(() => {
    return localStorage.getItem("smi-sound-enabled") === "true";
  });
  const prevRobustRef = useRef(new Set());
  const audioRef = useRef(null);
  const wsRef = useRef(null);

  const fetchLeaderboard = useCallback(async () => {
    try {
      const res = await axios.get(`${API}/analytics/strategy-leaderboard`);
      setData(res.data);
      // Track robust symbols for sound
      if (res.data?.leaderboard) {
        prevRobustRef.current = new Set(
          res.data.leaderboard.filter(e => e.is_robust).map(e => e.symbol)
        );
      }
    } catch (e) { /* silent */ }
    finally { setLoading(false); }
  }, []);

  const playRobustSound = useCallback(() => {
    try {
      if (!audioRef.current) {
        const ctx = new (window.AudioContext || window.webkitAudioContext)();
        audioRef.current = ctx;
      }
      const ctx = audioRef.current;
      const now = ctx.currentTime;
      [523.25, 659.25, 783.99].forEach((freq, i) => {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        osc.frequency.value = freq;
        gain.gain.setValueAtTime(0, now + i * 0.15);
        gain.gain.linearRampToValueAtTime(0.3, now + i * 0.15 + 0.05);
        gain.gain.linearRampToValueAtTime(0, now + i * 0.15 + 0.4);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(now + i * 0.15);
        osc.stop(now + i * 0.15 + 0.5);
      });
    } catch (e) {
      console.warn("Audio not available:", e);
    }
  }, []);

  // V4.4: WebSocket connection for real-time optimization updates
  useEffect(() => {
    if (!WS_URL) return;
    let reconnectTimeout;
    
    const connect = () => {
      try {
        const ws = new WebSocket(`${WS_URL}/ws/optimization`);
        wsRef.current = ws;
        
        ws.onopen = () => {
          setWsConnected(true);
          // Keep alive with pings
          const pingInterval = setInterval(() => {
            if (ws.readyState === WebSocket.OPEN) ws.send("ping");
          }, 15000);
          ws._pingInterval = pingInterval;
        };
        
        ws.onmessage = (event) => {
          try {
            const msg = JSON.parse(event.data);
            if (msg.type === "robust_discovery" && soundEnabled) {
              playRobustSound();
              toast.success(
                `ROBUST 3/3: ${msg.data.symbol.replace("USDT", "/USD")} — WR ${msg.data.win_rate}%, PF ${msg.data.profit_factor}`,
                { duration: 10000 }
              );
              // Refresh leaderboard after discovery
              fetchLeaderboard();
            }
            if (msg.type === "opt_progress") {
              setData(prev => prev ? { ...prev, is_optimizing: msg.data.is_running } : prev);
            }
          } catch (e) { /* parse error */ }
        };
        
        ws.onclose = () => {
          setWsConnected(false);
          if (ws._pingInterval) clearInterval(ws._pingInterval);
          reconnectTimeout = setTimeout(connect, 5000);
        };
        
        ws.onerror = () => {
          ws.close();
        };
      } catch (e) { /* connection error */ }
    };
    
    connect();
    return () => {
      clearTimeout(reconnectTimeout);
      if (wsRef.current) {
        if (wsRef.current._pingInterval) clearInterval(wsRef.current._pingInterval);
        wsRef.current.close();
      }
    };
  }, [soundEnabled, playRobustSound, fetchLeaderboard]);

  const toggleSound = () => {
    const next = !soundEnabled;
    setSoundEnabled(next);
    localStorage.setItem("smi-sound-enabled", String(next));
    if (next) {
      playRobustSound();
      toast.info("Sound notifications enabled");
    } else {
      toast.info("Sound notifications disabled");
    }
  };

  useEffect(() => {
    fetchLeaderboard();
    const interval = setInterval(fetchLeaderboard, 30000);
    return () => clearInterval(interval);
  }, [fetchLeaderboard]);

  if (loading && !data) {
    return (
      <div className="smi-card p-5" data-testid="strategy-leaderboard-loading">
        <div className="flex items-center gap-2 mb-4">
          <Trophy className="h-4 w-4 text-[#FFD600]" />
          <span className="font-mono text-sm font-semibold text-white uppercase tracking-wider">Strategy Leaderboard V4.4</span>
        </div>
        <div className="flex items-center justify-center py-8">
          <RefreshCw className="h-5 w-5 text-[#A1A1AA] animate-spin" />
          <span className="text-xs text-[#A1A1AA] ml-2">Loading leaderboard...</span>
        </div>
      </div>
    );
  }

  const leaderboard = data?.leaderboard || [];

  return (
    <div className="smi-card p-5" data-testid="strategy-leaderboard">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <Trophy className="h-4 w-4 text-[#FFD600]" />
          <h3 className="font-mono text-sm font-semibold text-white uppercase tracking-wider">
            Strategy Leaderboard V4.4
          </h3>
          {data?.is_optimizing && (
            <span className="text-[9px] font-mono px-1.5 py-0.5 bg-[#007AFF]/20 text-[#007AFF] animate-pulse">SCANNING</span>
          )}
        </div>
        <div className="flex items-center gap-2">
          {/* WS indicator */}
          <span className={cn("text-[9px] flex items-center gap-1",
            wsConnected ? "text-[#00FF94]" : "text-[#555]"
          )} data-testid="ws-status">
            {wsConnected ? <Wifi className="h-3 w-3" /> : <WifiOff className="h-3 w-3" />}
            {wsConnected ? "LIVE" : "POLL"}
          </span>
          <Button variant="ghost" size="icon" onClick={toggleSound}
            className={cn("h-7 w-7", soundEnabled ? "text-[#00FF94]" : "text-[#555]")}
            data-testid="sound-toggle-btn"
          >
            {soundEnabled ? <Volume2 className="h-3.5 w-3.5" /> : <VolumeX className="h-3.5 w-3.5" />}
          </Button>
          <Button variant="ghost" size="icon" onClick={fetchLeaderboard}
            className="h-7 w-7 text-[#A1A1AA] hover:text-[#00FF94]" data-testid="leaderboard-refresh-btn"
          >
            <RefreshCw className={cn("h-3.5 w-3.5", loading && "animate-spin")} />
          </Button>
        </div>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-xs font-mono" data-testid="leaderboard-table">
          <thead>
            <tr className="border-b border-[#27272a] text-[10px] text-[#555] uppercase">
              <th className="py-2 text-left w-8">#</th>
              <th className="py-2 text-left">Asset</th>
              <th className="py-2 text-center">Status</th>
              <th className="py-2 text-center">Win</th>
              <th className="py-2 text-right">WR%</th>
              <th className="py-2 text-right">PF</th>
              <th className="py-2 text-right">P/L</th>
              <th className="py-2 text-center">Live vs BT</th>
              <th className="py-2 text-center">30d Trend</th>
              <th className="py-2 text-left pl-3">Reliability</th>
            </tr>
          </thead>
          <tbody>
            {leaderboard.map((entry) => {
              const RankIcon = RANK_ICONS[entry.rank - 1];
              const rankColor = RANK_COLORS[entry.rank - 1] || "#555";
              const isPending = entry.status === "PENDING";

              return (
                <tr key={entry.symbol}
                  className={cn(
                    "border-b border-[#1c1c1e] transition-colors",
                    entry.is_robust ? "bg-[#00FF94]/3 hover:bg-[#00FF94]/5" :
                    isPending ? "opacity-40" : "hover:bg-[#121212]"
                  )}
                  data-testid={`leaderboard-row-${entry.symbol}`}
                >
                  <td className="py-2.5">
                    {RankIcon ? <RankIcon className="h-4 w-4" style={{ color: rankColor }} /> :
                      <span className="text-[#555] text-sm">{entry.rank}</span>}
                  </td>
                  <td className="py-2.5">
                    <div>
                      <span className="font-bold text-white text-sm">{entry.symbol.replace("USDT", "")}</span>
                      <span className="text-[#555]">/USD</span>
                      <p className="text-[9px] text-[#555] mt-0.5">
                        {entry.config_name !== "—" ? entry.config_name : ""}
                      </p>
                    </div>
                  </td>
                  <td className="py-2.5 text-center">
                    {entry.is_robust ? (
                      <Badge className="bg-[#00FF94]/15 text-[#00FF94] border-[#00FF94]/30 text-[10px]">
                        <ShieldCheck className="h-2.5 w-2.5 mr-0.5" /> ROBUST
                      </Badge>
                    ) : isPending ? (
                      <Badge className="bg-[#27272a] text-[#555] border-[#27272a] text-[10px]">PENDING</Badge>
                    ) : (
                      <Badge className="bg-[#FF0055]/10 text-[#FF0055] border-[#FF0055]/20 text-[10px]">
                        <AlertTriangle className="h-2.5 w-2.5 mr-0.5" /> {entry.status}
                      </Badge>
                    )}
                  </td>
                  <td className="py-2.5 text-center"><WindowDots windows={entry.window_results} /></td>
                  <td className={cn("py-2.5 text-right font-bold",
                    entry.win_rate >= 60 ? "text-[#00FF94]" :
                    entry.win_rate >= 50 ? "text-[#FFD600]" : "text-[#FF0055]"
                  )}>
                    {entry.win_rate > 0 ? `${entry.win_rate}%` : "—"}
                  </td>
                  <td className={cn("py-2.5 text-right font-bold",
                    entry.profit_factor >= 1.5 ? "text-[#00FF94]" :
                    entry.profit_factor >= 1.0 ? "text-[#FFD600]" : "text-[#FF0055]"
                  )}>
                    {entry.profit_factor > 0 ? entry.profit_factor.toFixed(2) : "—"}
                  </td>
                  <td className={cn("py-2.5 text-right font-bold",
                    entry.total_pl >= 0 ? "text-[#00FF94]" : "text-[#FF0055]"
                  )}>
                    {entry.total_pl !== 0 ? `${entry.total_pl >= 0 ? "+" : ""}$${entry.total_pl.toFixed(0)}` : "—"}
                  </td>
                  {/* V4.4: Live vs Backtest */}
                  <td className="py-2.5" data-testid={`live-deviation-${entry.symbol}`}>
                    <LiveDeviation deviation={entry.live_deviation || 0} liveWr={entry.live_win_rate || 0} livePf={entry.live_profit_factor || 0} />
                  </td>
                  {/* V4.4: Sparkline */}
                  <td className="py-2.5 text-center" data-testid={`sparkline-${entry.symbol}`}>
                    <Sparkline data={entry.sparkline} />
                  </td>
                  {/* Reliability with trend adjustment */}
                  <td className="py-2.5 pl-3">
                    <ReliabilityBar score={entry.reliability_score} baseScore={entry.base_reliability || entry.reliability_score} adjustment={entry.trend_adjustment || 0} />
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* Failure reasons */}
      {leaderboard.some(e => !e.is_robust && e.failure_analysis_reason && e.status !== "PENDING") && (
        <div className="mt-3 pt-3 border-t border-[#1c1c1e]">
          <p className="text-[10px] text-[#555] mb-1.5 font-mono uppercase">Failure Analysis</p>
          <div className="space-y-1">
            {leaderboard.filter(e => !e.is_robust && e.failure_analysis_reason && e.status !== "PENDING")
              .map(e => (
                <div key={e.symbol} className="flex items-center gap-2 text-[10px] font-mono">
                  <span className="text-[#A1A1AA] w-8">{e.symbol.replace("USDT", "")}</span>
                  <span className="text-[#FF0055]/70">{e.failure_analysis_reason}</span>
                </div>
              ))}
          </div>
        </div>
      )}

      {/* Legend */}
      <div className="mt-3 pt-3 border-t border-[#1c1c1e] flex items-center justify-between flex-wrap gap-2">
        <div className="flex items-center gap-4 text-[9px] text-[#555] font-mono">
          <span>Reliability = Windows(40%) + WR(25%) + PF(25%) + DD(10%) + Trend Adj.</span>
        </div>
        <div className="flex items-center gap-3 text-[9px] text-[#555]">
          <span className="flex items-center gap-1">
            <TrendingUp className="h-3 w-3" /> ADX/EMA Fan + VPVR POC + Swing Levels
          </span>
          <span>V4.4 Sniper Engine</span>
        </div>
      </div>
    </div>
  );
}
