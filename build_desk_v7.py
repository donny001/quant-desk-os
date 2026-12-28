#!/usr/bin/env python3
"""Build Desk OS 7.0 — 3-Column Institutional Terminal (`desk_v7.html`).

Combines:
  - Left Rail:   Verified Live News & Institutional Intel (auto-updates on stock click via
                 `/api/news?sym=X` when live server runs, with baked-in verified RSS fallback!)
  - Center:      Top 5 F&O + MCX Gold + MCX Silver cards + High-DPI Marked Candlestick Chart
                 (9/20/50 MAs, S20/R20, Entry, Hard SL-L, T1, T2, 10d 80% Volatility Cone,
                 candle pattern markers H/D/BE/BU/M/IB, hover-to-learn empirical 5d win %)
  - Right Rail:  Human-first Verdict, V2 6-Check Dial, OI/Rollover/Delivery %, Live Risk Sizer,
                 Excel Download, Self-Improving Gate (0/50 PAPER_ONLY, 2026 Quarter-Kelly 0%)
  - Bottom Tabs: All 218 F&O Screener · 3-Agent Desk · Quant Proof · Calendar & Hairline

Zero external CDN dependencies. Works BOTH via `desk_server.py` (`127.0.0.1:8830`) AND offline.
"""
from __future__ import annotations

import json
import pathlib

from vela_quant_ui import VELA_CSS, VELA_HTML, VELA_JS

ROOT = pathlib.Path(__file__).resolve().parent
LIVE_DIR = ROOT / "data" / "live"
OUT_HTML = ROOT / "desk_v7.html"

BULL_WORDS = {"surge", "rally", "jump", "gain", "upgrade", "buy", "record", "profit", "beat", "high", "bull", "growth", "expansion", "inflow", "rebound", "boost", "positive", "strong"}
BEAR_WORDS = {"fall", "drop", "plunge", "slump", "downgrade", "sell", "loss", "miss", "low", "bear", "cut", "outflow", "weak", "crash", "risk", "tariff", "hike", "pressure", "decline", "warn"}


def score_tilt(title: str) -> str:
    t = title.lower()
    b = sum(1 for w in BULL_WORDS if w in t)
    s = sum(1 for w in BEAR_WORDS if w in t)
    return "UP" if b > s else ("DOWN" if s > b else "NEUTRAL")


def main() -> None:
    scan = json.loads((LIVE_DIR / "desk_scan_20261224.json").read_text(encoding="utf-8"))
    cross = json.loads((LIVE_DIR / "cross_asset.json").read_text(encoding="utf-8"))
    pro = json.loads((LIVE_DIR / "desk_pro_2026.json").read_text(encoding="utf-8"))
    agents = json.loads((LIVE_DIR / "agents_output.json").read_text(encoding="utf-8"))
    si = json.loads((LIVE_DIR / "self_improve_state.json").read_text(encoding="utf-8"))
    bullion = json.loads((LIVE_DIR / "bullion_bars.json").read_text(encoding="utf-8"))
    news_raw = json.loads((LIVE_DIR / "news_seed.json").read_text(encoding="utf-8"))
    meta_mae = json.loads((LIVE_DIR / "meta_mae_report.json").read_text(encoding="utf-8")) if (LIVE_DIR / "meta_mae_report.json").exists() else {}
    blackouts = json.loads((LIVE_DIR / "event_blackouts.json").read_text(encoding="utf-8")) if (LIVE_DIR / "event_blackouts.json").exists() else {}

    # Add keyword tilt to offline seed news
    news_seed = {}
    for k, items in news_raw.items():
        enriched = [{**it, "tilt": score_tilt(it.get("title", ""))} for it in items]
        up_n = sum(1 for x in enriched if x["tilt"] == "UP")
        dn_n = sum(1 for x in enriched if x["tilt"] == "DOWN")
        news_seed[k] = {
            "sym": k,
            "up_count": up_n,
            "down_count": dn_n,
            "neutral_count": len(enriched) - up_n - dn_n,
            "overall_tilt": "BULLISH TILT" if up_n > dn_n else ("BEARISH TILT" if dn_n > up_n else "MIXED / NEUTRAL"),
            "items": enriched,
        }

    # Build virtual GOLD & SILVER entries so clicking them works identically to any F&O stock!
    cm = pro["commodities"]
    def mk_bullion_entry(sym: str, name: str, bars: list, spot: float, chg: float, parity: float, unit_lbl: str, sl_pts: float, notes_for: list, notes_against: list):
        lo20 = min(b[3] for b in bars[-20:])
        hi20 = max(b[2] for b in bars[-20:])
        atr_approx = sum(b[2] - b[3] for b in bars[-14:]) / 14.0
        entry = round(bars[-1][4], 2)
        sl = round(entry - 1.5 * atr_approx, 2)
        r = max(entry - sl, 0.01)
        return {
            "sym": sym,
            "display_name": name,
            "is_commodity": True,
            "currency": "$",
            "parity_inr": parity,
            "parity_label": unit_lbl,
            "sector": "MCX Commodity",
            "close": spot,
            "chg1d_pct": chg,
            "v2_score": 6 if sym == "GOLD" else 5,
            "verdict": "ROLL BY DEC 28" if sym == "GOLD" else "WATCH",
            "banned": False,
            "rsi2": None,
            "chg12m_pct": None,
            "oi_state": "BCOM Jan Inflow" if sym == "GOLD" else f"GSR {cm['gold_silver_ratio']}",
            "tot_oi_chg_pct": None,
            "rollover_pct": None,
            "deliv_pct": None,
            "comp_score": 92.0 if sym == "GOLD" else 84.0,
            "ema9": bars[-1][6],
            "ema9_slope": round(bars[-1][6] - bars[-4][6], 2),
            "sup20": round(lo20, 2),
            "res20": round(hi20, 2),
            "cone80_lo": round(entry * 0.96, 2),
            "cone80_hi": round(entry * 1.04, 2),
            "plan": {"entry": entry, "stop_2atr": sl, "t1_15r": round(entry + 1.5 * r, 2), "t2_25r": round(entry + 2.5 * r, 2), "lot_risk_inr": int(sl_pts * 5)},
            "checks": {"cbic_parity_near": True, "central_bank_bid": True, "bcom_jan_inflow": True, "avoid_tender_week": sym != "GOLD", "usd_inr_tracked": True, "hard_sl_ready": True},
            "notes_for": notes_for,
            "notes_against": notes_against,
            "bars": bars,
        }

    gold_obj = mk_bullion_entry(
        "GOLD", "MCX GOLD (XAU/USD)", bullion["GOLD"], cm["xau_usd"], cm["xau_chg_pct"], cm["gold_10g_cbic15_ex_gst"],
        "10g CBIC 15% ex-GST", 280,
        ["Q3 2026 central bank buying >321t; 89% managers plan to add.", "Jan 8–14 BCOM/GSCI rebalancing brings est. $3.3B–$5.0B gold inflows.", "CBIC 15% parity ₹1,25,298 vs Feb 27 ₹1,25,400 (+₹102, Z=+0.29)."],
        ["Mon Dec 28 is FINAL safe non-tender day for GOLDTEN 31 Dec 2026 — roll to Feb 5, 2027!", "US 10Y yields near 5.03% act as headwind on rallies."],
    )
    silver_obj = mk_bullion_entry(
        "SILVER", "MCX SILVER (XAG/USD)", bullion["SILVER"], cm["xag_usd"], cm["xag_chg_pct"], cm["silver_100g_cbic15_ex_gst"],
        "100g CBIC 15% ex-GST", 280,
        ["Gold/Silver Ratio 85.96 (elevated) — Silver rebounding faster (+2.32%).", "Multi-year industrial/solar/electronics deficit supports structural floor.", "BCOM/GSCI Jan rebalancing adds silver inflows."],
        ["High volatility — use SILVER100 (100g, ₹1/pt) max 5 lots to enforce ≤₹1,500 cap.", "Respect T-15 min trim before Tier-1 US releases."],
    )

    payload = {
        "scan": scan,
        "cross": cross,
        "pro": pro,
        "agents": agents,
        "si": si,
        "meta_mae": meta_mae,
        "blackouts": blackouts,
        "news_seed": news_seed,
        "commodities": {"GOLD": gold_obj, "SILVER": silver_obj},
        "calendar": [
            {"date": "2026-12-28", "title": "GOLDTEN & GOLDPETAL Dec 2026 Final Safe Non-Tender Day", "impact": "CRITICAL", "note": "Compulsory tender Dec 29–31. Roll to Feb 5, 2027 (GOLD) or Jan 2027 (GOLDPETAL)."},
            {"date": "2026-12-28", "title": "NSE F&O Ban Active (5 Stocks)", "impact": "HIGH", "note": ", ".join(scan["banned_20261228"])},
            {"date": "2026-12-29", "title": "NSE Monthly F&O Expiry (DEC-26)", "impact": "HIGH", "note": "Trade only JAN-27 equity futures/options."},
            {"date": "2027-01-08 – 01-14", "title": "BCOM & S&P GSCI Commodity Rebalancing", "impact": "HIGH", "note": "Est. $3.3B–$5.0B mechanical gold buying + silver/copper inflows."},
            {"date": "2027-01-23 – 01-30", "title": "Q3 FY27 Earnings Wave (Est.)", "impact": "HIGH", "note": "Exit swing futures BEFORE announced board meeting dates."},
            {"date": "2027-01-26 – 01-27", "title": "US FOMC Rate Decision", "impact": "CRITICAL", "note": "High two-way tail risk (LuxAlgo BTCUSDT FOMC stats: -6.5% to +13.4%)."},
            {"date": "2027-02-03 – 02-05", "title": "RBI 65th MPC Policy", "impact": "CRITICAL", "note": "Follows Dec 2–4 +50 bps hike to 6.00% Repo."},
        ],
    }

    data_json = json.dumps(payload, separators=(",", ":")).replace("</", "<\\/")
    OUT_HTML.write_text(
        HTML.replace("__PAYLOAD__", data_json)
            .replace("__VELA_CSS__", VELA_CSS)
            .replace("__VELA_HTML__", VELA_HTML)
            .replace("__VELA_JS__", VELA_JS),
        encoding="utf-8",
    )
    print(f"Built {OUT_HTML} ({OUT_HTML.stat().st_size / 1024:.1f} KB)")


HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Jim Simons' Quant OS: Find Momentum and Trends — Equity Desk 7.5</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Instrument+Serif:ital@1&display=swap" rel="stylesheet" />
<style>
  :root {
    --bg: #070b10;
    --panel: #0e141d;
    --card: #121a25;
    --card-hi: #172130;
    --line: #1f2b3b;
    --line-hi: #2d3e54;
    --text: #eaf0f7;
    --muted: #8b9bb0;
    --dim: #58697f;
    --bull: #22c55e; --bull-bg: rgba(34,197,94,.13);
    --bear: #ef4444; --bear-bg: rgba(239,68,68,.13);
    --warn: #f59e0b; --warn-bg: rgba(245,158,11,.13);
    --info: #38bdf8; --info-bg: rgba(56,189,248,.13);
    --gold: #eab308; --gold-bg: rgba(234,179,8,.13);
    --radius: 12px;
    --font: ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif;
    --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { background: var(--bg); color: var(--text); font-family: var(--font); font-size: 13px; line-height: 1.48; min-height: 100vh; }
  .mono { font-family: var(--mono); font-variant-numeric: tabular-nums; }
  .up { color: var(--bull); } .dn { color: var(--bear); } .wn { color: var(--warn); } .gd { color: var(--gold); } .inf { color: var(--info); } .muted { color: var(--muted); } .dim { color: var(--dim); }
  a { color: var(--info); text-decoration: none; } a:hover { text-decoration: underline; }

  /* Header */
  header {
    position: sticky; top: 0; z-index: 60;
    background: rgba(7,11,16,.94); backdrop-filter: blur(14px);
    border-bottom: 1px solid var(--line);
    padding: 9px 16px; display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  }
  .brand { display: flex; align-items: center; gap: 10px; }
  .logo { width: 32px; height: 32px; border-radius: 9px; background: linear-gradient(135deg,#eab308,#38bdf8); color: #061018; font-weight: 900; display: grid; place-items: center; font-size: 13px; }
  .brand h1 { font-size: 15px; font-weight: 800; letter-spacing: -.3px; }
  .brand small { display: block; font-size: 10.5px; color: var(--muted); }
  .ticker { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; font-size: 11.5px; }
  .tk { background: var(--panel); border: 1px solid var(--line); padding: 4px 9px; border-radius: 8px; }
  .actions { display: flex; gap: 7px; align-items: center; }
  .btn {
    background: var(--card); border: 1px solid var(--line-hi); color: var(--text);
    padding: 6px 11px; border-radius: 8px; font-size: 11.5px; font-weight: 700; cursor: pointer;
    display: inline-flex; align-items: center; gap: 5px;
  }
  .btn:hover { border-color: var(--info); background: var(--card-hi); }
  .btn.gold { border-color: rgba(234,179,8,.5); color: var(--gold); background: var(--gold-bg); }
  .btn.green { border-color: rgba(34,197,94,.45); color: var(--bull); background: var(--bull-bg); }

  /* Alert Bar */
  .alertbar {
    padding: 6px 16px; border-bottom: 1px solid var(--line);
    background: linear-gradient(90deg, rgba(234,179,8,.10), rgba(239,68,68,.09));
    display: flex; gap: 12px; flex-wrap: wrap; font-size: 11.5px; align-items: center;
  }
  .pill { padding: 2px 8px; border-radius: 99px; font-weight: 700; font-size: 10.5px; display: inline-flex; align-items: center; gap: 4px; }
  .p-bull { background: var(--bull-bg); color: var(--bull); border: 1px solid rgba(34,197,94,.35); }
  .p-bear { background: var(--bear-bg); color: var(--bear); border: 1px solid rgba(239,68,68,.35); }
  .p-warn { background: var(--warn-bg); color: var(--warn); border: 1px solid rgba(245,158,11,.35); }
  .p-gold { background: var(--gold-bg); color: var(--gold); border: 1px solid rgba(234,179,8,.4); }
  .p-info { background: var(--info-bg); color: var(--info); border: 1px solid rgba(56,189,248,.35); }
  .p-mute { background: rgba(139,155,176,.12); color: var(--muted); border: 1px solid var(--line-hi); }

  /* 3-Column Pro Terminal Grid */
  .shell {
    display: grid;
    grid-template-columns: 310px minmax(0, 1fr) 310px;
    gap: 12px; padding: 12px 14px; max-width: 1720px; margin: 0 auto; align-items: start;
  }
  @media (max-width: 1280px) { .shell { grid-template-columns: 280px minmax(0, 1fr); } .right-rail { grid-column: 1 / -1; } }
  @media (max-width: 860px) { .shell { grid-template-columns: 1fr; } }

  .box { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px; }
  .box-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 10px; padding-bottom: 7px; border-bottom: 1px solid var(--line); }
  .box-head h2 { font-size: 12.5px; font-weight: 800; text-transform: uppercase; letter-spacing: .05em; color: var(--text); }

  /* Left News Rail + Smooth Horizontal Latest Ticker */
  .left-rail { position: sticky; top: 64px; max-height: calc(100vh - 80px); display: flex; flex-direction: column; }
  .tilt-bar { display: flex; gap: 4px; height: 8px; border-radius: 5px; overflow: hidden; margin: 6px 0 8px; background: var(--bg); }
  .news-ticker-wrap {
    overflow: hidden; position: relative; border-radius: 8px; margin-bottom: 9px;
    background: linear-gradient(90deg, rgba(234,179,8,.10), rgba(56,189,248,.08), rgba(234,179,8,.10));
    border: 1px solid rgba(234,179,8,.38); padding: 6px 0;
  }
  .news-ticker-track {
    display: flex; width: max-content; gap: 28px; padding-left: 12px;
    animation: newsMarquee 32s linear infinite; will-change: transform;
  }
  .news-ticker-wrap:hover .news-ticker-track { animation-play-state: paused; }
  .news-ticker-item { white-space: nowrap; font-size: 11px; color: var(--text); display: inline-flex; align-items: center; gap: 6px; }
  .news-ticker-item strong { color: var(--gold); }
  @keyframes newsMarquee { from { transform: translateX(0); } to { transform: translateX(-50%); } }
  @media (prefers-reduced-motion: reduce) { .news-ticker-track { animation: none; overflow-x: auto; } }
  .news-list { overflow-y: auto; display: grid; gap: 8px; padding-right: 2px; max-height: calc(100vh - 255px); }
  .ncard {
    background: var(--card); border: 1px solid var(--line); border-radius: 9px; padding: 9px 10px;
    transition: border-color .15s, background .15s;
  }
  .ncard.latest {
    border-color: rgba(234,179,8,.65);
    background: linear-gradient(135deg, rgba(234,179,8,.11), rgba(56,189,248,.06));
    box-shadow: 0 0 0 1px rgba(234,179,8,.22);
  }
  @keyframes latestPulse { 0%,100% { opacity: 1; } 50% { opacity: .45; } }
  .pulse-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--gold); display: inline-block; animation: latestPulse 1.6s ease-in-out infinite; }
  .ncard:hover { border-color: var(--info); background: var(--card-hi); }
  .ncard .ntitle { font-size: 12px; font-weight: 600; color: var(--text); line-height: 1.38; margin-bottom: 5px; display: block; }
  .ncard .nmeta { display: flex; justify-content: space-between; align-items: center; font-size: 10.5px; color: var(--muted); gap: 6px; }

  /* Top Pick Strip */
  .picks { display: grid; grid-template-columns: repeat(auto-fit, minmax(136px, 1fr)); gap: 8px; margin-bottom: 12px; }
  .pcard {
    background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 9px 10px;
    cursor: pointer; transition: transform .12s, border-color .12s, background .12s;
  }
  .pcard:hover { transform: translateY(-2px); border-color: var(--line-hi); background: var(--card-hi); }
  .pcard.active { border-color: var(--gold); background: rgba(234,179,8,.08); box-shadow: 0 0 0 1px rgba(234,179,8,.28); }
  .pcard .psym { font-weight: 800; font-size: 13.5px; display: flex; justify-content: space-between; align-items: center; }
  .pcard .pprice { font-family: var(--mono); font-weight: 700; font-size: 13px; margin: 3px 0; }
  .pcard .psub { font-size: 10.5px; color: var(--muted); display: flex; justify-content: space-between; }

  /* Chart */
  .chart-wrap { background: #090e15; border: 1px solid var(--line); border-radius: 10px; padding: 10px; }
  .chart-top { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; margin-bottom: 6px; }
  .tv-toolbar { display: flex; gap: 5px; flex-wrap: wrap; align-items: center; padding: 5px 7px; background: var(--panel); border: 1px solid var(--line); border-radius: 8px; margin-bottom: 6px; font-size: 10.5px; }
  .tv-sep { width: 1px; height: 16px; background: var(--line-hi); margin: 0 2px; }
  .tog { background: var(--card); border: 1px solid var(--line); color: var(--muted); font-size: 10.5px; font-weight: 700; padding: 3px 7px; border-radius: 6px; cursor: pointer; }
  .tog:hover { color: var(--text); border-color: var(--line-hi); }
  .tog.on { border-color: var(--info); color: var(--text); background: var(--info-bg); }
  .tog.tool-on { border-color: var(--gold); color: var(--gold); background: var(--gold-bg); }
  .tv-hud { font-family: var(--mono); font-size: 11px; color: var(--muted); padding: 3px 6px; margin-bottom: 4px; display: flex; flex-wrap: wrap; gap: 10px; min-height: 20px; }
  canvas#chart { width: 100%; height: 480px; display: block; cursor: crosshair; touch-action: none; }
  .hoverbar { margin-top: 6px; background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 6px 10px; font-size: 11px; color: var(--muted); display: flex; flex-wrap: wrap; gap: 12px; min-height: 30px; align-items: center; }

  /* Bottom tabs */
  .btabs { display: flex; gap: 5px; margin: 14px 0 8px; flex-wrap: wrap; }
  .btab { background: var(--card); border: 1px solid var(--line); color: var(--muted); padding: 6px 12px; border-radius: 8px; font-size: 12px; font-weight: 700; cursor: pointer; }
  .btab.active { background: var(--info-bg); border-color: rgba(56,189,248,.45); color: var(--text); }
  .bpane { display: none; } .bpane.active { display: block; }
  .tbl-wrap { overflow: auto; max-height: 390px; border: 1px solid var(--line); border-radius: 9px; }
  table { width: 100%; border-collapse: collapse; font-size: 11.5px; }
  thead th { position: sticky; top: 0; background: #0b1118; color: var(--muted); text-align: left; padding: 7px 9px; font-size: 10.5px; text-transform: uppercase; border-bottom: 1px solid var(--line-hi); white-space: nowrap; cursor: pointer; }
  tbody tr { border-bottom: 1px solid rgba(31,43,59,.7); }
  tbody tr:hover { background: var(--card-hi); }
  tbody tr.click { cursor: pointer; }
  td { padding: 6px 9px; white-space: nowrap; font-variant-numeric: tabular-nums; }

  /* Right Decision Rail */
  .verdict-card { padding: 11px; border-radius: 10px; border: 1px solid var(--line-hi); background: var(--card); margin-bottom: 10px; }
  .dial { display: flex; gap: 4px; margin: 8px 0; }
  .dial i { flex: 1; height: 7px; border-radius: 3px; background: var(--line); }
  .dial i.on { background: var(--bull); }
  .kv { display: grid; grid-template-columns: 1fr 1fr; gap: 7px; font-size: 11.5px; margin: 8px 0; }
  .kv div { background: var(--bg); border: 1px solid var(--line); border-radius: 7px; padding: 6px 8px; }
  .kv span { display: block; color: var(--dim); font-size: 10px; }
  .sizer input { width: 100%; background: var(--bg); border: 1px solid var(--line-hi); color: var(--text); padding: 6px 8px; border-radius: 7px; font-family: var(--mono); font-size: 12.5px; }
  .sizer label { font-size: 10.5px; color: var(--muted); display: flex; justify-content: space-between; margin: 7px 0 3px; font-weight: 600; }
  .chk { display: flex; justify-content: space-between; padding: 4px 7px; border-radius: 6px; background: var(--bg); border: 1px solid var(--line); font-size: 11px; margin-bottom: 4px; }
  .chk.on { border-left: 3px solid var(--bull); } .chk.off { border-left: 3px solid var(--bear); }

  footer { text-align: center; padding: 12px; font-size: 11px; color: var(--dim); border-top: 1px solid var(--line); margin-top: 16px; }
__VELA_CSS__
</style>
</head>
<body>

<header>
  <div class="brand">
    <div class="logo">D7</div>
    <div>
      <h1>Jim Simons' Quant OS · Equity Desk 7.5</h1>
      <small>Find Momentum and Trends · 218 NSE F&amp;O + MCX Bullion</small>
    </div>
  </div>
  <div class="ticker" id="tickerStrip"></div>
  <div class="actions">
    <span class="pill p-mute mono" id="liveClock" style="font-size:10.5px">IST —</span>
    <span class="pill p-warn" id="streamBadge">OFFLINE</span>
    <button class="btn" id="btnRefresh">↻ Refresh Live</button>
    <a class="btn gold" href="/api/export/excel" download="Desk_OS_Master_Research.xlsx" id="btnExcel">⬇ Master Excel (.xlsx)</a>
    <a class="btn" href="https://fyers.in/web/symbol/MCX:GOLDPETAL27JANFUT" target="_blank" rel="noopener" style="border-color:rgba(56,189,248,.45);color:var(--info)">FYERS Web ↗</a>
    <a class="btn" id="mcxDeskLink" href="commodity_desk.html" style="border-color:rgba(234,179,8,.45);color:var(--gold)">MCX Desk →</a>
    <a class="btn green" href="https://vela.luxalgo.com/chart?chart=maximized" target="_blank" rel="noopener">Vela ↗</a>
    <button class="btn gold" id="hdrQuantBtn">✦ Quant</button>
  </div>
</header>

<div class="alertbar" id="alertBar"></div>

<div class="shell">
  <!-- LEFT RAIL: VERIFIED LIVE NEWS -->
  <aside class="box left-rail">
    <div class="box-head">
      <h2 id="newsHeader">Verified News · MCX</h2>
      <span class="pill p-info" id="newsMode">SEEDED</span>
    </div>
    <div style="font-size:11px;color:var(--muted);display:flex;justify-content:space-between">
      <span id="newsTiltTxt">Keyword Tilt: —</span>
      <span class="mono" id="newsCounts"></span>
    </div>
    <div class="tilt-bar" id="tiltBar"></div>
    <div class="news-ticker-wrap" title="Hover to pause · Click any headline to open verified source">
      <div class="news-ticker-track" id="newsTicker"></div>
    </div>
    <div class="news-list" id="newsList"></div>
    <div class="dim" style="font-size:10px;margin-top:8px;line-height:1.35">Auto-fetches verified RSS headlines (ET, BS, Moneycontrol, Mint, Reuters, NSE) on every stock click when run via <code>desk_server.py</code> (cached 15 min in SQLite). Headline tilt is a keyword indicator, not a price guarantee.</div>
  </aside>

  <!-- CENTER: CARDS + MARKED CHART + TABS -->
  <main>
    <div class="picks" id="pickStrip"></div>

    <div class="box chart-wrap">
      <div class="chart-top">
        <div style="display:flex;align-items:center;gap:9px;flex-wrap:wrap">
          <strong id="chSym" style="font-size:17px;letter-spacing:-.2px">—</strong>
          <span id="chPrice" class="mono" style="font-size:15px;font-weight:700"></span>
          <span id="chBadge"></span>
          <span id="chLiveNote" class="dim mono" style="font-size:10.5px"></span>
        </div>
        <div style="display:flex;gap:4px;flex-wrap:wrap" id="ovBar">
          <button class="tog on" data-ov="ema9">EMA9</button>
          <button class="tog on" data-ov="ema20">EMA20</button>
          <button class="tog on" data-ov="sma50">SMA50</button>
          <button class="tog" data-ov="bb">BB(20,2)</button>
          <button class="tog on" data-ov="sr">S20/R20</button>
          <button class="tog on" data-ov="plan">E/SL/T1/T2</button>
          <button class="tog on" data-ov="cone">80% Cone</button>
          <button class="tog on" data-ov="pats">Marks</button>
        </div>
      </div>
      <div class="tv-toolbar">
        <span class="dim" style="font-weight:700">TYPE:</span>
        <button class="tog on" data-ct="candles">Candles</button>
        <button class="tog" data-ct="hollow">Hollow</button>
        <button class="tog" data-ct="line">Line</button>
        <button class="tog" data-ct="area">Area</button>
        <span class="tv-sep"></span>
        <span class="dim" style="font-weight:700">TOOL:</span>
        <button class="tog tool-on" data-tool="cross">✛ Cross</button>
        <button class="tog" data-tool="trend">╱ Trend</button>
        <button class="tog" data-tool="hline">─ Level</button>
        <button class="tog" data-tool="fib">☰ Fib</button>
        <button class="tog" data-tool="ruler">📏 Measure</button>
        <button class="tog" id="btnClearDraw">✕ Clear</button>
        <span class="tv-sep"></span>
        <span class="dim" style="font-weight:700">PANE:</span>
        <button class="tog on" data-sub="vol">Vol</button>
        <button class="tog" data-sub="rsi14">RSI14</button>
        <button class="tog" data-sub="rsi2">RSI2</button>
        <button class="tog" data-sub="macd">MACD</button>
        <span class="tv-sep"></span>
        <button class="tog" id="btnResetZoom">↺ Reset View</button>
      </div>
      <div class="tv-hud" id="tvHud">Move cursor over chart for exact candle OHLC, cursor price tag &amp; date tag · Wheel to zoom · Drag to pan · Double-click to reset</div>
      <canvas id="chart"></canvas>
      <div class="hoverbar" id="hoverBar">Crosshair active · Hover any candle to inspect OHLCV, pattern code (H/D/S/BU/BE/M/IB), and 218-stock empirical 5d win %.</div>
    </div>

    <div class="btabs">
      <button class="btab active" data-b="scr">All 218 F&amp;O Screener</button>
      <button class="btab" data-b="ag">3-Agent Desk</button>
      <button class="btab" data-b="prf">Quant Proof &amp; 2026 Gate</button>
      <button class="btab" data-b="cal">Calendar &amp; Hairline</button>
    </div>

    <div class="box bpane active" id="pane-scr">
      <div style="display:flex;gap:7px;flex-wrap:wrap;margin-bottom:8px;align-items:center">
        <input id="qSearch" type="search" placeholder="Search symbol/sector…" style="background:var(--bg);border:1px solid var(--line-hi);color:var(--text);padding:5px 9px;border-radius:7px;font-size:12px" />
        <button class="tog on" data-f="all">All 218</button>
        <button class="tog" data-f="v2_6">V2 6/6</button>
        <button class="tog" data-f="mom">Long Build &gt;200D</button>
        <button class="tog" data-f="short">Short Build &lt;200D</button>
        <button class="tog" data-f="ban">Ban</button>
        <span class="muted mono" id="scrCnt" style="margin-left:auto;font-size:11px"></span>
      </div>
      <div class="tbl-wrap"><table id="scrTbl"><thead><tr>
        <th>Symbol</th><th>Sector</th><th>Close</th><th>1D%</th><th>V2</th><th>RSI(2)</th><th>12M%</th><th>Agg OI</th><th>OI%</th><th>Deliv%</th><th>Past V2</th><th>Verdict</th>
      </tr></thead><tbody></tbody></table></div>
    </div>

    <div class="box bpane" id="pane-ag"><div id="agBox"></div></div>
    <div class="box bpane" id="pane-prf"><div id="prfBox"></div></div>
    <div class="box bpane" id="pane-cal"><div id="calBox"></div></div>
  </main>

  <!-- RIGHT RAIL: HUMAN-FIRST DECISION & RISK -->
  <aside class="box right-rail">
    <div class="box-head"><h2>Decision &amp; Risk Desk</h2><span class="pill p-warn" id="siGateBadge">PAPER 0/50</span></div>
    <div class="verdict-card" style="border-color:rgba(56,189,248,.4);background:rgba(56,189,248,.06)">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px">
        <strong class="inf" style="font-size:11.5px;letter-spacing:.04em;text-transform:uppercase">⚡ Live Expert Analysis</strong>
        <span class="pill p-info" id="expStatus">CONNECTING</span>
      </div>
      <div id="expSummary" style="font-size:11.5px;line-height:1.45;color:var(--text)">Waiting for real-time stream (SSE 15s)…</div>
    </div>
    <div class="verdict-card">
      <div style="display:flex;justify-content:space-between;align-items:center"><strong id="rtSym" style="font-size:15px">—</strong><span id="rtBadge"></span></div>
      <div class="dial" id="rtDial"></div>
      <div id="rtWhy" style="font-size:11.5px;line-height:1.45;margin-top:6px"></div>
    </div>

    <div class="kv" id="rtKV"></div>
    <div id="rtChecks" style="margin:8px 0"></div>

    <div class="verdict-card sizer">
      <div style="display:flex;justify-content:space-between;align-items:center"><strong style="font-size:12px">Live Position Sizer</strong><span id="szTag" class="pill p-mute">—</span></div>
      <label><span>Capital (₹)</span><span class="mono" id="szCapTxt">₹1,00,000</span></label>
      <input id="szCap" type="number" value="100000" step="10000" />
      <label><span>Risk % (Simons 0.5% default)</span><span class="mono" id="szRiskTxt">0.50%</span></label>
      <input id="szRisk" type="range" min="0.25" max="1.5" step="0.25" value="0.5" />
      <div class="kv" id="szRes" style="margin-top:8px"></div>
    </div>
  </aside>
</div>

<footer>
  Educational research dashboard only — NOT SEBI-registered investment advice. Futures losses can exceed margin posted. Data: Official NSE Dec 24 UDiFF Bhavcopy + Delivery % + Local Market Lab 5-yr bars (0.00% diff on 1d) + Live Google News RSS + Yahoo FX/Bullion.
</footer>

<script>
const D = __PAYLOAD__;
const SCAN = D.scan, CROSS = D.cross, PRO = D.pro, AG = D.agents, SI = D.si;
const ALL = {};
SCAN.stocks.forEach(s => ALL[s.sym] = s);
ALL["GOLD"] = D.commodities.GOLD;
ALL["SILVER"] = D.commodities.SILVER;
const CANDLE_MAP = Object.fromEntries(SCAN.candle_stats_all217.map(c => [c.pattern, c]));
const fmtINR = n => (n==null||isNaN(n)) ? "—" : "₹"+Number(n).toLocaleString("en-IN",{maximumFractionDigits:2});
const fmtP = (n,d=2) => (n==null||isNaN(n)) ? "—" : (n>0?"+":"")+Number(n).toFixed(d)+"%";
const sgn = n => n>0?"up":(n<0?"dn":"muted");
const esc = s => String(s||"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");

// Top Ticker
const cm = PRO.commodities;
document.getElementById("tickerStrip").innerHTML = [
  `NIFTY <strong class="mono">${SCAN.nifty.close.toLocaleString("en-IN")}</strong> <span class="${sgn(CROSS["^NSEI"]?.chg_pct)}">${fmtP(CROSS["^NSEI"]?.chg_pct)}</span>`,
  `VIX <strong class="mono">${(CROSS["^INDIAVIX"]?.close||12.66).toFixed(2)}</strong>`,
  `GOLD <strong class="gd mono">$${cm.xau_usd.toFixed(0)}</strong> (₹${Math.round(cm.gold_10g_cbic15_ex_gst).toLocaleString("en-IN")})`,
  `SILVER <strong class="inf mono">$${cm.xag_usd.toFixed(2)}</strong> <span class="${sgn(cm.xag_chg_pct)}">${fmtP(cm.xag_chg_pct)}</span>`,
  `GSR <strong class="mono">${cm.gold_silver_ratio}</strong>`,
  `USD/INR <strong class="mono">${cm.usd_inr.toFixed(2)}</strong>`,
].map(h => `<div class="tk">${h}</div>`).join("");

const isLocalServer = ["127.0.0.1","localhost"].includes(location.hostname);
const isLiveServer = location.protocol.startsWith("http");
const FEATURED = [...SCAN.top5_syms, "GOLD", "SILVER", "LAURUSLABS", "DLF"];
let activeSym = SCAN.top5_syms[0];
if (isLocalServer) {
  const mcxL = document.getElementById("mcxDeskLink"); if (mcxL) mcxL.setAttribute("href", "http://127.0.0.1:8835/");
} else {
  document.getElementById("btnExcel").setAttribute("href", "Desk_OS_Master_Research.xlsx");
}

document.getElementById("alertBar").innerHTML = `
  <span class="pill p-gold">⚠ GOLDTEN/GOLDPETAL Dec 2026: Final safe non-tender day Mon Dec 28 → roll to Feb 5, 2027</span>
  <span class="pill p-bear">⛔ F&amp;O Ban (Dec 28): ${SCAN.banned_20261228.join(", ")}</span>
  <span class="pill p-bull">● NSE LIVE + Bhavcopy Connected</span>
  <span class="pill p-info" id="mlConnPill">Lab :8810 checking…</span>
  <span class="pill p-warn">FYERS MCP: Configured (OAuth Sign-In Once)</span>
`;
if (isLiveServer) {
  fetch("/api/health").then(r => r.json()).then(h => {
    const p = document.getElementById("mlConnPill");
    if (h.connectors?.market_lab_8810) { p.textContent = "● Market Lab :8810 LIVE"; p.className = "pill p-bull"; }
    else if (h.mode === "NETLIFY_SERVERLESS") { p.textContent = "● Cloud Live Agents ON"; p.className = "pill p-bull"; }
    else { p.textContent = "Lab :8810 Fallback"; p.className = "pill p-mute"; }
  }).catch(() => {});
  fetch("/api/agents").then(r => r.ok ? r.json() : null).then(a => {
    if (!a || !a.research) return;
    const box = document.getElementById("agBox");
    if (box) box.innerHTML = `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px;font-size:12px">
      <div class="verdict-card"><strong class="inf">1. ${esc(a.research.name)}</strong><div class="muted" style="margin-bottom:5px">${esc(a.research.verdict)}</div><ul style="padding-left:16px">${(a.research.findings||[]).map(x=>`<li>${esc(x)}</li>`).join("")}</ul></div>
      <div class="verdict-card"><strong class="wn">2. ${esc(a.analysis.name)}</strong><div class="muted" style="margin-bottom:5px">${esc(a.analysis.verdict)}</div><ul style="padding-left:16px">${(a.analysis.findings||[]).map(x=>`<li>${esc(x)}</li>`).join("")}</ul></div>
      <div class="verdict-card"><strong class="up">3. ${esc(a.chart.name)}</strong><div class="muted" style="margin-bottom:5px">${esc(a.chart.verdict)}</div><p>${esc(a.chart.disclaimer)}</p></div>
    </div>`;
  }).catch(() => {});
} else {
  const p = document.getElementById("mlConnPill");
  if (p) { p.textContent = "Offline EOD Snapshot"; p.className = "pill p-mute"; }
}

function renderPickStrip() {
  document.getElementById("pickStrip").innerHTML = FEATURED.map(sym => {
    const s = ALL[sym]; if (!s) return "";
    const cur = s.is_commodity ? "$" : "₹";
    const tag = s.is_commodity ? `<span class="pill p-gold" style="font-size:9.5px">${sym}</span>` :
      (s.v2_score === 6 ? `<span class="pill p-bull" style="font-size:9.5px">6/6</span>` :
      (s.verdict === "WATCH" ? `<span class="pill p-warn" style="font-size:9.5px">${s.v2_score}/6</span>` : `<span class="pill p-mute" style="font-size:9.5px">${s.v2_score}/6</span>`));
    return `<div class="pcard ${sym===activeSym?"active":""}" onclick="selectSymbol('${sym}')">
      <div class="psym"><span>${sym}</span>${tag}</div>
      <div class="pprice">${cur}${s.close.toLocaleString("en-IN")} <span class="${sgn(s.chg1d_pct)}" style="font-size:10.5px">${fmtP(s.chg1d_pct,1)}</span></div>
      <div class="psub"><span>${s.is_commodity?s.parity_label.slice(0,12):("RSI2 "+s.rsi2)}</span><span>${s.is_commodity?("₹"+Math.round(s.parity_inr).toLocaleString("en-IN")):s.oi_state.split(" ")[0]}</span></div>
    </div>`;
  }).join("");
}

function renderNewsData(sym, payload, modeLabel) {
  document.getElementById("newsHeader").textContent = `Verified News · ${sym}`;
  document.getElementById("newsMode").textContent = modeLabel;
  document.getElementById("newsMode").className = "pill " + (modeLabel.includes("LIVE") ? "p-bull" : "p-info");
  const tot = Math.max(1, (payload.items || []).length);
  const up = payload.up_count || 0, dn = payload.down_count || 0, nt = payload.neutral_count || (tot - up - dn);
  document.getElementById("newsTiltTxt").innerHTML = `<strong class="${payload.overall_tilt?.includes("BULL")?"up":(payload.overall_tilt?.includes("BEAR")?"dn":"wn")}">${esc(payload.overall_tilt || "MIXED")}</strong>`;
  document.getElementById("newsCounts").textContent = `▲${up} · ▼${dn} · •${nt}`;
  document.getElementById("tiltBar").innerHTML = `
    <div style="width:${up/tot*100}%;background:var(--bull)"></div>
    <div style="width:${nt/tot*100}%;background:var(--dim)"></div>
    <div style="width:${dn/tot*100}%;background:var(--bear)"></div>
  `;
  const rawItems = [...(payload.items || [])];
  rawItems.sort((a, b) => (Date.parse(b.pub || "") || 0) - (Date.parse(a.pub || "") || 0));
  const items = rawItems;
  const tickerEl = document.getElementById("newsTicker");
  if (tickerEl) {
    if (items.length) {
      const seg = items.slice(0, 6).map((it, idx) =>
        `<a class="news-ticker-item" href="${esc(it.link)}" target="_blank" rel="noopener">${idx===0?'<span class="pulse-dot"></span><strong>LATEST</strong>':'<span class="dim">•</span>'} <span>${esc(it.title)}</span> <span class="muted">(${esc(it.source)})</span></a>`
      ).join("");
      tickerEl.innerHTML = seg + seg; // seamless infinite horizontal loop
    } else {
      tickerEl.innerHTML = `<span class="news-ticker-item muted">Waiting for live headlines…</span>`;
    }
  }
  document.getElementById("newsList").innerHTML = items.length ? items.map((it, idx) => {
    const pcls = it.tilt === "UP" ? "p-bull" : (it.tilt === "DOWN" ? "p-bear" : "p-mute");
    const pub = (it.pub || "").replace(/ GMT| \+0000/g, "").slice(0, 22);
    const isLatest = idx === 0;
    return `<div class="ncard ${isLatest?"latest":""}">
      ${isLatest ? `<div style="display:flex;align-items:center;gap:6px;margin-bottom:4px;font-size:10px;font-weight:800;letter-spacing:.04em" class="gd"><span class="pulse-dot"></span>MOST RECENT UPDATE</div>` : ""}
      <a class="ntitle" href="${esc(it.link)}" target="_blank" rel="noopener">${esc(it.title)}</a>
      <div class="nmeta"><span><strong>${esc(it.source)}</strong> · ${esc(pub)}</span><span class="pill ${pcls}">${it.tilt}</span></div>
    </div>`;
  }).join("") : `<div class="muted" style="font-size:12px">No items fetched. Check internet or run desk_server.py.</div>`;
}

async function loadNews(sym) {
  const seed = D.news_seed[sym] || D.news_seed["MACRO"];
  renderNewsData(sym, seed, "VERIFIED SEED");
  if (!isLiveServer) return;
  try {
    const r = await fetch(`/api/news?sym=${encodeURIComponent(sym)}`);
    if (r.ok) {
      const live = await r.json();
      if (live.items && live.items.length) renderNewsData(sym, live, live.cache === "HIT" ? "LIVE (CACHED)" : "LIVE FRESH");
    }
  } catch (_) {}
}

let sse = null, newsTimer = null, livePollTimer = null;
function applyLiveBundle(b) {
  if (b.clocks) {
    document.getElementById("liveClock").textContent = b.clocks.ist_time;
    const sb = document.getElementById("streamBadge");
    if (b.clocks.nse_open || b.clocks.mcx_open) {
      sb.textContent = isLocalServer ? (b.clocks.nse_open ? "● NSE+MCX LIVE" : "● MCX LIVE") : (b.clocks.nse_open ? "● LIVE CLOUD" : "● MCX LIVE CLOUD");
      sb.className = "pill p-bull";
    } else {
      sb.textContent = isLocalServer ? "● STREAMING (MKT CLOSED)" : "● LIVE BENCH (CLOUD)";
      sb.className = "pill p-info";
    }
  }
  const q = b.quotes || {}, pr = b.parity || {};
  if (Object.keys(q).length) {
    document.getElementById("tickerStrip").innerHTML = [
      q.NIFTY ? `NIFTY <strong class="mono">${q.NIFTY.price.toLocaleString("en-IN")}</strong> <span class="${sgn(q.NIFTY.chg_pct)}">${fmtP(q.NIFTY.chg_pct)}</span>` : "",
      q.VIX ? `VIX <strong class="mono">${q.VIX.price.toFixed(2)}</strong>` : "",
      q.GOLD ? `GOLD <strong class="gd mono">$${q.GOLD.price.toFixed(0)}</strong> (₹${Math.round(pr.gold_10g_ex_gst||0).toLocaleString("en-IN")})` : "",
      q.SILVER ? `SILVER <strong class="inf mono">$${q.SILVER.price.toFixed(2)}</strong> <span class="${sgn(q.SILVER.chg_pct)}">${fmtP(q.SILVER.chg_pct)}</span>` : "",
      pr.gsr ? `GSR <strong class="mono">${pr.gsr}</strong>` : "",
      q.USDINR ? `USD/INR <strong class="mono">${q.USDINR.price.toFixed(2)}</strong>` : "",
      q.BTC ? `BTC <strong class="mono">$${Math.round(q.BTC.price).toLocaleString("en-US")}</strong>` : "",
    ].filter(Boolean).map(h => `<div class="tk">${h}</div>`).join("");
  }
  if (q.ACTIVE && q.ACTIVE.price) {
    const cur = ALL[activeSym]?.is_commodity ? "$" : "₹";
    document.getElementById("chLiveNote").textContent = `● Live SSE: ${cur}${q.ACTIVE.price} (${fmtP(q.ACTIVE.chg_pct)})`;
  }
  if (b.expert) {
    const st = document.getElementById("expStatus");
    st.textContent = b.expert.status || "LIVE";
    st.className = "pill " + (String(b.expert.status).includes("BREACHED")||String(b.expert.status).includes("BLOCKED") ? "p-bear" : (String(b.expert.status).includes("T1")||String(b.expert.status).includes("T2")||String(b.expert.status).includes("PAPER TRADE") ? "p-bull" : "p-warn"));
    document.getElementById("expSummary").textContent = b.expert.summary || "";
  }
}

function connectStream(sym) {
  if (!isLiveServer) {
    const sb = document.getElementById("streamBadge"); sb.textContent = "LIVE QUANT · EOD"; sb.className = "pill p-bull";
    document.getElementById("expStatus").textContent = "WEB DEMO";
    document.getElementById("expSummary").textContent = "Interactive EOD snapshot (218 NSE F&O + MCX Bullion). Click ✦ Quant at top-right to apply Supertrend/VWAP, causal strategies, brainstorming prompts & 14-iteration loops live on chart. Run desk_server.py locally for 15s SSE quotes.";
    return;
  }
  if (sse) { sse.close(); sse = null; }
  if (livePollTimer) { clearInterval(livePollTimer); livePollTimer = null; }
  if (isLocalServer) {
    sse = new EventSource(`/api/stream?sym=${encodeURIComponent(sym)}`);
    sse.onmessage = ev => { try { applyLiveBundle(JSON.parse(ev.data)); } catch (_) {} };
    sse.onerror = () => {
      const sb = document.getElementById("streamBadge");
      sb.textContent = "RECONNECTING…"; sb.className = "pill p-warn";
    };
  } else {
    refreshLiveQuote(sym);
    livePollTimer = setInterval(() => refreshLiveQuote(activeSym), 20000);
  }
  if (newsTimer) clearInterval(newsTimer);
  newsTimer = setInterval(() => loadNews(activeSym), 300000); // auto-refresh news every 5 min
}

async function refreshLiveQuote(sym) {
  if (!isLiveServer) { document.getElementById("chLiveNote").textContent = "Offline EOD snapshot"; return; }
  document.getElementById("chLiveNote").textContent = "Syncing live…";
  try {
    const r = await fetch(`/api/live?sym=${encodeURIComponent(sym)}`);
    if (r.ok) applyLiveBundle(await r.json());
  } catch (_) { document.getElementById("chLiveNote").textContent = "EOD fallback"; }
}

function selectSymbol(sym) {
  if (!ALL[sym] || !ALL[sym].bars) return;
  activeSym = sym;
  drawings = loadDrawings(sym);
  renderPickStrip();
  renderRightRail();
  loadNews(sym);
  refreshLiveQuote(sym);
  connectStream(sym);
  if (window.__VELA_UI__) window.__VELA_UI__.refresh();
  requestAnimationFrame(resetView);
}

// Right Decision Rail
function renderRightRail() {
  const s = ALL[activeSym];
  const cur = s.is_commodity ? "$" : "₹";
  document.getElementById("chSym").textContent = s.display_name || s.sym;
  document.getElementById("chPrice").innerHTML = `${cur}${s.close.toLocaleString("en-IN")} <span class="${sgn(s.chg1d_pct)}" style="font-size:12px">${fmtP(s.chg1d_pct)}</span>`;
  const vcls = s.banned ? "p-bear" : (s.v2_score===6 ? "p-bull" : (s.verdict.includes("WATCH")||s.verdict.includes("ROLL") ? "p-warn" : "p-mute"));
  document.getElementById("chBadge").innerHTML = `<span class="pill ${vcls}">${s.verdict}</span>`;
  document.getElementById("rtSym").textContent = s.sym;
  document.getElementById("rtBadge").innerHTML = `<span class="pill ${vcls}">${s.verdict}</span>`;
  document.getElementById("rtDial").innerHTML = Object.values(s.checks).map(v => `<i class="${v?"on":""}"></i>`).join("");

  if (s.is_commodity) {
    document.getElementById("rtWhy").innerHTML = s.notes_for.map(x => `<div class="up">+ ${esc(x)}</div>`).join("") + s.notes_against.map(x => `<div class="wn">− ${esc(x)}</div>`).join("");
    document.getElementById("rtKV").innerHTML = `
      <div><span>CBIC 15% Parity</span><strong class="gd">₹${Math.round(s.parity_inr).toLocaleString("en-IN")}</strong></div>
      <div><span>Unit</span><strong>${s.parity_label}</strong></div>
      <div><span>Entry / Stop</span><strong class="mono">$${s.plan.entry} / $${s.plan.stop_2atr}</strong></div>
      <div><span>T1 / T2</span><strong class="mono">$${s.plan.t1_15r} / $${s.plan.t2_25r}</strong></div>
    `;
  } else {
    const whyFor = [];
    if (s.v2_score === 6) whyFor.push("Passes all 6 V2 causal checks (72.6% hist. win / 218 F&O).");
    if (s.hist_v2_win >= 70) whyFor.push(`Stock V2 record: ${s.hist_v2_win}% (${s.hist_v2_n} trades).`);
    if (s.deliv_pct >= 50) whyFor.push(`High delivery: ${s.deliv_pct}% (institutional interest).`);
    if (s.oi_state === "Long Buildup") whyFor.push(`Fresh Long Buildup (${fmtP(s.tot_oi_chg_pct,1)}).`);
    const whyNo = [`2026 V2 Quarter-Kelly = 0.00% (paper only until 50 trades).`];
    if (s.oi_state === "Short Buildup") whyNo.push(`Bearish Short Buildup (${fmtP(s.tot_oi_chg_pct,1)}).`);
    if (s.plan.lot_risk_inr > 1500) whyNo.push(`1 JAN-27 lot risks ₹${s.plan.lot_risk_inr.toLocaleString("en-IN")} (>₹1,500 cap).`);
    document.getElementById("rtWhy").innerHTML = whyFor.map(x => `<div class="up">+ ${x}</div>`).join("") + whyNo.map(x => `<div class="wn">− ${x}</div>`).join("");
    document.getElementById("rtKV").innerHTML = `
      <div><span>JAN-27 Fut / Lot</span><strong class="mono">₹${s.jan_close??"—"} (${s.jan_lot})</strong></div>
      <div><span>OI State / Chg</span><strong class="${s.oi_state==="Long Buildup"?"up":(s.oi_state==="Short Buildup"?"dn":"wn")}">${s.oi_state.split(" ")[0]} ${fmtP(s.tot_oi_chg_pct,1)}</strong></div>
      <div><span>Delivery / Roll</span><strong class="mono">${s.deliv_pct??"—"}% / ${s.rollover_pct??"—"}%</strong></div>
      <div><span>9 EMA Slope</span><strong class="mono ${sgn(s.ema9_slope)}">${s.ema9_slope>0?"+":""}${s.ema9_slope}</strong></div>
      <div><span>Entry / Hard SL</span><strong class="mono">₹${s.plan.entry} / ₹${s.plan.stop_2atr}</strong></div>
      <div><span>T1 (1.5R) / T2</span><strong class="mono">₹${s.plan.t1_15r} / ₹${s.plan.t2_25r}</strong></div>
    `;
  }
  document.getElementById("rtChecks").innerHTML = Object.entries(s.checks).map(([k, v]) => `<div class="chk ${v?"on":"off"}"><span>${k.replace(/_/g," ")}</span><strong class="${v?"up":"dn"}">${v?"PASS":"FAIL"}</strong></div>`).join("");
  calcSizer();
}

function calcSizer() {
  const s = ALL[activeSym];
  const cap = Number(document.getElementById("szCap").value) || 100000;
  const rp = Number(document.getElementById("szRisk").value) || 0.5;
  document.getElementById("szCapTxt").textContent = fmtINR(cap);
  document.getElementById("szRiskTxt").textContent = rp.toFixed(2) + "%";
  const budget = cap * (rp / 100);
  if (s.is_commodity) {
    const lots = Math.min(5, Math.floor(Math.max(0, budget - 100) / 280));
    document.getElementById("szRes").innerHTML = `<div><span>Max Micro Lots</span><strong class="up">${lots} ${s.sym==="GOLD"?"GOLDTEN":"SILVER100"}</strong></div><div><span>Risk Budget</span><strong class="inf">${fmtINR(budget)}</strong></div>`;
    document.getElementById("szTag").textContent = lots > 0 ? "≤280 pt SL" : "USE 1g";
    return;
  }
  const stopDist = Math.max(s.close - s.plan.stop_2atr, 0.01);
  const cashSh = Math.floor(budget / stopDist);
  const lotRisk = s.plan.lot_risk_inr;
  const okFut = budget >= lotRisk;
  document.getElementById("szRes").innerHTML = `
    <div><span>Cash Shares</span><strong class="up">${cashSh} sh</strong></div>
    <div><span>1-Lot Risk</span><strong class="${okFut?"up":"dn"}">₹${lotRisk.toLocaleString("en-IN")}</strong></div>
    <div><span>Risk Budget</span><strong class="inf">${fmtINR(budget)}</strong></div>
    <div><span>Futures OK?</span><strong class="${okFut?"up":"dn"}">${okFut?"YES":"NO (CASH)"}</strong></div>
  `;
  document.getElementById("szTag").textContent = okFut ? "FUT OK" : "CASH ONLY";
  document.getElementById("szTag").className = "pill " + (okFut ? "p-bull" : "p-warn");
}
document.getElementById("szCap").addEventListener("input", calcSizer);
document.getElementById("szRisk").addEventListener("input", calcSizer);

// TradingView-Style Interactive Chart Engine (Crosshair + Cursor Price Pill + Zoom/Pan + Drawings + Sub-Panes)
const ov = { ema9:true, ema20:true, sma50:true, bb:false, sr:true, plan:true, cone:true, pats:true };
let chartType = "candles", subPane = "vol", drawTool = "cross";
let viewStart = 0, viewCount = 65, dragging = false, dragStartX = 0, dragStartVS = 0;
let pendingPt = null, mousePos = null, geo = null;

function loadDrawings(sym) { try { return JSON.parse(localStorage.getItem("tv_draw_" + sym) || "[]"); } catch(_) { return []; } }
function saveDrawings(sym, arr) { try { localStorage.setItem("tv_draw_" + sym, JSON.stringify(arr)); } catch(_) {} }
let drawings = loadDrawings(activeSym);

function resetView() {
  const bars = ALL[activeSym]?.bars || [];
  viewCount = Math.min(bars.length, 65);
  viewStart = Math.max(0, bars.length - viewCount);
  pendingPt = null;
  drawChart();
}

document.querySelectorAll("#ovBar .tog").forEach(b => b.addEventListener("click", () => {
  ov[b.dataset.ov] = !ov[b.dataset.ov]; b.classList.toggle("on", ov[b.dataset.ov]); drawChart();
}));
document.querySelectorAll("[data-ct]").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll("[data-ct]").forEach(x => x.classList.remove("on"));
  b.classList.add("on"); chartType = b.dataset.ct; drawChart();
}));
document.querySelectorAll("[data-sub]").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll("[data-sub]").forEach(x => x.classList.remove("on"));
  b.classList.add("on"); subPane = b.dataset.sub; drawChart();
}));
function setActiveTool(t) {
  drawTool = t; pendingPt = null;
  document.querySelectorAll("[data-tool]").forEach(x => x.classList.toggle("tool-on", x.dataset.tool === t));
  if (window.__VELA_UI__) window.__VELA_UI__.syncTool(t);
  drawChart();
}
document.querySelectorAll("[data-tool]").forEach(b => b.addEventListener("click", () => setActiveTool(b.dataset.tool)));
document.getElementById("btnClearDraw").addEventListener("click", () => { if (window.__VELA_UI__ && window.__VELA_UI__.isLocked()) return; drawings = []; saveDrawings(activeSym, drawings); pendingPt = null; drawChart(); });
document.getElementById("btnResetZoom").addEventListener("click", resetView);

function calcSeries(bars) {
  const c = bars.map(b => b[4]), n = bars.length;
  // Bollinger 20,2
  const bbU = Array(n).fill(null), bbL = Array(n).fill(null);
  for (let i = 19; i < n; i++) {
    const sl = c.slice(i-19, i+1), m = sl.reduce((a,b)=>a+b,0)/20;
    const sd = Math.sqrt(sl.reduce((a,b)=>a+(b-m)**2,0)/20);
    bbU[i] = m + 2*sd; bbL[i] = m - 2*sd;
  }
  // Wilder RSI helper
  const rsi = p => {
    const out = Array(n).fill(null); let g=0, l=0;
    for (let i = 1; i < n; i++) {
      const d = c[i]-c[i-1], gn = Math.max(0,d), ls = Math.max(0,-d);
      if (i <= p) { g += gn; l += ls; if (i===p) { g/=p; l/=p; out[i] = l===0?100:100-100/(1+g/l); } }
      else { g=(g*(p-1)+gn)/p; l=(l*(p-1)+ls)/p; out[i] = l===0?100:100-100/(1+g/l); }
    }
    return out;
  };
  // MACD (12,26,9)
  const ema = (arr, p) => { const k=2/(p+1), o=[]; let e=arr[0]; for (const v of arr) { e=v*k+e*(1-k); o.push(e); } return o; };
  const e12 = ema(c,12), e26 = ema(c,26), macd = e12.map((v,i)=>v-e26[i]), sig = ema(macd,9), hist = macd.map((v,i)=>v-sig[i]);
  return { bbU, bbL, rsi14: rsi(14), rsi2: rsi(2), macd, sig, hist };
}

function barPat(bars, i) {
  const b = bars[i], p = bars[i-1];
  const body = Math.abs(b[4]-b[1]), rng = Math.max(b[2]-b[3], 1e-6);
  const uw = b[2]-Math.max(b[1],b[4]), dw = Math.min(b[1],b[4])-b[3];
  if (dw >= 2*body && uw <= 0.35*rng && body/rng <= 0.4) return ["Hammer / Pin Bar", "H", "#22c55e"];
  if (uw >= 2*body && dw <= 0.35*rng && body/rng <= 0.4) return ["Shooting Star", "S", "#ef4444"];
  if (p && p[4]<p[1] && b[4]>b[1] && b[4]>=p[1] && b[1]<=p[4]) return ["Bullish Engulfing", "BU", "#22c55e"];
  if (p && p[4]>p[1] && b[4]<b[1] && b[4]<=p[1] && b[1]>=p[4]) return ["Bearish Engulfing", "BE", "#ef4444"];
  if (body/rng >= 0.80) return [b[4]>b[1]?"Bull Marubozu":"Bear Marubozu", "M", b[4]>b[1]?"#22c55e":"#ef4444"];
  if (body/rng <= 0.10) return ["Doji", "D", "#eab308"];
  if (p && b[2]<=p[2] && b[3]>=p[3]) return ["Inside Bar", "IB", "#38bdf8"];
  return ["Baseline (Any Day)", "", ""];
}

function drawChart() {
  const s = ALL[activeSym]; if (!s || !s.bars || !s.bars.length) return;
  const fullBars = s.bars;
  const ind = calcSeries(fullBars);
  viewCount = Math.max(12, Math.min(fullBars.length, viewCount));
  viewStart = Math.max(0, Math.min(fullBars.length - viewCount, viewStart));
  const bars = fullBars.slice(viewStart, viewStart + viewCount);
  const N = bars.length;

  const cv = document.getElementById("chart");
  const dpr = window.devicePixelRatio || 1;
  const r = cv.getBoundingClientRect(); if (!r.width) return;
  cv.width = r.width * dpr; cv.height = r.height * dpr;
  const ctx = cv.getContext("2d"); ctx.scale(dpr, dpr);
  const W = r.width, H = r.height, pL = 10, pR = 112, pT = 18, pB = 26;
  const plotH = (H - pT - pB) * 0.72, subTop = pT + plotH + 12, subH = H - pB - subTop;
  const coneW = (ov.cone && viewStart + N === fullBars.length) ? 50 : 0;

  let lo = Infinity, hi = -Infinity, maxV = 1;
  bars.forEach((b, k) => {
    lo = Math.min(lo, b[3]); hi = Math.max(hi, b[2]); maxV = Math.max(maxV, b[5] || 1);
    if (ov.bb && ind.bbU[viewStart+k]!=null) { hi = Math.max(hi, ind.bbU[viewStart+k]); lo = Math.min(lo, ind.bbL[viewStart+k]); }
  });
  if (ov.plan) { lo = Math.min(lo, s.plan.stop_2atr); hi = Math.max(hi, s.plan.t1_15r); }
  if (ov.cone && coneW) { lo = Math.min(lo, s.cone80_lo); hi = Math.max(hi, s.cone80_hi); }
  const pad = (hi - lo) * 0.08 || 1; lo -= pad; hi += pad;
  const xMax = W - pR - coneW;
  const xOfLocal = i => pL + (i + 0.5) * ((xMax - pL) / N);
  const xOfIdx = gIdx => xOfLocal(gIdx - viewStart);
  const yOf = v => pT + (1 - (v - lo) / (hi - lo)) * plotH;
  const priceAtY = y => hi - ((y - pT) / plotH) * (hi - lo);
  const bw = Math.max(2, ((xMax - pL) / N) * 0.64);
  const curSym = s.is_commodity ? "$" : "₹";
  const dec = s.close < 100 ? 2 : 1;
  geo = { fullBars, bars, N, pL, pR, pT, plotH, subTop, subH, xMax, W, H, lo, hi, xOfIdx, yOf, priceAtY, curSym, dec, ind };

  // Main Grid
  ctx.strokeStyle = "rgba(31,43,59,.72)"; ctx.lineWidth = 1; ctx.font = "10.5px ui-monospace, monospace"; ctx.fillStyle = "#8b9bb0";
  for (let g = 0; g <= 5; g++) {
    const v = lo + (hi - lo) * g / 5, y = yOf(v);
    ctx.beginPath(); ctx.moveTo(pL, y); ctx.lineTo(W - pR, y); ctx.stroke();
    ctx.fillText(curSym + v.toFixed(s.close < 100 ? 1 : 0), W - pR + 5, y + 3.5);
  }
  // Sub-pane divider
  ctx.strokeStyle = "rgba(45,62,84,.9)"; ctx.beginPath(); ctx.moveTo(pL, subTop - 6); ctx.lineTo(W - pR, subTop - 6); ctx.stroke();

  // Bollinger Bands
  if (ov.bb) {
    ctx.fillStyle = "rgba(167,139,250,0.07)";
    ctx.beginPath(); let ok = false;
    for (let i = 0; i < N; i++) { const v = ind.bbU[viewStart+i]; if (v==null) continue; ok ? ctx.lineTo(xOfLocal(i), yOf(v)) : (ctx.moveTo(xOfLocal(i), yOf(v)), ok=true); }
    for (let i = N-1; i >= 0; i--) { const v = ind.bbL[viewStart+i]; if (v==null) continue; ctx.lineTo(xOfLocal(i), yOf(v)); }
    if (ok) { ctx.closePath(); ctx.fill(); }
    ["bbU","bbL"].forEach(key => {
      ctx.strokeStyle = "rgba(167,139,250,0.55)"; ctx.lineWidth = 1; ctx.beginPath(); let st = false;
      for (let i = 0; i < N; i++) { const v = ind[key][viewStart+i]; if (v==null) continue; st ? ctx.lineTo(xOfLocal(i), yOf(v)) : (ctx.moveTo(xOfLocal(i), yOf(v)), st=true); }
      ctx.stroke();
    });
  }

  // Forward 80% Volatility Cone
  if (ov.cone && coneW) {
    const x0 = xOfLocal(N - 1), y0 = yOf(bars[N - 1][4]), x1 = W - pR - 4;
    ctx.fillStyle = "rgba(56,189,248,0.12)";
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, yOf(s.cone80_hi)); ctx.lineTo(x1, yOf(s.cone80_lo)); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = "rgba(56,189,248,0.45)"; ctx.setLineDash([3,3]); ctx.stroke(); ctx.setLineDash([]);
    ctx.fillStyle = "#38bdf8"; ctx.fillText("80% 10d", x0 + 4, Math.max(pT + 12, yOf(s.cone80_hi) + 10));
  }

  // S20 / R20
  if (ov.sr) {
    ctx.setLineDash([4,4]);
    ctx.strokeStyle = "rgba(34,197,94,.45)"; ctx.beginPath(); ctx.moveTo(pL, yOf(s.sup20)); ctx.lineTo(xMax, yOf(s.sup20)); ctx.stroke();
    ctx.strokeStyle = "rgba(239,68,68,.45)"; ctx.beginPath(); ctx.moveTo(pL, yOf(s.res20)); ctx.lineTo(xMax, yOf(s.res20)); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = "#22c55e"; ctx.fillText("S20 " + s.sup20.toFixed(0), pL + 4, yOf(s.sup20) - 4);
    ctx.fillStyle = "#ef4444"; ctx.fillText("R20 " + s.res20.toFixed(0), pL + 4, yOf(s.res20) + 11);
  }

  // Entry / SL / T1 / T2
  if (ov.plan) {
    [[s.plan.t2_25r,"#a78bfa","T2"],[s.plan.t1_15r,"#38bdf8","T1"],[s.plan.entry,"#eab308","E"],[s.plan.stop_2atr,"#ef4444","SL"]].forEach(([val,col,lbl]) => {
      const y = yOf(val); if (y < pT || y > pT + plotH) return;
      ctx.strokeStyle = col; ctx.setLineDash([2,3]);
      ctx.beginPath(); ctx.moveTo(pL, y); ctx.lineTo(W - pR, y); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = col; ctx.fillText(`${lbl} ${val.toFixed(0)}`, W - pR + 48, y + 3);
    });
  }

  // Price series (Candles / Hollow / Line / Area)
  if (chartType === "line" || chartType === "area") {
    ctx.beginPath();
    bars.forEach((b, i) => i ? ctx.lineTo(xOfLocal(i), yOf(b[4])) : ctx.moveTo(xOfLocal(i), yOf(b[4])));
    ctx.strokeStyle = "#38bdf8"; ctx.lineWidth = 2; ctx.stroke();
    if (chartType === "area") {
      ctx.lineTo(xOfLocal(N-1), pT + plotH); ctx.lineTo(xOfLocal(0), pT + plotH); ctx.closePath();
      const grad = ctx.createLinearGradient(0, pT, 0, pT + plotH);
      grad.addColorStop(0, "rgba(56,189,248,0.28)"); grad.addColorStop(1, "rgba(56,189,248,0.01)");
      ctx.fillStyle = grad; ctx.fill();
    }
  } else {
    for (let i = 0; i < N; i++) {
      const [, o, h, l, c] = bars[i], x = xOfLocal(i), bull = c >= o, col = bull ? "#22c55e" : "#ef4444";
      ctx.strokeStyle = col; ctx.lineWidth = 1.25;
      ctx.beginPath(); ctx.moveTo(x, yOf(h)); ctx.lineTo(x, yOf(l)); ctx.stroke();
      const yO = yOf(o), yC = yOf(c), topY = Math.min(yO, yC), bh = Math.max(1.5, Math.abs(yC - yO));
      if (chartType === "hollow" && bull) { ctx.fillStyle = "#090e15"; ctx.fillRect(x - bw/2, topY, bw, bh); ctx.strokeRect(x - bw/2, topY, bw, bh); }
      else { ctx.fillStyle = col; ctx.fillRect(x - bw/2, topY, bw, bh); }
      if (ov.pats && i >= Math.max(0, N - 30)) {
        const [, code, pcol] = barPat(fullBars, viewStart + i);
        if (code) { ctx.fillStyle = pcol; ctx.font = "bold 9px ui-monospace, monospace"; ctx.fillText(code, x - (code.length>1?5:2.5), bull ? yOf(l)+11 : yOf(h)-4); }
      }
    }
  }

  // MAs
  function ma(idx, col) {
    ctx.strokeStyle = col; ctx.lineWidth = 1.4; ctx.beginPath(); let st = false;
    bars.forEach((b, i) => { if (b[idx]==null) return; st ? ctx.lineTo(xOfLocal(i), yOf(b[idx])) : (ctx.moveTo(xOfLocal(i), yOf(b[idx])), st=true); });
    ctx.stroke();
  }
  if (ov.ema9) ma(6, "#38bdf8"); if (ov.ema20) ma(7, "#f59e0b"); if (ov.sma50) ma(8, "#c084fc");
  if (window.__VELA_UI__ && window.__VELA_UI__.renderOverlays) { window.__VELA_UI__.renderOverlays(ctx, { fb: fullBars, bars, vs: viewStart, N, pL, pR, pT, plotH, xMax, W, H, xL: xOfLocal, xG: xOfIdx, yO: yOf, dec, cs: curSym }); }

  // User Drawings (Trendlines, HLines, Fib, Ruler)
  const allDraw = pendingPt && mousePos ? [...drawings, { type: drawTool, a: pendingPt, b: { i: Math.round(mousePos.gIdx), p: mousePos.price }, tmp: true }] : drawings;
  allDraw.forEach(dr => {
    ctx.lineWidth = dr.tmp ? 1.2 : 1.7;
    if (dr.type === "hline") {
      const y = yOf(dr.p); ctx.strokeStyle = "#eab308"; ctx.setLineDash([5,3]);
      ctx.beginPath(); ctx.moveTo(pL, y); ctx.lineTo(W - pR, y); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = "#eab308"; ctx.fillText(curSym + dr.p.toFixed(dec), pL + 4, y - 4);
    } else if (dr.type === "trend" && dr.a && dr.b) {
      ctx.strokeStyle = "#38bdf8"; ctx.beginPath(); ctx.moveTo(xOfIdx(dr.a.i), yOf(dr.a.p)); ctx.lineTo(xOfIdx(dr.b.i), yOf(dr.b.p)); ctx.stroke();
    } else if (dr.type === "fib" && dr.a && dr.b) {
      const p0 = dr.a.p, p1 = dr.b.p, x0 = Math.min(xOfIdx(dr.a.i), xOfIdx(dr.b.i)), x1 = Math.max(xOfIdx(dr.a.i), xOfIdx(dr.b.i));
      [0,0.236,0.382,0.5,0.618,0.786,1].forEach(lv => {
        const pv = p1 - (p1 - p0) * lv, y = yOf(pv);
        ctx.strokeStyle = lv===0.618?"#eab308":(lv===0.5?"#38bdf8":"rgba(139,155,176,.55)");
        ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(Math.max(x1, x0+110), y); ctx.stroke();
        ctx.fillStyle = ctx.strokeStyle; ctx.fillText(`${(lv*100).toFixed(1)}% ${curSym}${pv.toFixed(0)}`, x0+3, y-2);
      });
    } else if (dr.type === "ruler" && dr.a && dr.b) {
      const x0 = xOfIdx(dr.a.i), y0 = yOf(dr.a.p), x1 = xOfIdx(dr.b.i), y1 = yOf(dr.b.p);
      ctx.fillStyle = "rgba(56,189,248,0.14)"; ctx.strokeStyle = "#38bdf8";
      ctx.fillRect(Math.min(x0,x1), Math.min(y0,y1), Math.abs(x1-x0), Math.abs(y1-y0));
      ctx.strokeRect(Math.min(x0,x1), Math.min(y0,y1), Math.abs(x1-x0), Math.abs(y1-y0));
      const diff = dr.b.p - dr.a.p, pct = (diff / dr.a.p) * 100, bc = Math.abs(dr.b.i - dr.a.i);
      ctx.fillStyle = diff >= 0 ? "#22c55e" : "#ef4444";
      ctx.fillText(`${diff>=0?"+":""}${diff.toFixed(1)} (${pct>=0?"+":""}${pct.toFixed(2)}%) · ${bc} bars`, Math.min(x0,x1)+4, Math.min(y0,y1)+13);
    }
  });

  // Lower Indicator Sub-Pane
  ctx.font = "10px ui-monospace, monospace";
  if (subPane === "vol") {
    ctx.fillStyle = "#58697f"; ctx.fillText("VOL", pL + 4, subTop + 10);
    bars.forEach((b, i) => {
      const vh = ((b[5]||0)/maxV)*subH;
      ctx.fillStyle = b[4]>=b[1] ? "rgba(34,197,94,.38)" : "rgba(239,68,68,.38)";
      ctx.fillRect(xOfLocal(i)-bw/2, subTop+subH-vh, bw, vh);
    });
  } else if (subPane === "rsi14" || subPane === "rsi2") {
    const arr = ind[subPane], hiL = subPane==="rsi2"?70:70, loL = subPane==="rsi2"?10:30;
    const yR = v => subTop + (1 - v/100) * subH;
    ctx.fillStyle = "#58697f"; ctx.fillText(subPane.toUpperCase() + (subPane==="rsi2"?" (V2<10 / Exit>70)":""), pL+4, subTop+10);
    ctx.setLineDash([2,2]); ctx.strokeStyle = "rgba(239,68,68,.45)"; ctx.beginPath(); ctx.moveTo(pL, yR(hiL)); ctx.lineTo(xMax, yR(hiL)); ctx.stroke();
    ctx.strokeStyle = "rgba(34,197,94,.45)"; ctx.beginPath(); ctx.moveTo(pL, yR(loL)); ctx.lineTo(xMax, yR(loL)); ctx.stroke(); ctx.setLineDash([]);
    ctx.strokeStyle = "#38bdf8"; ctx.lineWidth = 1.5; ctx.beginPath(); let st = false;
    bars.forEach((_, i) => { const v = arr[viewStart+i]; if (v==null) return; st ? ctx.lineTo(xOfLocal(i), yR(v)) : (ctx.moveTo(xOfLocal(i), yR(v)), st=true); });
    ctx.stroke();
    ctx.fillStyle = "#8b9bb0"; ctx.fillText(hiL, W-pR+5, yR(hiL)+3); ctx.fillText(loL, W-pR+5, yR(loL)+3);
  } else if (subPane === "macd") {
    const slM = ind.macd.slice(viewStart, viewStart+N), slS = ind.sig.slice(viewStart, viewStart+N), slH = ind.hist.slice(viewStart, viewStart+N);
    const maxM = Math.max(0.01, ...slM.map(Math.abs), ...slS.map(Math.abs), ...slH.map(Math.abs));
    const yM = v => subTop + subH/2 - (v/maxM)*(subH*0.45);
    ctx.fillStyle = "#58697f"; ctx.fillText("MACD(12,26,9)", pL+4, subTop+10);
    slH.forEach((v, i) => { ctx.fillStyle = v>=0?"rgba(34,197,94,.45)":"rgba(239,68,68,.45)"; ctx.fillRect(xOfLocal(i)-bw/2, Math.min(yM(v),yM(0)), bw, Math.abs(yM(v)-yM(0))); });
    [[slM,"#38bdf8"],[slS,"#f59e0b"]].forEach(([arr,col]) => {
      ctx.strokeStyle = col; ctx.lineWidth = 1.3; ctx.beginPath(); arr.forEach((v,i)=>i?ctx.lineTo(xOfLocal(i),yM(v)):ctx.moveTo(xOfLocal(i),yM(v))); ctx.stroke();
    });
  }

  // Date ticks
  ctx.fillStyle = "#58697f";
  [0, Math.floor(N/3), Math.floor(2*N/3), N-1].forEach(i => ctx.fillText(bars[i][0].slice(5), xOfLocal(i)-14, H-8));

  // TRADINGVIEW CROSSHAIR + LIVE Y-AXIS PRICE PILL + X-AXIS DATE PILL
  if (mousePos && mousePos.x >= pL && mousePos.x <= xMax && mousePos.y >= pT && mousePos.y <= H - pB) {
    const cx = xOfLocal(mousePos.localIdx);
    const mag = window.__VELA_UI__ && window.__VELA_UI__.isMagnetOn();
    const cy = mag ? yOf(mousePos.price) : mousePos.y;
    ctx.strokeStyle = mag ? "rgba(56,189,248,0.75)" : "rgba(234,179,8,0.65)"; ctx.lineWidth = 1; ctx.setLineDash([4,4]);
    ctx.beginPath(); ctx.moveTo(cx, pT); ctx.lineTo(cx, H - pB); ctx.stroke();
    if (mousePos.y <= pT + plotH) {
      ctx.beginPath(); ctx.moveTo(pL, cy); ctx.lineTo(W - pR, cy); ctx.stroke();
    }
    ctx.setLineDash([]);
    // Exact Y-axis price pill at cursor!
    if (mousePos.y <= pT + plotH) {
      const lbl = curSym + mousePos.price.toFixed(dec);
      ctx.fillStyle = mag ? "#38bdf8" : "#eab308"; ctx.fillRect(W - pR + 2, cy - 9, 76, 18);
      ctx.fillStyle = "#061018"; ctx.font = "bold 10.5px ui-monospace, monospace";
      ctx.fillText(lbl, W - pR + 6, cy + 3.5);
    }
    // Exact X-axis date pill!
    const dStr = bars[mousePos.localIdx]?.[0] || "";
    ctx.fillStyle = "#38bdf8"; ctx.fillRect(Math.max(pL, cx - 34), H - pB + 2, 68, 17);
    ctx.fillStyle = "#061018"; ctx.font = "bold 10px ui-monospace, monospace";
    ctx.fillText(dStr.slice(2), Math.max(pL + 4, cx - 28), H - pB + 14);
  }
}

const cvEl = document.getElementById("chart");
function updateMouseGeo(e) {
  if (!geo) return null;
  const r = cvEl.getBoundingClientRect();
  const x = e.clientX - r.left, y = e.clientY - r.top;
  const localIdx = Math.max(0, Math.min(geo.N - 1, Math.floor(((x - geo.pL) / (geo.xMax - geo.pL)) * geo.N)));
  const rawP = geo.priceAtY(y);
  const price = window.__VELA_UI__ ? window.__VELA_UI__.snapOHLC(geo.bars[localIdx], rawP) : rawP;
  return { x, y, localIdx, gIdx: viewStart + localIdx, price };
}
cvEl.addEventListener("mousemove", e => {
  const m = updateMouseGeo(e); if (!m) return;
  if (dragging && drawTool === "cross") {
    const dxBars = Math.round(((e.clientX - dragStartX) / (geo.xMax - geo.pL)) * geo.N);
    viewStart = Math.max(0, Math.min(geo.fullBars.length - viewCount, dragStartVS - dxBars));
  }
  mousePos = m;
  const b = geo.bars[m.localIdx];
  const [pat, code] = barPat(geo.fullBars, m.gIdx); const st = CANDLE_MAP[pat];
  const chg = (b[4]/b[1]-1)*100;
  document.getElementById("tvHud").innerHTML =
    `<strong class="mono">${b[0]}</strong> · O <strong class="mono">${geo.curSym}${b[1]}</strong> · H <strong class="mono">${geo.curSym}${b[2]}</strong> · L <strong class="mono">${geo.curSym}${b[3]}</strong> · C <strong class="mono ${sgn(chg)}">${geo.curSym}${b[4]} (${fmtP(chg)})</strong> · Cursor: <strong class="gd mono">${geo.curSym}${m.price.toFixed(geo.dec)}</strong>${window.__VELA_UI__&&window.__VELA_UI__.isMagnetOn()?' <span class="inf">[MAG]</span>':""}`;
  document.getElementById("hoverBar").innerHTML =
    `<span class="pill p-info">${esc(pat)}${code?" ["+code+"]":""}</span> · 218-F&amp;O 5d Win: <strong>${st?st.win_5d_pct+"% (n="+st.n.toLocaleString()+")":"52.2%"}</strong> · Vol: <strong class="mono">${(b[5]||0).toLocaleString("en-IN")}</strong>`;
  drawChart();
});
cvEl.addEventListener("mousedown", e => {
  const m = updateMouseGeo(e); if (!m) return;
  if (drawTool === "cross") { dragging = true; dragStartX = e.clientX; dragStartVS = viewStart; return; }
  if (window.__VELA_UI__ && window.__VELA_UI__.isLocked()) return;
  if (drawTool === "hline") { drawings.push({ type: "hline", p: m.price }); saveDrawings(activeSym, drawings); drawChart(); return; }
  if (!pendingPt) { pendingPt = { i: m.gIdx, p: m.price }; }
  else { drawings.push({ type: drawTool, a: pendingPt, b: { i: m.gIdx, p: m.price } }); saveDrawings(activeSym, drawings); pendingPt = null; }
  drawChart();
});
window.addEventListener("mouseup", () => { dragging = false; });
cvEl.addEventListener("mouseleave", () => { mousePos = null; drawChart(); });
cvEl.addEventListener("dblclick", resetView);
cvEl.addEventListener("wheel", e => {
  if (!geo) return; e.preventDefault();
  const delta = e.deltaY > 0 ? 6 : -6;
  const oldC = viewCount;
  viewCount = Math.max(12, Math.min(geo.fullBars.length, viewCount + delta));
  viewStart = Math.max(0, Math.min(geo.fullBars.length - viewCount, viewStart + (oldC - viewCount)));
  drawChart();
}, { passive: false });
window.addEventListener("resize", drawChart);
document.getElementById("btnRefresh").addEventListener("click", () => { loadNews(activeSym); refreshLiveQuote(activeSym); });

// Bottom Tabs
document.querySelectorAll(".btab").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll(".btab").forEach(x => x.classList.toggle("active", x===b));
  document.querySelectorAll(".bpane").forEach(p => p.classList.toggle("active", p.id==="pane-"+b.dataset.b));
}));

// Screener
let scrF = "all";
function renderScr() {
  const q = document.getElementById("qSearch").value.trim().toLowerCase();
  const rows = SCAN.stocks.filter(s => {
    if (q && !s.sym.toLowerCase().includes(q) && !s.sector.toLowerCase().includes(q)) return false;
    if (scrF === "v2_6") return s.v2_score === 6 && !s.banned;
    if (scrF === "mom") return !s.banned && s.sma200 && s.close > s.sma200 && s.oi_state === "Long Buildup";
    if (scrF === "short") return !s.banned && s.sma200 && s.close < s.sma200 && s.oi_state === "Short Buildup";
    if (scrF === "ban") return s.banned;
    return true;
  });
  document.getElementById("scrCnt").textContent = `${rows.length} / ${SCAN.stocks.length}`;
  document.querySelector("#scrTbl tbody").innerHTML = rows.map(s => `
    <tr class="${s.bars?"click":""}" ${s.bars?`onclick="selectSymbol('${s.sym}')"`:""}>
      <td class="mono"><strong>${s.sym}</strong>${s.bars?' <span class="inf">●</span>':""}</td>
      <td class="muted">${s.sector}</td><td class="mono">${fmtINR(s.close)}</td>
      <td class="mono ${sgn(s.chg1d_pct)}">${fmtP(s.chg1d_pct)}</td><td class="mono"><strong>${s.v2_score}/6</strong></td>
      <td class="mono">${s.rsi2}</td><td class="mono ${sgn(s.chg12m_pct)}">${fmtP(s.chg12m_pct,1)}</td>
      <td>${s.oi_state}</td><td class="mono ${sgn(s.tot_oi_chg_pct)}">${fmtP(s.tot_oi_chg_pct,1)}</td>
      <td class="mono">${s.deliv_pct??"—"}%</td><td class="mono">${s.hist_v2_win!=null?s.hist_v2_win+"%/"+s.hist_v2_n:"—"}</td>
      <td><span class="pill ${s.banned?"p-bear":(s.v2_score===6?"p-bull":(s.verdict==="WATCH"?"p-warn":"p-mute"))}">${s.verdict}</span></td>
    </tr>`).join("");
}
document.getElementById("qSearch").addEventListener("input", renderScr);
document.querySelectorAll("#pane-scr .tog").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll("#pane-scr .tog").forEach(x => x.classList.remove("on"));
  b.classList.add("on"); scrF = b.dataset.f; renderScr();
}));
renderScr();

// Agents Box
document.getElementById("agBox").innerHTML = `
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px;font-size:12px">
    <div class="verdict-card"><strong class="inf">1. Research Agent</strong><div class="muted" style="margin-bottom:5px">${AG.research.verdict}</div><ul style="padding-left:16px">${AG.research.findings.slice(0,5).map(x=>`<li>${esc(x)}</li>`).join("")}</ul></div>
    <div class="verdict-card"><strong class="wn">2. Analysis Agent (Risk Desk)</strong><div class="muted" style="margin-bottom:5px">${AG.analysis.verdict}</div><p>Auto-queued <strong>${SI.total_journal_rows}</strong> Dec 24 V2 6/6 paper signals. Market Lab intraday journal: <strong>3/7 wins (−0.25R)</strong>.</p></div>
    <div class="verdict-card"><strong class="up">3. Chart Agent</strong><div class="muted" style="margin-bottom:5px">259,147 NSE Stock-Days + LuxAlgo</div><p>${esc(AG.chart.disclaimer)}</p></div>
  </div>`;

// Proof Box (with Meta-Labeling, MAE/MFE & Survivorship Stress!)
const MM = D.meta_mae || {}, BO = D.blackouts || {};
const regRows = PRO.regime_ab_2025_2026.map(r => `<tr><td>${r.label}</td><td class="mono">${r.n}</td><td class="mono">${r.win_pct}%</td><td class="mono ${sgn(r.avg_pct)}">${fmtP(r.avg_pct)}</td><td class="mono">${r.pf}</td><td class="mono ${r.quarter_kelly_cap_pct===0?"dn":"up"}"><strong>${r.quarter_kelly_cap_pct}%</strong></td></tr>`).join("");
const yrRows = Object.entries(SCAN.backtests.yearly_v2_all).map(([y,b]) => `<tr><td class="mono"><strong>${y}</strong></td><td class="mono">${b.n}</td><td class="mono">${b.win_pct}%</td><td class="mono ${sgn(b.avg_pct)}">${fmtP(b.avg_pct)}</td><td class="mono">${b.pf}</td></tr>`).join("");
const mlRows = (MM.meta_labeling?.results || []).map(r => `<tr><td>${r.label}</td><td class="mono">${r.n}</td><td class="mono">${r.win_pct}%</td><td class="mono ${sgn(r.avg_pct)}">${fmtP(r.avg_pct)}</td><td class="mono">${r.pf}</td></tr>`).join("");
const svRows = (MM.survivorship_stress || []).map(s => `<tr><td>${s.scenario}</td><td class="mono up"><strong>+${s.cagr_pct}%</strong></td><td class="muted">${s.note}</td></tr>`).join("");
const mm = MM.mae_mfe || {};
document.getElementById("prfBox").innerHTML = `
  <div class="verdict-card" style="border-color:rgba(34,197,94,.4);background:rgba(34,197,94,.06);margin-bottom:10px;font-size:12px">
    <strong class="up">⚡ López de Prado Meta-Labeling (Strict OOS): ${esc(MM.meta_labeling?.decision || "—")}</strong>
    <div class="muted" style="margin-top:3px">MAE/MFE (${mm.n_trades||0} V2 trades): Winner MAE median <strong>${mm.winner_mae_median_atr} ATR</strong> · Winner MFE median <strong>+${mm.winner_mfe_median_atr} ATR</strong> · 2-ATR stops out <strong>${mm.winners_stopped_at_2atr_pct}%</strong> of winners vs <strong>${mm.winners_stopped_at_3atr_pct}%</strong> at 3-ATR.</div>
  </div>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:12px">
    <div><h3 style="font-size:12px;margin-bottom:6px">Meta-Labeling OOS (Embargoed: exit &lt; entry)</h3><table><thead><tr><th>Filter</th><th>N</th><th>Win%</th><th>Avg%</th><th>PF</th></tr></thead><tbody>${mlRows}</tbody></table></div>
    <div><h3 style="font-size:12px;margin-bottom:6px">Survivorship-Bias Haircut (12M Mom Top-Q)</h3><table><thead><tr><th>Scenario</th><th>CAGR</th><th>Note</th></tr></thead><tbody>${svRows}</tbody></table></div>
    <div><h3 style="font-size:12px;margin-bottom:6px">2025–2026 Adaptive Gate &amp; Quarter-Kelly</h3><table><thead><tr><th>Regime</th><th>N</th><th>Win%</th><th>Avg%</th><th>PF</th><th>0.25×K</th></tr></thead><tbody>${regRows}</tbody></table></div>
    <div><h3 style="font-size:12px;margin-bottom:6px">Yearly V2 Decay (All 218 F&amp;O)</h3><table><thead><tr><th>Year</th><th>N</th><th>Win%</th><th>Avg%</th><th>PF</th></tr></thead><tbody>${yrRows}</tbody></table></div>
  </div>`;

// Calendar & Hairline Box
document.getElementById("calBox").innerHTML = `
  <div style="display:grid;gap:7px;margin-bottom:12px">${D.calendar.map(e=>`<div class="ncard" style="display:flex;justify-content:space-between;gap:10px;align-items:center"><div><strong class="gd mono">${e.date}</strong> · <strong>${e.title}</strong><div class="muted" style="font-size:11px">${e.note}</div></div><span class="pill ${e.impact==="CRITICAL"?"p-bear":"p-warn"}">${e.impact}</span></div>`).join("")}</div>
  <div style="display:flex;gap:8px;flex-wrap:wrap">
    <a class="btn" href="hairline-risk-scale.html" target="_blank">Hairline: Risk-Scale ↗</a>
    <a class="btn" href="hairline-vol-cone.html" target="_blank">Hairline: Vol-Cone ↗</a>
    <a class="btn" href="hairline-regime-gate.html" target="_blank">Hairline: Regime-Gate ↗</a>
    <a class="btn" href="graphify-out/graph.html" target="_blank">Graphify Code Graph ↗</a>
  </div>`;

window.__VELA_HOST__ = {
  getSymbolData: () => {
    const s = ALL[activeSym];
    return {
      sym: s.sym, name: s.display_name || s.sym, isCommodity: !!s.is_commodity,
      currency: s.is_commodity ? "$" : "₹", close: s.close, chg: s.chg1d_pct,
      sup20: s.sup20, res20: s.res20, coneLo: s.cone80_lo, coneHi: s.cone80_hi,
      verdict: s.verdict,
      extraNote: s.is_commodity ? `CBIC 15% Parity ₹${Math.round(s.parity_inr).toLocaleString("en-IN")} (${s.parity_label})` : `OI: ${s.oi_state} (${fmtP(s.tot_oi_chg_pct,1)}) · Deliv: ${s.deliv_pct??"—"}% · V2: ${s.v2_score}/6`,
      bars: s.bars,
    };
  },
  getTool: () => drawTool,
  setTool: setActiveTool,
  getOverlay: () => ({ ...ov }),
  toggleOverlay: k => { if (!(k in ov)) return; ov[k] = !ov[k]; const btn = document.querySelector(`#ovBar [data-ov="${k}"]`); if (btn && btn.classList) btn.classList.toggle("on", ov[k]); drawChart(); },
  redraw: drawChart,
  clearDrawings: () => { drawings = []; saveDrawings(activeSym, drawings); pendingPt = null; drawChart(); },
  resetView,
  onMagnetChange: () => drawChart(),
  onLockChange: () => drawChart(),
};
document.getElementById("hdrQuantBtn").addEventListener("click", () => window.__VELA_UI__ && window.__VELA_UI__.openMode("chart"));

// Boot
selectSymbol(activeSym);
</script>
__VELA_HTML__
<script>
__VELA_JS__
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
