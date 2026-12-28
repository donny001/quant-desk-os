<div align="center">

# Jim Simons' Quant OS: Find Momentum and Trends

**Zero-dependency, open-source quantitative trading research terminal for NSE F&amp;O equities and MCX commodities — with live serverless backend APIs and a live 7-mode `✦ Quant` Studio right inside the chart.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-quant--desk--os.netlify.app-38bdf8?style=for-the-badge)](https://quant-desk-os.netlify.app)
[![License: MIT](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)](LICENSE)
[![Zero CDNs](https://img.shields.io/badge/Dependencies-Zero%20CDNs-eab308?style=for-the-badge)](#-architecture)
[![Deploy to Netlify](https://www.netlify.com/img/deploy/button.svg)](https://app.netlify.com/start/deploy?repository=https://github.com/donny001/quant-desk-os)

**[Launch Equity Desk OS 7.5](https://quant-desk-os.netlify.app/equity)** · **[Launch MCX Commodity Desk 1.1](https://quant-desk-os.netlify.app/commodity)** · **[Master Excel (.xlsx)](https://quant-desk-os.netlify.app/Desk_OS_Master_Research.xlsx)**

</div>

---

## Why Quant Desk OS?

Most free retail trading dashboards either hide their assumptions, force fake "BUY NOW" signals, or lock basic backtesting behind paid credits. **Quant Desk OS** combines institutional risk-first design with complete transparency:

- **Two Dedicated Terminals:**
  - **Equity Desk OS 7.5** (`/equity`) — 218 NSE F&amp;O stocks, OI buildup, delivery %, Top-5 V2 6-check cards, López de Prado meta-labeling &amp; MAE/MFE stop calibration, live Google News RSS marquee, live 3-Agent Desk synthesis, and live position sizer (`0.5%` Simons default).
  - **MCX Commodity Desk 1.1** (`/commodity`) — Gold, Silver, WTI/Brent Crude, Natural Gas, Copper &amp; DXY with live CBIC 15% ex-GST landed INR parity, Gold/Silver ratio, lot-multiplier sizer, live news marquee, and tender-week alerts.
- **Live Cloud Backend (Netlify Serverless Functions, 0 paid APIs):**
  - `/api/live` — Live Yahoo Finance quotes (13 benchmarks + active NSE stock) + CBIC 15% Gold/Silver parity + IST market clocks + live Expert Analysis card (auto-polls every 20s).
  - `/api/news` — Live Google News RSS proxy (bypasses CORS) with bullish/bearish keyword tilt, cached 5 min at Edge.
  - `/api/agents` — Live 3-Agent synthesis (`RESEARCH`, `ANALYSIS`, `CHART`) combining live macro quotes &amp; news tilt.
  - `/api/health` — Live function &amp; clock health endpoint.
  - `.github/workflows/daily-refresh.yml` — Free weekday cron refreshing `public/live_snapshot.json` at 4:00 PM IST.
- **TradingView-Style Canvas Charting (Vanilla JS, 0 CDNs):**
  - Candles / Hollow / Line / Area, crosshair with floating **price &amp; date pills**, wheel zoom, drag pan, Trendline, Fibonacci retracement, Horizontal Level, Measure/Ruler, **OHLC Magnet snap**, Draw Lock, and persistent `localStorage` drawings.
  - Sub-panes: **Volume**, **RSI(14)**, **RSI(2)**, and **MACD(12,26,9)**.
- **Live 7-Mode `✦ Quant` Studio (`vela_quant_ui.py`):**
  1. **My chart** — Live OHLC snapshot, MA stack, ATR(14), RSI(2)/RSI(14), S20/R20, 80% 10-day cone, and active overlay pills.
  2. **Indicator** — One-click live chart toggles: `EMA 9/20`, `SMA 50`, `BB(20,2)`, `S20/R20`, `80% Cone`, **`Supertrend (10,3)`**, **`Donchian (20)`**, **`Keltner (20,1.5)`**, and **`Rolling VWAP`** + synced **Pine Script® v6** export.
  3. **Strategy** — One-click live execution of **7 strict causal strategies** (`RSI(2)<10/15/25`, `9 EMA Pullback`, `10d Breakout`, `BB(20,1.8) Reclaim`, `Supertrend Flip`) drawing **buy (`▲ B`) &amp; exit arrows**, dashed trade connectors, active hard Stop-Loss line, inline **SVG equity curve**, and trade log.
  4. **Backtest agent loop** — 2-step **Propose Plan → Run 14 Iterations** (`7 strategies × 2 ATR stops`) with **In-Sample (65%) / Out-of-Sample Holdout (35%)** split, realistic round-trip costs (`0.10%` commodity / `0.20%` equity), and one-click `Apply` on every row.
  5. **Brainstorm** — Type any idea (e.g. `"supertrend 3 atr 12 days"`) or click one of 4 single-variable hypothesis cards to parse, backtest, and draw straight onto the chart.
  6. **Fix my code** — Static linter for Pine Script® v4→v6 and Python catching look-ahead leaks (`lookahead_on`, `.shift(-k)`), deprecated `study()`, unprefixed `ta.*`, and missing exits.
  7. **From a screenshot** — Upload / drag-drop / `Ctrl+V` preview generating a structured Pine v6 conversion prompt.
- **Interactive Isometric Hairline Figures:**
  - [Risk-Scale](https://quant-desk-os.netlify.app/hairline-risk-scale.html) · [Vol-Cone](https://quant-desk-os.netlify.app/hairline-vol-cone.html) · [Regime-Gate](https://quant-desk-os.netlify.app/hairline-regime-gate.html)

---

## Honest Quantitative Benchmarks (Zero Hype)

| Metric (All 218 NSE F&amp;O, 0.20% RT Cost) | N | Win % | Avg / Trade | Profit Factor |
|---|---:|---:|---:|---:|
| **V2 6-Check (All History)** | 1,269 | **72.6%** | **+1.75%** | **2.62** |
| V2 6-Check (179 Never-Tested Stocks) | 1,236 | 72.6% | +1.79% | 2.70 |
| Out-of-Sample (Jul 2024 – Dec 2026) | 644 | 68.0% | +0.84% | 1.61 |
| **Meta-Labeled OOS (Embargoed, P ≥ 0.70)** | — | **70.6%** | **+1.21%** | **2.02** |
| **2026 Regime Decay (Honest Check)** | — | **59.5%** | **−0.09%** | **0.96** |

> **Why report 2026 decay?** Edge drifts. Because 2026 V2 dipped to `PF 0.96`, `0.25×` Quarter-Kelly throttles live sizing to **`0.00%`** (paper-only until 50 closed forward trades). Standalone candlesticks across 259,147 NSE stock-days remain near coin-flip rates (`50.9%–52.2%`).

---

## Architecture

```mermaid
flowchart LR
  A["Local Python Servers\n(desk_server.py :8830\ncommodity_server.py :8835)"] --> B["15s SSE Live Quotes\n+ SQLite RSS News Cache"]
  C["vela_quant_ui.py\n(7-Mode Quant Engine)"] --> D["desk_v7.html\n(Equity Desk OS 7.5)"]
  C --> E["commodity_desk.html\n(MCX Commodity Desk 1.1)"]
  D --> F["Static Hosting\n(Netlify Free Tier)"]
  E --> F
  G["index.html + netlify.toml\n+ Hairline Figures + .xlsx"] --> F
```

## Run Locally (Full Live Streaming Mode)

```bash
git clone https://github.com/donny001/quant-desk-os.git
cd quant-desk-os

# Equity Desk OS 7.5 (SSE 15s live quotes + RSS news cache)
python3 desk_server.py          # → http://127.0.0.1:8830/

# MCX Commodity Desk 1.1
python3 commodity_server.py     # → http://127.0.0.1:8835/
```

On `localhost` / `127.0.0.1`, both terminals automatically use local 15s SSE quote streaming and SQLite-cached RSS news. On **Netlify**, they automatically connect to the deployed `/api/live`, `/api/news`, `/api/agents`, and `/api/health` serverless functions — zero PC required — while keeping 100% of the charts, drawing tools, and `✦ Quant` engine live in-browser.

---

## Disclaimer

**Educational research software only — NOT SEBI-registered investment advice.** Jim Simons' Quant OS is independent open-source software (not affiliated with Renaissance Technologies), strictly read-only, and never places orders. Futures, options, and commodity trading involve substantial risk of loss that can exceed posted margin. Always consult a qualified, registered financial advisor before acting on any market data.

## Author

**Aditya Singh** — Principal Data Engineer → AI Systems Engineer (*10+ years building production data pipelines, market infrastructure, and institutional-grade dashboards*).

If this project helped your quant research, please **star ⭐ the repo**, fork it, and share it with fellow engineers and traders!

## License

[MIT](LICENSE)
