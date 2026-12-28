#!/usr/bin/env python3
"""Build dedicated MCX & Global Commodity Pro Terminal (`commodity_desk.html`).

Zero TDZ bugs. TradingView-style interactive chart. Smooth horizontal news marquee with
highlighted latest update. Full MCX Trade Scorecard (9 EMA, CBIC 15% parity, lot multipliers,
Groww charges, session clocks, tender alerts, BCOM/GSCI Jan 8-14 rebalancing).
"""
from __future__ import annotations

import json
import math
import pathlib

from vela_quant_ui import VELA_CSS, VELA_HTML, VELA_JS

ROOT = pathlib.Path(__file__).resolve().parent
LIVE = ROOT / "data" / "live"
OUT = ROOT / "commodity_desk.html"
TROY_OZ_G = 31.1034768

BULL = {"surge", "rally", "jump", "gain", "buy", "record", "inflow", "rebound", "boost", "rise", "strong", "deficit", "bid"}
BEAR = {"fall", "drop", "plunge", "slump", "sell", "cut", "outflow", "weak", "crash", "glut", "hike", "pressure", "decline", "warn"}

SPECS = {
    "GOLD": {"name": "GOLD (COMEX / MCX)", "mcx_big": "GOLD (100g, ₹100/pt)", "mcx_mini": "GOLDTEN (10g, ₹1/pt)", "micro": "GOLDPETAL (1g, ₹1/pt)", "mult": 1, "unit": "USD/oz", "tender": "Mon Dec 28, 2026 FINAL safe day for GOLDTEN/GOLDPETAL Dec 2026 → roll Feb 5, 2027", "driver": "Central banks (>321t Q3), BCOM/GSCI Jan 8–14 inflows ($3.3B–$5B), US 10Y 5.03%."},
    "SILVER": {"name": "SILVER (COMEX / MCX)", "mcx_big": "SILVER (30kg, ₹30/pt)", "mcx_mini": "SILVERM (5kg, ₹5/pt)", "micro": "SILVER100 (100g, ₹1/pt)", "mult": 1, "unit": "USD/oz", "tender": "Check Feb/Mar 2027 expiry roll ahead of tender week.", "driver": "GSR 85.96 elevated; structural solar/industrial deficit + BCOM Jan buying."},
    "CRUDEOIL": {"name": "WTI CRUDE (MCX Proxy)", "mcx_big": "CRUDEOIL (100 bbl, ₹100/pt)", "mcx_mini": "CRUDEOILM (10 bbl, ₹10/pt)", "micro": "CRUDEOILM (₹10/pt)", "mult": 10, "unit": "USD/bbl", "tender": "Monthly expiry — avoid last 3 sessions; watch EIA Wed inventory.", "driver": "Brent $90.80 vs WTI $80.93 spread ($9.87); BCOM raises Brent vs WTI cut."},
    "NATURALGAS": {"name": "NATURAL GAS (Henry Hub)", "mcx_big": "NATURALGAS (₹1,250/pt)", "mcx_mini": "NATGASMINI (₹250/pt)", "micro": "NATGASMINI (₹250/pt)", "mult": 250, "unit": "USD/MMBtu", "tender": "Extreme gap risk — watch Thu US EIA storage report.", "driver": "Winter US weather forecasts & LNG export flows drive 5–12% daily swings."},
    "COPPER": {"name": "COPPER (COMEX / MCX)", "mcx_big": "COPPER (2.5 MT, ₹2,500/pt)", "mcx_mini": "No mini contract", "micro": "No mini (high margin!)", "mult": 2500, "unit": "USD/lb", "tender": "Skip on ₹1L capital — 1 pt = ₹2,500 (>₹1,500 cap!).", "driver": "China PMI, grid/EV demand, LME inventories, BCOM Jan rebalance."},
    "DXY": {"name": "US DOLLAR INDEX (Macro)", "mcx_big": "Inverse Gold/Silver driver", "mcx_mini": "Watch 105.5 / 107.0", "micro": "Macro Gauge Only", "mult": 0, "unit": "Index", "tender": "Macro reference — not tradable on MCX.", "driver": "DXY down helps bullion; US 10Y 5.03% limits upside."},
}


def tilt(title: str) -> str:
    t = title.lower()
    b, s = sum(w in t for w in BULL), sum(w in t for w in BEAR)
    return "UP" if b > s else ("DOWN" if s > b else "NEUTRAL")


def main() -> None:
    bars_all = json.loads((LIVE / "commodity_bars.json").read_text(encoding="utf-8"))
    quotes = json.loads((LIVE / "commodity_quotes.json").read_text(encoding="utf-8"))
    news_raw = json.loads((LIVE / "commodity_news.json").read_text(encoding="utf-8"))

    fx = quotes["USDINR"]["price"]
    xau = quotes["GOLD"]["price"]
    xag = quotes["SILVER"]["price"]
    gold_10g = round((xau / TROY_OZ_G) * 10 * fx * 1.15, 2)
    silver_1kg = round((xag / TROY_OZ_G) * 1000 * fx * 1.15, 2)
    gsr = round(xau / xag, 2) if xag > 0 else 0.0

    items = {}
    for sym, meta in SPECS.items():
        bars = bars_all[sym]
        q = quotes[sym]
        c = bars[-1][4]
        e9 = bars[-1][6]
        e9_sl = round(e9 - bars[-4][6], 3)
        atr = sum(b[2] - b[3] for b in bars[-14:]) / 14.0
        sl = round(c - 1.5 * atr, 3)
        r = max(c - sl, 1e-6)
        lo20 = min(b[3] for b in bars[-20:])
        hi20 = max(b[2] for b in bars[-20:])
        # Rough volatility cone (80% 10d)
        rets = [(bars[i][4] / bars[i - 1][4] - 1) for i in range(1, len(bars))]
        sd = (sum(x * x for x in rets) / max(len(rets), 1)) ** 0.5
        cone_lo = round(c * (1 - 1.28 * sd * math.sqrt(10)), 3)
        cone_hi = round(c * (1 + 1.28 * sd * math.sqrt(10)), 3)
        # MCX INR proxy price
        if sym == "GOLD":
            inr_txt = f"₹{gold_10g:,.0f}/10g (1g: ₹{gold_10g/10:,.0f})"
        elif sym == "SILVER":
            inr_txt = f"₹{silver_1kg:,.0f}/1kg (100g: ₹{silver_1kg/10:,.0f})"
        elif sym == "CRUDEOIL":
            inr_txt = f"₹{c*fx:,.0f}/bbl (Brent ${quotes['BRENT']['price']:.2f})"
        elif sym == "NATURALGAS":
            inr_txt = f"₹{c*fx:,.1f}/MMBtu"
        elif sym == "COPPER":
            inr_txt = f"₹{c*2.20462*fx:,.1f}/kg"
        else:
            inr_txt = f"USD/INR ₹{fx:.2f} · US10Y {quotes['US10Y']['price']:.2f}%"

        # Scorecard (honest conservative deductions per mcx-trade-scorecard!)
        above9 = c >= e9
        rising9 = e9_sl > 0
        dxy_down = quotes["DXY"]["chg_pct"] <= 0
        base_p = 50
        deductions = []
        if not above9 or not rising9:
            base_p -= 5; deductions.append("−5: Below/falling 9 EMA trigger not confirmed")
        if sym in ("GOLD",):
            base_p -= 5; deductions.append("−5: Tender week on Dec 2026 GOLDTEN/GOLDPETAL")
        base_p -= 5; deductions.append("−5: Weekend / thin liquidity + Jan 8–14 BCOM / Jan 27 FOMC ahead")
        if not dxy_down and sym in ("GOLD", "SILVER", "COPPER"):
            base_p -= 5; deductions.append("−5: USD/DXY headwind")
        ev_r = round((base_p / 100) * 1.5 - (1 - base_p / 100), 2)
        verdict = "ROLL DEC 28" if sym == "GOLD" else ("SKIP (TOO BIG)" if sym == "COPPER" else ("WAIT" if ev_r > 0 else "NO TRADE"))
        items[sym] = {
            **meta, "sym": sym, "close": c, "chg_pct": q["chg_pct"], "date": q["date"],
            "ema9": e9, "ema9_slope": e9_sl, "above9": above9, "rising9": rising9,
            "atr14": round(atr, 3), "sup20": round(lo20, 3), "res20": round(hi20, 3),
            "cone_lo": cone_lo, "cone_hi": cone_hi,
            "plan": {"entry": round(c, 3), "sl": sl, "t1": round(c + 1.5 * r, 3), "t2": round(c + 2.5 * r, 3)},
            "inr_parity": inr_txt, "score_p": base_p, "ev_r": ev_r, "deductions": deductions,
            "verdict": verdict, "bars": bars,
        }

    news_seed = {}
    for k, arr in news_raw.items():
        en = [{**x, "tilt": tilt(x.get("title", ""))} for x in arr]
        up_n, dn_n = sum(x["tilt"] == "UP" for x in en), sum(x["tilt"] == "DOWN" for x in en)
        news_seed[k] = {
            "sym": k, "up_count": up_n, "down_count": dn_n, "neutral_count": len(en) - up_n - dn_n,
            "overall_tilt": "BULLISH TILT" if up_n > dn_n else ("BEARISH TILT" if dn_n > up_n else "MIXED / NEUTRAL"),
            "items": en,
        }

    payload = {
        "items": items, "quotes": quotes, "news_seed": news_seed,
        "luxalgo": json.loads((LIVE / "luxalgo_edge_live.json").read_text(encoding="utf-8")) if (LIVE / "luxalgo_edge_live.json").exists() else {},
        "parity": {"gold_10g": gold_10g, "gold_1g": round(gold_10g / 10, 2), "silver_1kg": silver_1kg, "silver_100g": round(silver_1kg / 10, 2), "gsr": gsr, "usdinr": fx, "us10y": quotes["US10Y"]["price"]},
        "lot_table": [
            ["GOLD", "100 g", "₹100"], ["GOLDM", "10 g", "₹10"], ["GOLDTEN / GOLDPETAL", "10g / 1g", "₹1"],
            ["SILVER", "30 kg", "₹30"], ["SILVERM", "5 kg", "₹5"], ["SILVER100", "100 g", "₹1"],
            ["CRUDEOIL", "100 bbl", "₹100"], ["CRUDEOILM", "10 bbl", "₹10"],
            ["NATURALGAS", "1,250", "₹1,250"], ["NATGASMINI", "250", "₹250"], ["COPPER (no mini)", "2.5 MT", "₹2,500"],
        ],
    }
    data_json = json.dumps(payload, separators=(",", ":")).replace("</", "<\\/")
    OUT.write_text(
        HTML.replace("__DATA__", data_json)
            .replace("__VELA_CSS__", VELA_CSS)
            .replace("__VELA_HTML__", VELA_HTML)
            .replace("__VELA_JS__", VELA_JS),
        encoding="utf-8",
    )
    print(f"Built {OUT} ({OUT.stat().st_size / 1024:.1f} KB)")


HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" /><meta name="viewport" content="width=device-width,initial-scale=1.0" />
<title>Jim Simons' Quant OS: Find Momentum and Trends — MCX Commodity 1.1</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Instrument+Serif:ital@1&display=swap" rel="stylesheet" />
<style>
  :root {
    --bg:#070a0f; --panel:#0d131c; --card:#121924; --card-hi:#172030;
    --line:#1f2a3a; --line-hi:#2e3f56; --text:#eef2f7; --muted:#8c9cb2; --dim:#59687e;
    --bull:#22c55e; --bull-bg:rgba(34,197,94,.13); --bear:#ef4444; --bear-bg:rgba(239,68,68,.13);
    --warn:#f59e0b; --warn-bg:rgba(245,158,11,.13); --info:#38bdf8; --info-bg:rgba(56,189,248,.13);
    --gold:#eab308; --gold-bg:rgba(234,179,8,.14);
    --font:ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif;
    --mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  }
  *{box-sizing:border-box;margin:0;padding:0}
  body{background:var(--bg);color:var(--text);font-family:var(--font);font-size:13px;line-height:1.45}
  .mono{font-family:var(--mono);font-variant-numeric:tabular-nums}
  .up{color:var(--bull)}.dn{color:var(--bear)}.wn{color:var(--warn)}.gd{color:var(--gold)}.inf{color:var(--info)}.muted{color:var(--muted)}.dim{color:var(--dim)}
  a{color:var(--info);text-decoration:none}a:hover{text-decoration:underline}

  header{position:sticky;top:0;z-index:50;background:rgba(7,10,15,.94);backdrop-filter:blur(12px);border-bottom:1px solid var(--line);padding:9px 15px;display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
  .logo{width:32px;height:32px;border-radius:9px;background:linear-gradient(135deg,#eab308,#f97316);color:#080c12;font-weight:900;display:grid;place-items:center;font-size:12px}
  .ticker{display:flex;gap:8px;flex-wrap:wrap;font-size:11px}
  .tk{background:var(--panel);border:1px solid var(--line);padding:4px 8px;border-radius:7px}
  .pill{padding:2px 8px;border-radius:99px;font-weight:700;font-size:10.5px;display:inline-flex;align-items:center;gap:4px}
  .p-bull{background:var(--bull-bg);color:var(--bull);border:1px solid rgba(34,197,94,.35)}
  .p-bear{background:var(--bear-bg);color:var(--bear);border:1px solid rgba(239,68,68,.35)}
  .p-warn{background:var(--warn-bg);color:var(--warn);border:1px solid rgba(245,158,11,.35)}
  .p-gold{background:var(--gold-bg);color:var(--gold);border:1px solid rgba(234,179,8,.42)}
  .p-info{background:var(--info-bg);color:var(--info);border:1px solid rgba(56,189,248,.35)}
  .p-mute{background:rgba(140,156,178,.12);color:var(--muted);border:1px solid var(--line-hi)}
  .btn{background:var(--card);border:1px solid var(--line-hi);color:var(--text);padding:6px 10px;border-radius:8px;font-size:11.5px;font-weight:700;cursor:pointer}
  .btn:hover{border-color:var(--gold)}

  .alertbar{padding:6px 15px;border-bottom:1px solid var(--line);background:linear-gradient(90deg,rgba(234,179,8,.11),rgba(249,115,22,.08));display:flex;gap:10px;flex-wrap:wrap;font-size:11px;align-items:center}

  .shell{display:grid;grid-template-columns:310px minmax(0,1fr) 320px;gap:12px;padding:12px 14px;max-width:1700px;margin:0 auto;align-items:start}
  @media(max-width:1240px){.shell{grid-template-columns:280px minmax(0,1fr)}.right-rail{grid-column:1/-1}}
  @media(max-width:840px){.shell{grid-template-columns:1fr}}
  .box{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px}
  .bh{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--line);padding-bottom:7px;margin-bottom:9px}
  .bh h2{font-size:12px;font-weight:800;text-transform:uppercase;letter-spacing:.05em}

  .left-rail{position:sticky;top:64px;max-height:calc(100vh - 80px);display:flex;flex-direction:column}
  .tilt-bar{display:flex;height:7px;border-radius:5px;overflow:hidden;margin:5px 0 8px;background:var(--bg)}
  .news-ticker-wrap{overflow:hidden;border-radius:8px;margin-bottom:9px;background:linear-gradient(90deg,rgba(234,179,8,.11),rgba(249,115,22,.07),rgba(234,179,8,.11));border:1px solid rgba(234,179,8,.4);padding:6px 0}
  .news-ticker-track{display:flex;width:max-content;gap:26px;padding-left:12px;animation:mq 32s linear infinite}
  .news-ticker-wrap:hover .news-ticker-track{animation-play-state:paused}
  .news-ticker-item{white-space:nowrap;font-size:11px;color:var(--text);display:inline-flex;align-items:center;gap:6px}
  @keyframes mq{from{transform:translateX(0)}to{transform:translateX(-50%)}}
  @media(prefers-reduced-motion:reduce){.news-ticker-track{animation:none;overflow-x:auto}}
  .pulse{width:6px;height:6px;border-radius:50%;background:var(--gold);display:inline-block;animation:pl 1.6s infinite}
  @keyframes pl{0%,100%{opacity:1}50%{opacity:.4}}
  .news-list{overflow-y:auto;display:grid;gap:8px;max-height:calc(100vh - 260px)}
  .ncard{background:var(--card);border:1px solid var(--line);border-radius:9px;padding:9px 10px}
  .ncard.latest{border-color:rgba(234,179,8,.68);background:linear-gradient(135deg,rgba(234,179,8,.11),rgba(249,115,22,.06))}
  .ntitle{font-size:12px;font-weight:600;color:var(--text);display:block;margin-bottom:4px;line-height:1.35}
  .nmeta{display:flex;justify-content:space-between;align-items:center;font-size:10.5px;color:var(--muted)}

  .picks{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:8px;margin-bottom:12px}
  .pcard{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px;cursor:pointer;transition:.12s}
  .pcard:hover{border-color:var(--line-hi);transform:translateY(-2px)}
  .pcard.active{border-color:var(--gold);background:rgba(234,179,8,.09);box-shadow:0 0 0 1px rgba(234,179,8,.28)}
  .tv-bar{display:flex;gap:5px;flex-wrap:wrap;align-items:center;padding:5px 7px;background:var(--card);border:1px solid var(--line);border-radius:8px;margin-bottom:6px;font-size:10.5px}
  .tog{background:var(--panel);border:1px solid var(--line);color:var(--muted);font-size:10.5px;font-weight:700;padding:3px 7px;border-radius:6px;cursor:pointer}
  .tog.on{border-color:var(--info);color:var(--text);background:var(--info-bg)}
  .tog.tool-on{border-color:var(--gold);color:var(--gold);background:var(--gold-bg)}
  canvas#chart{width:100%;height:450px;display:block;cursor:crosshair}
  .hud{font-family:var(--mono);font-size:11px;color:var(--muted);padding:4px 6px;min-height:22px}
  .kv{display:grid;grid-template-columns:1fr 1fr;gap:7px;margin:8px 0;font-size:11.5px}
  .kv div{background:var(--bg);border:1px solid var(--line);border-radius:7px;padding:6px 8px}
  .kv span{display:block;color:var(--dim);font-size:10px}
  .vc{background:var(--card);border:1px solid var(--line-hi);border-radius:10px;padding:10px;margin-bottom:10px}
  input{width:100%;background:var(--bg);border:1px solid var(--line-hi);color:var(--text);padding:6px 8px;border-radius:7px;font-family:var(--mono);font-size:12px}
  table{width:100%;border-collapse:collapse;font-size:11px}th,td{padding:5px 7px;border-bottom:1px solid var(--line);text-align:left}th{color:var(--muted);font-size:10px;text-transform:uppercase}
  footer{text-align:center;padding:12px;font-size:11px;color:var(--dim);border-top:1px solid var(--line);margin-top:12px}
__VELA_CSS__
</style>
</head>
<body>
<header>
  <div style="display:flex;align-items:center;gap:10px">
    <div class="logo">MCX</div>
    <div><h1 style="font-size:15px;font-weight:800">Jim Simons' Quant OS · MCX 1.1</h1><small style="font-size:10.5px;color:var(--muted)">Find Momentum and Trends · Gold, Silver, Crude, NatGas &amp; Copper</small></div>
  </div>
  <div class="ticker" id="tkStrip"></div>
  <div style="display:flex;gap:7px;align-items:center">
    <span class="pill p-mute mono" id="clkTxt">IST —</span>
    <span class="pill p-info" id="sseBadge">SNAPSHOT</span>
    <a class="btn" id="eqDeskLink" href="desk_v7.html">← Equity Desk</a>
    <a class="btn" href="https://fyers.in/web/symbol/MCX:GOLDPETAL27JANFUT" target="_blank" rel="noopener">FYERS ↗</a>
    <a class="btn" href="https://vela.luxalgo.com/chart?chart=maximized" target="_blank" rel="noopener">Vela ↗</a>
    <button class="btn" id="hdrQuantBtn" style="border-color:rgba(234,179,8,.5);color:var(--gold);background:var(--gold-bg)">✦ Quant</button>
  </div>
</header>
<div class="alertbar">
  <span class="pill p-gold">⚠ GOLDTEN/GOLDPETAL Dec 2026: Final safe non-tender day Mon Dec 28 → roll to Feb 5, 2027 / Jan 2027</span>
  <span class="pill p-info">IB Lockout: 9:00–9:30 AM IST</span>
  <span class="pill p-warn">US Data Trim: 6:45 &amp; 7:45 PM IST</span>
  <span class="pill p-bear">Hard Flatten: 11:15 PM IST</span>
  <span class="pill p-bull">Jan 8–14 BCOM/GSCI Bullion Inflow</span>
</div>
<div class="shell">
  <aside class="box left-rail">
    <div class="bh"><h2 id="nHead">Verified News · GOLD</h2><span class="pill p-info" id="nMode">SEED</span></div>
    <div style="display:flex;justify-content:space-between;font-size:11px;color:var(--muted)"><span id="nTilt">—</span><span class="mono" id="nCnt"></span></div>
    <div class="tilt-bar" id="tBar"></div>
    <div class="news-ticker-wrap"><div class="news-ticker-track" id="nTick"></div></div>
    <div class="news-list" id="nList"></div>
  </aside>
  <main>
    <div class="picks" id="picks"></div>
    <div class="box" style="background:#090e15">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;margin-bottom:6px">
        <div style="display:flex;gap:8px;align-items:center"><strong id="chTitle" style="font-size:16px">—</strong><span id="chPx" class="mono" style="font-size:14px;font-weight:700"></span><span id="chBdg"></span></div>
        <div style="display:flex;gap:4px;flex-wrap:wrap" id="ovRow">
          <button class="tog on" data-ov="ema9">EMA9</button><button class="tog on" data-ov="ema20">EMA20</button>
          <button class="tog on" data-ov="sma50">SMA50</button><button class="tog" data-ov="bb">BB(20,2)</button>
          <button class="tog on" data-ov="sr">S20/R20</button><button class="tog on" data-ov="plan">E/SL/T1/T2</button>
          <button class="tog on" data-ov="cone">80% Cone</button>
        </div>
      </div>
      <div class="tv-bar">
        <button class="tog on" data-ct="candles">Candles</button><button class="tog" data-ct="hollow">Hollow</button><button class="tog" data-ct="line">Line</button><button class="tog" data-ct="area">Area</button>
        <button class="tog tool-on" data-tool="cross">✛ Cross</button><button class="tog" data-tool="trend">╱ Trend</button><button class="tog" data-tool="hline">─ Level</button><button class="tog" data-tool="fib">☰ Fib</button><button class="tog" data-tool="ruler">📏 Ruler</button><button class="tog" id="clrBtn">✕ Clear</button>
        <button class="tog on" data-sub="vol">Vol</button><button class="tog" data-sub="rsi14">RSI14</button><button class="tog" data-sub="rsi2">RSI2</button><button class="tog" data-sub="macd">MACD</button>
        <button class="tog" id="rstBtn">↺ Reset</button>
      </div>
      <div class="hud" id="hud">Move cursor for exact candle OHLC, right-axis price pill &amp; date · Wheel zoom · Drag pan</div>
      <canvas id="chart"></canvas>
    </div>
    <div class="box" style="margin-top:12px">
      <div class="bh"><h2>LuxAlgo MCP · International &amp; MCX Cross-Check</h2><span class="pill p-bull" id="lxBadge">Edge Stats LIVE</span></div>
      <div id="lxLinks" style="display:flex;gap:7px;flex-wrap:wrap;margin-bottom:10px"></div>
      <table id="lxTbl"><thead><tr><th>LuxAlgo Preset (2020–2026)</th><th>N</th><th>Win %</th><th>95% CI</th><th>Mean / Range</th><th>MCX Desk Rule</th></tr></thead><tbody></tbody></table>
      <div id="lxAlerts" class="muted" style="font-size:11px;margin-top:9px"></div>
    </div>
    <div class="box" style="margin-top:12px">
      <div class="bh"><h2>MCX Contract Multipliers (₹ per ₹1 Move) &amp; Groww Reference</h2><span class="pill p-gold">Capital Ref: ₹1,00,000 · Cap ≤ ₹1,500</span></div>
      <table id="lotTbl"><thead><tr><th>Contract</th><th>Lot Unit</th><th>₹ / ₹1 Move</th></tr></thead><tbody></tbody></table>
    </div>
  </main>
  <aside class="box right-rail">
    <div class="bh"><h2>MCX Trade Scorecard</h2><span class="pill p-warn" id="scBdg">—</span></div>
    <div class="vc" id="scCard"></div>
    <div class="kv" id="scKV"></div>
    <div class="vc">
      <strong style="font-size:12px">Live MCX Position Sizer (Cap ₹1,500)</strong>
      <label style="font-size:10.5px;color:var(--muted);display:flex;justify-content:space-between;margin:6px 0 2px"><span>Capital (₹)</span><span class="mono" id="capTxt">₹1,00,000</span></label>
      <input id="szCap" type="number" value="100000" step="10000" />
      <label style="font-size:10.5px;color:var(--muted);display:flex;justify-content:space-between;margin:6px 0 2px"><span>Stop Distance (MCX pts)</span><span class="mono" id="slTxt">280 pts</span></label>
      <input id="szPts" type="number" value="280" step="10" />
      <div class="kv" id="szOut"></div>
    </div>
    <div class="vc" style="font-size:11.5px;line-height:1.45" id="parityBox"></div>
  </aside>
</div>
<footer>Educational commodity research only — NOT SEBI-registered advice. Commodity futures losses can exceed margin posted. Data: Yahoo Global Futures (GC=F, SI=F, CL=F, BZ=F, NG=F, HG=F, DX-Y.NYB, INR=X, ^TNX) + CBIC 15% ex-GST parity + Live Google News RSS.</footer>
<script>
const D = __DATA__;
const ITEMS = D.items, PR = D.parity;
const IS_LOCAL = ["127.0.0.1","localhost"].includes(location.hostname);
const IS_LIVE = location.protocol.startsWith("http");
let pollTimer = null;
if (IS_LOCAL) { const eqL = document.getElementById("eqDeskLink"); if (eqL) eqL.setAttribute("href", "http://127.0.0.1:8830/"); }
else if (IS_LIVE) { const sb0 = document.getElementById("sseBadge"); if (sb0) { sb0.textContent = "CONNECTING LIVE…"; sb0.className = "pill p-info"; } }
else { const sb0 = document.getElementById("sseBadge"); if (sb0) { sb0.textContent = "OFFLINE SNAP"; sb0.className = "pill p-mute"; } }
const ORDER = ["GOLD","SILVER","CRUDEOIL","NATURALGAS","COPPER","DXY"];
let active = "GOLD", ct = "candles", sub = "vol", tool = "cross", vs = 0, vc = 65, drag = false, dx0 = 0, vs0 = 0, pPt = null, mp = null, geo = null;
const ov = { ema9:true, ema20:true, sma50:true, bb:false, sr:true, plan:true, cone:true };
const esc = s => String(s||"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
const fmtP = n => (n>0?"+":"")+Number(n||0).toFixed(2)+"%";
const sgn = n => n>0?"up":(n<0?"dn":"muted");
const ldD = s => { try { return JSON.parse(localStorage.getItem("mcx_dr_"+s)||"[]"); } catch(_) { return []; } };
const svD = (s,a) => { try { localStorage.setItem("mcx_dr_"+s, JSON.stringify(a)); } catch(_) {} };
let draws = ldD(active), sse = null;

function renderTicker(q, pr) {
  document.getElementById("tkStrip").innerHTML = [
    q.GOLD ? `GOLD <strong class="gd mono">$${q.GOLD.price.toFixed(0)}</strong> (₹${Math.round(pr.gold_10g).toLocaleString("en-IN")})` : "",
    q.SILVER ? `SILVER <strong class="inf mono">$${q.SILVER.price.toFixed(2)}</strong>` : "",
    q.CRUDEOIL ? `WTI <strong class="mono">$${q.CRUDEOIL.price.toFixed(2)}</strong>` : "",
    q.NATURALGAS ? `NG <strong class="mono">$${q.NATURALGAS.price.toFixed(2)}</strong>` : "",
    q.COPPER ? `CU <strong class="mono">$${q.COPPER.price.toFixed(2)}</strong>` : "",
    `GSR <strong class="mono">${pr.gsr}</strong>`,
    `USD/INR <strong class="mono">${(q.USDINR?.price||pr.usdinr).toFixed(2)}</strong>`,
  ].filter(Boolean).map(h=>`<div class="tk">${h}</div>`).join("");
}
renderTicker(D.quotes, PR);
document.querySelector("#lotTbl tbody").innerHTML = D.lot_table.map(r=>`<tr><td><strong>${r[0]}</strong></td><td class="mono">${r[1]}</td><td class="mono gd">${r[2]}</td></tr>`).join("");

function renderLuxAlgo(lx) {
  if (!lx || !lx.edge_stats) return;
  document.getElementById("lxLinks").innerHTML = (lx.symbols || []).map(x =>
    `<a class="btn" style="font-size:10.5px;padding:4px 8px" href="${esc(x.vela_url)}" target="_blank" rel="noopener">Vela: ${esc(x.sym)} ↗</a>` +
    (x.sym !== "DXY" ? `<a class="btn" style="font-size:10.5px;padding:4px 8px;border-color:rgba(234,179,8,.4);color:var(--gold)" href="${esc(x.mcx_url)}" target="_blank" rel="noopener">MCX ${esc(x.sym)} ↗</a>` : "")
  ).join("");
  document.querySelector("#lxTbl tbody").innerHTML = lx.edge_stats.map(e =>
    `<tr><td><strong>${esc(e.title)}</strong></td><td class="mono">${e.n}</td><td class="mono">${e.win_pct}%</td><td class="mono muted">${esc(e.ci95)}</td><td class="mono">${esc(e.mean_pct)} (${esc(e.range)})</td><td class="muted">${esc(e.takeaway)}</td></tr>`
  ).join("");
  const alerts = lx.recent_vela_alerts || [];
  document.getElementById("lxAlerts").innerHTML = alerts.length
    ? `<strong class="up">Signed Vela Webhook Alerts (${alerts.length}):</strong> ` + alerts.slice(0,3).map(a=>`${esc(a.symbol||a.sym||"ALERT")} ${esc(a.side||a.action||"")}`).join(" · ")
    : `<strong>Webhook Bridge:</strong> <code>vela_bridge.py</code> (${esc(lx.vela_bridge_url||"127.0.0.1:8820")}) — zero alerts received yet · <span class="wn">${esc(lx.vela_auth_status||"")}</span>`;
}
renderLuxAlgo(D.luxalgo);
if (IS_LIVE) { fetch("/api/luxalgo").then(r=>r.json()).then(renderLuxAlgo).catch(()=>{}); }

function renderPicks() {
  document.getElementById("picks").innerHTML = ORDER.map(k => {
    const s = ITEMS[k];
    return `<div class="pcard ${k===active?"active":""}" onclick="sel('${k}')">
      <div style="display:flex;justify-content:space-between;font-weight:800"><span>${k}</span><span class="pill ${k==="GOLD"?"p-gold":(s.verdict==="WAIT"?"p-warn":"p-mute")}" style="font-size:9.5px">${s.verdict}</span></div>
      <div class="mono" style="font-size:14px;font-weight:700;margin:3px 0">${k==="DXY"?"":"$"}${s.close.toFixed(s.close<10?3:2)} <span class="${sgn(s.chg_pct)}" style="font-size:11px">${fmtP(s.chg_pct)}</span></div>
      <div class="muted" style="font-size:10.5px">${s.inr_parity.split(" (")[0]}</div>
    </div>`;
  }).join("");
}

function renderNews(sym, p, mode) {
  document.getElementById("nHead").textContent = `Verified News · ${sym}`;
  document.getElementById("nMode").textContent = mode;
  document.getElementById("nMode").className = "pill " + (mode.includes("LIVE")?"p-bull":"p-info");
  const arr = [...(p.items||[])].sort((a,b)=>(Date.parse(b.pub||"")||0)-(Date.parse(a.pub||"")||0));
  const up = p.up_count||0, dn = p.down_count||0, nt = p.neutral_count||(arr.length-up-dn), tot = Math.max(1,arr.length);
  document.getElementById("nTilt").innerHTML = `<strong class="${(p.overall_tilt||"").includes("BULL")?"up":((p.overall_tilt||"").includes("BEAR")?"dn":"wn")}">${esc(p.overall_tilt||"MIXED")}</strong>`;
  document.getElementById("nCnt").textContent = `▲${up} · ▼${dn} · •${nt}`;
  document.getElementById("tBar").innerHTML = `<div style="width:${up/tot*100}%;background:var(--bull)"></div><div style="width:${nt/tot*100}%;background:var(--dim)"></div><div style="width:${dn/tot*100}%;background:var(--bear)"></div>`;
  const seg = arr.slice(0,6).map((it,i)=>`<a class="news-ticker-item" href="${esc(it.link)}" target="_blank" rel="noopener">${i===0?'<span class="pulse"></span><strong class="gd">LATEST</strong>':'•'} <span>${esc(it.title)}</span> <span class="muted">(${esc(it.source)})</span></a>`).join("");
  document.getElementById("nTick").innerHTML = arr.length ? seg + seg : `<span class="news-ticker-item muted">No headlines yet</span>`;
  document.getElementById("nList").innerHTML = arr.map((it,i)=>`<div class="ncard ${i===0?"latest":""}">${i===0?'<div class="gd" style="font-size:10px;font-weight:800;margin-bottom:3px"><span class="pulse"></span> MOST RECENT UPDATE</div>':''}<a class="ntitle" href="${esc(it.link)}" target="_blank" rel="noopener">${esc(it.title)}</a><div class="nmeta"><span><strong>${esc(it.source)}</strong> · ${esc((it.pub||"").replace(/ GMT| \+0000/g,"").slice(0,22))}</span><span class="pill ${it.tilt==="UP"?"p-bull":(it.tilt==="DOWN"?"p-bear":"p-mute")}">${it.tilt}</span></div></div>`).join("");
}

async function loadNews(sym) {
  renderNews(sym, D.news_seed[sym] || D.news_seed["GOLD"], "VERIFIED SEED");
  if (!IS_LIVE) return;
  try { const r = await fetch(`/api/news?sym=${sym}`); if (r.ok) { const d = await r.json(); if (d.items?.length) renderNews(sym, d, d.cache==="HIT"?"LIVE (CACHED)":"LIVE FRESH"); } } catch(_){}
}

function renderRight() {
  const s = ITEMS[active];
  document.getElementById("chTitle").textContent = s.name;
  document.getElementById("chPx").innerHTML = `${active==="DXY"?"":"$"}${s.close.toFixed(s.close<10?3:2)} <span class="${sgn(s.chg_pct)}" style="font-size:12px">${fmtP(s.chg_pct)}</span>`;
  document.getElementById("chBdg").innerHTML = `<span class="pill ${s.verdict==="ROLL DEC 28"?"p-gold":"p-warn"}">${s.verdict}</span>`;
  document.getElementById("scBdg").textContent = `EV ${s.ev_r>=0?"+":""}${s.ev_r}R`;
  document.getElementById("scCard").innerHTML = `<strong>${s.above9 && s.rising9 ? '<span class="up">9 EMA BULLISH</span>' : '<span class="wn">9 EMA NOT CONFIRMED</span>'}</strong> · Slope Δ3: <span class="mono ${sgn(s.ema9_slope)}">${s.ema9_slope>0?"+":""}${s.ema9_slope}</span><div style="margin-top:5px;font-size:11.5px">Win Prob (after deductions): <strong>${s.score_p}%</strong> · EV: <strong>${s.ev_r>=0?"+":""}${s.ev_r}R</strong></div>${s.deductions.map(d=>`<div class="wn" style="font-size:11px">${esc(d)}</div>`).join("")}<div class="muted" style="font-size:11px;margin-top:5px">${esc(s.tender)}</div>`;
  document.getElementById("scKV").innerHTML = `<div><span>MCX INR Parity</span><strong class="gd">${esc(s.inr_parity)}</strong></div><div><span>Small Contract</span><strong>${esc(s.micro)}</strong></div><div><span>Entry / Stop</span><strong class="mono">${s.plan.entry} / ${s.plan.sl}</strong></div><div><span>T1 / T2</span><strong class="mono">${s.plan.t1} / ${s.plan.t2}</strong></div><div><span>S20 / R20</span><strong class="mono">${s.sup20} / ${s.res20}</strong></div><div><span>10d 80% Cone</span><strong class="mono">${s.cone_lo}–${s.cone_hi}</strong></div>`;
  document.getElementById("parityBox").innerHTML = `<strong class="gd">CBIC 15% Landed Parity (Ex-GST)</strong><br/>Gold 10g: <strong>₹${PR.gold_10g.toLocaleString("en-IN")}</strong> · 1g: <strong>₹${PR.gold_1g.toLocaleString("en-IN")}</strong><br/>Silver 1kg: <strong>₹${PR.silver_1kg.toLocaleString("en-IN")}</strong> · 100g: <strong>₹${PR.silver_100g.toLocaleString("en-IN")}</strong><br/>GSR: <strong>${PR.gsr}</strong> · US 10Y: <strong>${PR.us10y.toFixed(2)}%</strong> · <span class="muted">${esc(s.driver)}</span>`;
  calcSz();
}

function calcSz() {
  const cap = Number(document.getElementById("szCap").value)||100000;
  const pts = Math.max(1, Number(document.getElementById("szPts").value)||280);
  const s = ITEMS[active];
  document.getElementById("capTxt").textContent = "₹"+cap.toLocaleString("en-IN");
  document.getElementById("slTxt").textContent = pts+" pts";
  const budget = Math.min(1500, cap * 0.015), usable = Math.max(0, budget - 100);
  const mult = s.mult || 0;
  const lots = mult > 0 ? Math.min(5, Math.floor(usable / (pts * mult))) : 0;
  document.getElementById("szOut").innerHTML = `<div><span>Allowed Lots</span><strong class="${lots>0?"up":"dn"}">${mult?lots:"N/A"}</strong></div><div><span>Max Risk Cap</span><strong class="inf">₹${Math.round(budget)}</strong></div><div><span>1-Lot SL Loss</span><strong>${mult?"₹"+(pts*mult):"—"}</strong></div><div><span>60/20/20</span><strong>T1 1.5R / T2 2.5R</strong></div>`;
}
document.getElementById("szCap").addEventListener("input", calcSz);
document.getElementById("szPts").addEventListener("input", calcSz);

function calcInd(bars) {
  const c = bars.map(b=>b[4]), n = bars.length;
  const bbU = Array(n).fill(null), bbL = Array(n).fill(null);
  for (let i=19;i<n;i++){ const sl=c.slice(i-19,i+1), m=sl.reduce((a,b)=>a+b,0)/20, sd=Math.sqrt(sl.reduce((a,b)=>a+(b-m)**2,0)/20); bbU[i]=m+2*sd; bbL[i]=m-2*sd; }
  const rsi = p => { const o=Array(n).fill(null); let g=0,l=0; for(let i=1;i<n;i++){ const d=c[i]-c[i-1],gn=Math.max(0,d),ls=Math.max(0,-d); if(i<=p){g+=gn;l+=ls;if(i===p){g/=p;l/=p;o[i]=l===0?100:100-100/(1+g/l);}}else{g=(g*(p-1)+gn)/p;l=(l*(p-1)+ls)/p;o[i]=l===0?100:100-100/(1+g/l);} } return o; };
  const ema = (a,p) => { const k=2/(p+1),o=[]; let e=a[0]; for(const v of a){e=v*k+e*(1-k);o.push(e);} return o; };
  const e12=ema(c,12), e26=ema(c,26), macd=e12.map((v,i)=>v-e26[i]), sig=ema(macd,9), hist=macd.map((v,i)=>v-sig[i]);
  return { bbU, bbL, rsi14:rsi(14), rsi2:rsi(2), macd, sig, hist };
}

function draw() {
  const s = ITEMS[active]; const fb = s.bars; const ind = calcInd(fb);
  vc = Math.max(12, Math.min(fb.length, vc)); vs = Math.max(0, Math.min(fb.length-vc, vs));
  const bars = fb.slice(vs, vs+vc), N = bars.length;
  const cv = document.getElementById("chart"), dpr = window.devicePixelRatio||1, r = cv.getBoundingClientRect(); if (!r.width) return;
  cv.width = r.width*dpr; cv.height = r.height*dpr; const ctx = cv.getContext("2d"); ctx.scale(dpr,dpr);
  const W=r.width, H=r.height, pL=10, pR=105, pT=18, pB=24, plotH=(H-pT-pB)*0.72, subTop=pT+plotH+12, subH=H-pB-subTop;
  const cw = (ov.cone && vs+N===fb.length) ? 46 : 0;
  let lo=Infinity, hi=-Infinity, maxV=1;
  bars.forEach((b,k)=>{ lo=Math.min(lo,b[3]); hi=Math.max(hi,b[2]); maxV=Math.max(maxV,b[5]||1); if(ov.bb&&ind.bbU[vs+k]!=null){hi=Math.max(hi,ind.bbU[vs+k]);lo=Math.min(lo,ind.bbL[vs+k]);} });
  if (ov.plan) { lo=Math.min(lo,s.plan.sl); hi=Math.max(hi,s.plan.t1); }
  if (ov.cone&&cw) { lo=Math.min(lo,s.cone_lo); hi=Math.max(hi,s.cone_hi); }
  const pad=(hi-lo)*0.08||1; lo-=pad; hi+=pad; const xMax=W-pR-cw;
  const xL=i=>pL+(i+0.5)*((xMax-pL)/N), xG=g=>xL(g-vs), yO=v=>pT+(1-(v-lo)/(hi-lo))*plotH, pY=y=>hi-((y-pT)/plotH)*(hi-lo);
  const bw=Math.max(2,((xMax-pL)/N)*0.64), dec=s.close<10?3:(s.close<100?2:1), cs=active==="DXY"?"":"$";
  geo = { fb, bars, N, pL, pR, pT, plotH, subTop, subH, xMax, W, H, xL, xG, yO, pY, dec, cs };
  ctx.strokeStyle="rgba(31,42,58,.75)"; ctx.font="10px ui-monospace,monospace"; ctx.fillStyle="#8c9cb2";
  for(let g=0;g<=5;g++){ const v=lo+(hi-lo)*g/5,y=yO(v); ctx.beginPath();ctx.moveTo(pL,y);ctx.lineTo(W-pR,y);ctx.stroke();ctx.fillText(cs+v.toFixed(dec),W-pR+5,y+3); }
  if (ov.cone&&cw) { ctx.fillStyle="rgba(234,179,8,.10)"; ctx.beginPath(); ctx.moveTo(xL(N-1),yO(bars[N-1][4])); ctx.lineTo(W-pR-4,yO(s.cone_hi)); ctx.lineTo(W-pR-4,yO(s.cone_lo)); ctx.closePath(); ctx.fill(); }
  if (ov.sr) { ctx.setLineDash([4,4]); ctx.strokeStyle="rgba(34,197,94,.45)"; ctx.beginPath();ctx.moveTo(pL,yO(s.sup20));ctx.lineTo(xMax,yO(s.sup20));ctx.stroke(); ctx.strokeStyle="rgba(239,68,68,.45)"; ctx.beginPath();ctx.moveTo(pL,yO(s.res20));ctx.lineTo(xMax,yO(s.res20));ctx.stroke(); ctx.setLineDash([]); }
  if (ov.plan) { [[s.plan.t2,"#a78bfa","T2"],[s.plan.t1,"#38bdf8","T1"],[s.plan.entry,"#eab308","E"],[s.plan.sl,"#ef4444","SL"]].forEach(([v,col,l])=>{ const y=yO(v); if(y<pT||y>pT+plotH)return; ctx.strokeStyle=col;ctx.setLineDash([2,3]);ctx.beginPath();ctx.moveTo(pL,y);ctx.lineTo(W-pR,y);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle=col;ctx.fillText(l+" "+v.toFixed(dec),W-pR+48,y+3); }); }
  if (ct==="line"||ct==="area") { ctx.beginPath(); bars.forEach((b,i)=>i?ctx.lineTo(xL(i),yO(b[4])):ctx.moveTo(xL(i),yO(b[4]))); ctx.strokeStyle="#eab308"; ctx.lineWidth=2; ctx.stroke(); if(ct==="area"){ctx.lineTo(xL(N-1),pT+plotH);ctx.lineTo(xL(0),pT+plotH);ctx.closePath();ctx.fillStyle="rgba(234,179,8,.16)";ctx.fill();} }
  else bars.forEach((b,i)=>{ const[,o,h,l,c]=b,x=xL(i),bl=c>=o,col=bl?"#22c55e":"#ef4444"; ctx.strokeStyle=col;ctx.lineWidth=1.2;ctx.beginPath();ctx.moveTo(x,yO(h));ctx.lineTo(x,yO(l));ctx.stroke(); const yt=Math.min(yO(o),yO(c)),bh=Math.max(1.5,Math.abs(yO(c)-yO(o))); if(ct==="hollow"&&bl){ctx.fillStyle="#090e15";ctx.fillRect(x-bw/2,yt,bw,bh);ctx.strokeRect(x-bw/2,yt,bw,bh);}else{ctx.fillStyle=col;ctx.fillRect(x-bw/2,yt,bw,bh);} });
  if (ov.bb) ["bbU","bbL"].forEach(k=>{ctx.strokeStyle="rgba(167,139,250,.55)";ctx.lineWidth=1;ctx.beginPath();let st=false;for(let i=0;i<N;i++){const v=ind[k][vs+i];if(v==null)continue;st?ctx.lineTo(xL(i),yO(v)):(ctx.moveTo(xL(i),yO(v)),st=true);}ctx.stroke();});
  [[ov.ema9,6,"#38bdf8"],[ov.ema20,7,"#f59e0b"],[ov.sma50,8,"#c084fc"]].forEach(([on,idx,col])=>{ if(!on)return; ctx.strokeStyle=col;ctx.lineWidth=1.4;ctx.beginPath();let st=false;bars.forEach((b,i)=>{if(b[idx]==null)return;st?ctx.lineTo(xL(i),yO(b[idx])):(ctx.moveTo(xL(i),yO(b[idx])),st=true);});ctx.stroke(); });
  if (window.__VELA_UI__ && window.__VELA_UI__.renderOverlays) { window.__VELA_UI__.renderOverlays(ctx, { fb, bars, vs, N, pL, pR, pT, plotH, xMax, W, H, xL, xG, yO, dec, cs }); }
  const ad = pPt&&mp ? [...draws,{type:tool,a:pPt,b:{i:Math.round(mp.gi),p:mp.p}}] : draws;
  ad.forEach(d=>{ if(d.type==="hline"){const y=yO(d.p);ctx.strokeStyle="#eab308";ctx.beginPath();ctx.moveTo(pL,y);ctx.lineTo(W-pR,y);ctx.stroke();} else if(d.type==="trend"&&d.a&&d.b){ctx.strokeStyle="#38bdf8";ctx.beginPath();ctx.moveTo(xG(d.a.i),yO(d.a.p));ctx.lineTo(xG(d.b.i),yO(d.b.p));ctx.stroke();} else if(d.type==="fib"&&d.a&&d.b){[0,.236,.382,.5,.618,.786,1].forEach(lv=>{const pv=d.b.p-(d.b.p-d.a.p)*lv,y=yO(pv);ctx.strokeStyle=lv===.618?"#eab308":"rgba(140,156,178,.5)";ctx.beginPath();ctx.moveTo(pL,y);ctx.lineTo(xMax,y);ctx.stroke();ctx.fillStyle=ctx.strokeStyle;ctx.fillText((lv*100).toFixed(1)+"% "+cs+pv.toFixed(dec),pL+4,y-2);});} else if(d.type==="ruler"&&d.a&&d.b){const x0=xG(d.a.i),y0=yO(d.a.p),x1=xG(d.b.i),y1=yO(d.b.p);ctx.fillStyle="rgba(56,189,248,.14)";ctx.fillRect(Math.min(x0,x1),Math.min(y0,y1),Math.abs(x1-x0),Math.abs(y1-y0));ctx.fillStyle="#22c55e";ctx.fillText(`${(d.b.p-d.a.p).toFixed(dec)} (${((d.b.p/d.a.p-1)*100).toFixed(2)}%)`,Math.min(x0,x1)+4,Math.min(y0,y1)+13);} });
  if (sub==="vol") bars.forEach((b,i)=>{const vh=((b[5]||0)/maxV)*subH;ctx.fillStyle=b[4]>=b[1]?"rgba(34,197,94,.38)":"rgba(239,68,68,.38)";ctx.fillRect(xL(i)-bw/2,subTop+subH-vh,bw,vh);});
  else if (sub==="rsi14"||sub==="rsi2") { const a=ind[sub],yR=v=>subTop+(1-v/100)*subH; ctx.strokeStyle="#38bdf8";ctx.beginPath();let st=false;bars.forEach((_,i)=>{const v=a[vs+i];if(v==null)return;st?ctx.lineTo(xL(i),yR(v)):(ctx.moveTo(xL(i),yR(v)),st=true);});ctx.stroke(); }
  else { const sm=ind.macd.slice(vs,vs+N),sh=ind.hist.slice(vs,vs+N),mm=Math.max(1e-4,...sm.map(Math.abs),...sh.map(Math.abs)),yM=v=>subTop+subH/2-(v/mm)*subH*0.44; sh.forEach((v,i)=>{ctx.fillStyle=v>=0?"rgba(34,197,94,.45)":"rgba(239,68,68,.45)";ctx.fillRect(xL(i)-bw/2,Math.min(yM(v),yM(0)),bw,Math.abs(yM(v)-yM(0)));}); }
  [0,Math.floor(N/3),Math.floor(2*N/3),N-1].forEach(i=>ctx.fillText(bars[i][0].slice(5),xL(i)-14,H-6));
  if (mp&&mp.x>=pL&&mp.x<=xMax&&mp.y>=pT&&mp.y<=H-pB) {
    const cx=xL(mp.li), cy=(window.__VELA_UI__&&window.__VELA_UI__.isMagnetOn())?yO(mp.p):mp.y; ctx.setLineDash([4,4]); ctx.strokeStyle="rgba(234,179,8,.65)";
    ctx.beginPath();ctx.moveTo(cx,pT);ctx.lineTo(cx,H-pB);ctx.stroke();
    if (mp.y<=pT+plotH){ctx.beginPath();ctx.moveTo(pL,cy);ctx.lineTo(W-pR,cy);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle=window.__VELA_UI__&&window.__VELA_UI__.isMagnetOn()?"#38bdf8":"#eab308";ctx.fillRect(W-pR+2,cy-9,74,18);ctx.fillStyle="#080c12";ctx.font="bold 10px ui-monospace,monospace";ctx.fillText(cs+mp.p.toFixed(dec),W-pR+6,cy+3);}
    ctx.setLineDash([]); ctx.fillStyle="#38bdf8";ctx.fillRect(Math.max(pL,cx-34),H-pB+1,68,16);ctx.fillStyle="#080c12";ctx.fillText((bars[mp.li]?.[0]||"").slice(2),Math.max(pL+4,cx-28),H-pB+12);
  }
}

const cvEl = document.getElementById("chart");
const getM = e => { if(!geo)return null; const r=cvEl.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top,li=Math.max(0,Math.min(geo.N-1,Math.floor(((x-geo.pL)/(geo.xMax-geo.pL))*geo.N))),rawP=geo.pY(y),p=window.__VELA_UI__?window.__VELA_UI__.snapOHLC(geo.bars[li],rawP):rawP; return {x,y,li,gi:vs+li,p}; };
cvEl.addEventListener("mousemove", e => { const m=getM(e); if(!m)return; if(drag&&tool==="cross"){vs=Math.max(0,Math.min(geo.fb.length-vc,vs0-Math.round(((e.clientX-dx0)/(geo.xMax-geo.pL))*geo.N)));} mp=m; const b=geo.bars[m.li]; document.getElementById("hud").innerHTML=`<strong>${b[0]}</strong> · O ${geo.cs}${b[1]} · H ${geo.cs}${b[2]} · L ${geo.cs}${b[3]} · C <strong>${geo.cs}${b[4]}</strong> · Cursor <strong class="gd">${geo.cs}${m.p.toFixed(geo.dec)}</strong>${window.__VELA_UI__&&window.__VELA_UI__.isMagnetOn()?' <span class="inf">[MAG]</span>':""}`; draw(); });
cvEl.addEventListener("mousedown", e => { const m=getM(e); if(!m)return; if(tool==="cross"){drag=true;dx0=e.clientX;vs0=vs;return;} if(window.__VELA_UI__&&window.__VELA_UI__.isLocked())return; if(tool==="hline"){draws.push({type:"hline",p:m.p});svD(active,draws);draw();return;} if(!pPt)pPt={i:m.gi,p:m.p};else{draws.push({type:tool,a:pPt,b:{i:m.gi,p:m.p}});svD(active,draws);pPt=null;}draw(); });
window.addEventListener("mouseup",()=>{drag=false;});
cvEl.addEventListener("mouseleave",()=>{mp=null;draw();});
cvEl.addEventListener("wheel",e=>{if(!geo)return;e.preventDefault();const oc=vc;vc=Math.max(12,Math.min(geo.fb.length,vc+(e.deltaY>0?6:-6)));vs=Math.max(0,Math.min(geo.fb.length-vc,vs+(oc-vc)));draw();},{passive:false});
function setActiveTool(t){ tool=t; pPt=null; document.querySelectorAll("[data-tool]").forEach(x=>x.classList.toggle("tool-on",x.dataset.tool===t)); if(window.__VELA_UI__) window.__VELA_UI__.syncTool(t); draw(); }
document.querySelectorAll("#ovRow .tog").forEach(b=>b.addEventListener("click",()=>{ov[b.dataset.ov]=!ov[b.dataset.ov];b.classList.toggle("on",ov[b.dataset.ov]);draw();}));
document.querySelectorAll("[data-ct]").forEach(b=>b.addEventListener("click",()=>{document.querySelectorAll("[data-ct]").forEach(x=>x.classList.remove("on"));b.classList.add("on");ct=b.dataset.ct;draw();}));
document.querySelectorAll("[data-sub]").forEach(b=>b.addEventListener("click",()=>{document.querySelectorAll("[data-sub]").forEach(x=>x.classList.remove("on"));b.classList.add("on");sub=b.dataset.sub;draw();}));
document.querySelectorAll("[data-tool]").forEach(b=>b.addEventListener("click",()=>setActiveTool(b.dataset.tool)));
document.getElementById("clrBtn").addEventListener("click",()=>{if(window.__VELA_UI__&&window.__VELA_UI__.isLocked())return;draws=[];svD(active,draws);pPt=null;draw();});
document.getElementById("rstBtn").addEventListener("click",()=>{vc=65;vs=Math.max(0,ITEMS[active].bars.length-vc);pPt=null;draw();});
window.addEventListener("resize",draw);

window.__VELA_HOST__ = {
  getSymbolData: () => {
    const s = ITEMS[active];
    return {
      sym: active, name: s.name, isCommodity: active !== "DXY",
      currency: active === "DXY" ? "" : "$", close: s.close, chg: s.chg_pct,
      sup20: s.sup20, res20: s.res20, coneLo: s.cone_lo, coneHi: s.cone_hi,
      verdict: s.verdict, extraNote: s.inr_parity + " · " + s.driver, bars: s.bars,
    };
  },
  getTool: () => tool,
  setTool: setActiveTool,
  getOverlay: () => ({ ...ov }),
  toggleOverlay: k => { if (!(k in ov)) return; ov[k] = !ov[k]; const btn = document.querySelector(`#ovRow [data-ov="${k}"]`); if (btn && btn.classList) btn.classList.toggle("on", ov[k]); draw(); },
  redraw: draw,
  clearDrawings: () => { draws=[]; svD(active,draws); pPt=null; draw(); },
  resetView: () => { vc=65; vs=Math.max(0,ITEMS[active].bars.length-vc); pPt=null; draw(); },
  onMagnetChange: () => draw(),
  onLockChange: () => draw(),
};
document.getElementById("hdrQuantBtn").addEventListener("click",()=>window.__VELA_UI__&&window.__VELA_UI__.openMode("chart"));

function applyLiveTick(b) {
  if (!b) return;
  if (b.clock) {
    document.getElementById("clkTxt").textContent = b.clock.ist;
    const sb = document.getElementById("sseBadge");
    sb.textContent = IS_LOCAL ? b.clock.gate : (b.clock.mcx_open ? "● MCX LIVE (CLOUD)" : "● LIVE BENCH (CLOUD)");
    sb.className = "pill " + (b.clock.mcx_open ? "p-bull" : "p-info");
  }
  if (b.quotes && b.parity) renderTicker(b.quotes, b.parity);
}
async function pollCloud(sym) {
  try { const r = await fetch(`/api/live?sym=${sym}`); if (r.ok) applyLiveTick(await r.json()); } catch(_){}
}
function connect(sym) {
  if (!IS_LIVE) return;
  if (sse) { sse.close(); sse = null; }
  if (pollTimer) { clearInterval(pollTimer); pollTimer = null; }
  if (IS_LOCAL) {
    sse = new EventSource(`/api/stream?sym=${sym}`);
    sse.onmessage = ev => { try { applyLiveTick(JSON.parse(ev.data)); } catch(_){} };
  } else {
    pollCloud(sym);
    pollTimer = setInterval(() => pollCloud(active), 20000);
  }
}
function sel(sym) { active=sym; draws=ldD(sym); vc=65; vs=Math.max(0,ITEMS[sym].bars.length-vc); renderPicks(); renderRight(); loadNews(sym); connect(sym); if(window.__VELA_UI__) window.__VELA_UI__.refresh(); requestAnimationFrame(draw); }
sel("GOLD");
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
