"""Shared Vela-style `✦ Quant` Studio Drawer & Vertical Right Drawing Rail (Live On-Chart Engine).

Features that EXECUTE LIVE directly on both `commodity_desk.html` and `desk_v7.html`:
  - My chart:            Live snapshot + active indicators/strategy pill
  - Indicator:           ONE-CLICK Apply/Remove indicators right on the canvas:
                         EMA9, EMA20, SMA50, BB(20,2), S20/R20, 80% Cone + NEW Supertrend(10,3),
                         Donchian(20), Keltner(20,1.5), Rolling VWAP + matching Pine Script v6
  - Strategy:            ONE-CLICK Apply/Clear 7 real causal strategies (next-bar-open entry,
                         hard ATR stop, realistic RT costs) with LIVE chart Buy/Exit arrows,
                         active Stop-Loss line, SVG Equity Curve, Trade Log + Pine Script v6
  - Backtest agent loop: 14-iteration IS (65%) / OOS (35%) autonomous sweep with ONE-CLICK
                         `Apply` on EVERY row + optional Auto-Apply Best OOS
  - Fix my code:         Pine Script v4->v6 & Python static linter (1-based line numbers)
  - From a screenshot:   Upload / drag-drop / Ctrl+V preview + copy-ready Pine v6 prompt
  - Brainstorm:          Natural-language idea prompt box (parses & executes live on chart!)
                         + 4 single-variable hypothesis cards with `Run & Apply on Chart`

All local execution uses 0 paid credits and strict causal rules (no look-ahead).
Server-side Vela Pine v6 cloud loops unlock once LuxAlgo OAuth is signed in via Plugins Manager.
"""
from __future__ import annotations

VELA_CSS = r"""
  /* ===== Vela Right Rail & Collapsible Quant Studio (Live Engine) ===== */
  body.has-vrail { padding-right: 46px; }
  header { padding-right: 58px; }
  .v-rail {
    position: fixed; top: 0; right: 0; bottom: 0; width: 46px; z-index: 95;
    background: #080b10; border-left: 1px solid #1c2635;
    display: flex; flex-direction: column; align-items: center;
    padding: 8px 4px; gap: 5px; user-select: none;
  }
  .vr-quant-btn {
    width: 38px; padding: 6px 2px 5px; border-radius: 9px; border: 1px solid rgba(255,255,255,.16);
    background: linear-gradient(180deg, rgba(255,255,255,.10), rgba(255,255,255,.04));
    color: #f4f7fb; cursor: pointer; display: flex; flex-direction: column; align-items: center; gap: 2px;
    font-size: 9px; font-weight: 800; letter-spacing: .01em; transition: .15s;
  }
  .vr-quant-btn:hover, .vr-quant-btn.open {
    border-color: rgba(234,179,8,.65); color: #fef08a;
    background: linear-gradient(180deg, rgba(234,179,8,.22), rgba(56,189,248,.10));
    box-shadow: 0 0 12px rgba(234,179,8,.18);
  }
  .vr-sep { width: 24px; height: 1px; background: #1e293b; margin: 3px 0; }
  .vr-btn {
    width: 34px; height: 34px; border-radius: 8px; border: 1px solid transparent;
    background: transparent; color: #94a3b8; cursor: pointer;
    display: grid; place-items: center; transition: .12s; padding: 0; position: relative;
  }
  .vr-btn:hover { background: #131b26; color: #f1f5f9; border-color: #253347; }
  .vr-btn.active { background: #eef2f7; color: #090d14; border-color: #eef2f7; }
  .vr-btn.mag-on { background: rgba(56,189,248,.18); color: #38bdf8; border-color: rgba(56,189,248,.55); }
  .vr-btn.lock-on { background: rgba(245,158,11,.18); color: #f59e0b; border-color: rgba(245,158,11,.55); }
  .vr-btn svg { width: 17px; height: 17px; stroke: currentColor; fill: none; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }

  .q-drawer {
    position: fixed; top: 0; right: 46px; bottom: 0; width: 432px; max-width: calc(100vw - 46px);
    background: #0d1117; border-left: 1px solid #222e40; z-index: 90;
    display: flex; flex-direction: column;
    transform: translateX(104%); transition: transform .22s cubic-bezier(.22,.9,.32,1);
    box-shadow: -14px 0 36px rgba(0,0,0,.55);
  }
  .q-drawer.open { transform: translateX(0); }
  .q-head {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding: 11px 14px; border-bottom: 1px solid #1e2836; background: #090d12;
  }
  .q-title { display: flex; align-items: center; gap: 7px; font-weight: 800; font-size: 13.5px; color: #f8fafc; }
  .q-close {
    width: 28px; height: 28px; border-radius: 7px; border: 1px solid #243041; background: #121923;
    color: #94a3b8; cursor: pointer; font-size: 16px; line-height: 1; display: grid; place-items: center;
  }
  .q-close:hover { color: #f8fafc; border-color: #38bdf8; }

  .q-mode-bar { padding: 10px 14px 8px; border-bottom: 1px solid #1a2330; position: relative; }
  .q-mode-trigger {
    width: 100%; display: flex; align-items: center; justify-content: space-between; gap: 8px;
    background: #141a23; border: 1px solid #283548; border-radius: 10px;
    color: #f1f5f9; padding: 8px 11px; font-size: 12.5px; font-weight: 700; cursor: pointer;
  }
  .q-mode-trigger:hover { border-color: #38bdf8; }
  .q-mode-left { display: flex; align-items: center; gap: 8px; }
  .q-menu {
    position: absolute; left: 14px; right: 14px; top: 52px; z-index: 12;
    background: #14171c; border: 1px solid #2d3542; border-radius: 12px;
    padding: 6px; box-shadow: 0 18px 42px rgba(0,0,0,.72);
    display: none; flex-direction: column; gap: 2px;
  }
  .q-menu.open { display: flex; }
  .q-menu-item {
    width: 100%; display: flex; align-items: center; gap: 10px;
    padding: 9px 10px; border-radius: 8px; border: 0; background: transparent;
    color: #d8dee9; font-size: 12.5px; font-weight: 600; cursor: pointer; text-align: left;
  }
  .q-menu-item:hover, .q-menu-item.active { background: #222832; color: #ffffff; }
  .q-menu-item svg { width: 16px; height: 16px; color: #94a3b8; stroke: currentColor; fill: none; stroke-width: 1.8; flex-shrink: 0; }
  .q-menu-item.active svg { color: #eab308; }

  .q-body { flex: 1; overflow-y: auto; padding: 12px 14px; display: flex; flex-direction: column; gap: 10px; font-size: 12px; }
  .q-card { background: #121821; border: 1px solid #202b3b; border-radius: 10px; padding: 10px 11px; }
  .q-card h3 { font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: .04em; color: #cbd5e1; margin-bottom: 6px; display: flex; justify-content: space-between; align-items: center; gap: 6px; }
  .q-kv { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; font-size: 11px; }
  .q-kv div { background: #090d12; border: 1px solid #1b2432; border-radius: 7px; padding: 5px 8px; }
  .q-kv span { display: block; font-size: 9.5px; color: #64748b; }
  .q-kv strong { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; color: #f1f5f9; }
  .q-ind-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .q-ind-btn {
    background: #090d12; border: 1px solid #243041; color: #94a3b8;
    padding: 7px 8px; border-radius: 8px; font-size: 11px; font-weight: 700; cursor: pointer;
    display: flex; align-items: center; justify-content: space-between; text-align: left; transition: .12s;
  }
  .q-ind-btn:hover { border-color: #38bdf8; color: #e2e8f0; }
  .q-ind-btn.on { background: rgba(56,189,248,.14); border-color: rgba(56,189,248,.6); color: #f8fafc; }
  .q-ind-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; margin-right: 5px; flex-shrink: 0; }
  .q-code {
    width: 100%; background: #070a0f; border: 1px solid #1e293b; border-radius: 8px;
    color: #dbeafe; font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 10.5px; line-height: 1.45; padding: 9px; overflow-x: auto; white-space: pre;
    max-height: 220px; overflow-y: auto;
  }
  .q-textarea, .q-input {
    width: 100%; background: #070a0f; border: 1px solid #283548;
    border-radius: 8px; color: #e2e8f0; font-size: 11.5px; padding: 8px;
  }
  .q-textarea { min-height: 135px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; line-height: 1.42; resize: vertical; }
  .q-btn-row { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }
  .q-btn {
    background: #18212e; border: 1px solid #2a394f; color: #e2e8f0;
    padding: 6px 10px; border-radius: 8px; font-size: 11px; font-weight: 700; cursor: pointer;
    display: inline-flex; align-items: center; gap: 5px;
  }
  .q-btn:hover { border-color: #38bdf8; color: #fff; }
  .q-btn.primary { background: rgba(234,179,8,.16); border-color: rgba(234,179,8,.55); color: #fde047; }
  .q-btn.primary:hover { background: rgba(234,179,8,.26); }
  .q-btn.go { background: rgba(34,197,94,.16); border-color: rgba(34,197,94,.55); color: #4ade80; }
  .q-btn.danger { background: rgba(239,68,68,.13); border-color: rgba(239,68,68,.45); color: #fca5a5; }
  .q-btn.mini { padding: 3px 6px; font-size: 10px; border-radius: 6px; }
  .q-select {
    background: #090d12; border: 1px solid #283548; color: #e2e8f0;
    border-radius: 7px; padding: 5px 7px; font-size: 11px; font-weight: 600;
  }
  .q-tbl { width: 100%; border-collapse: collapse; font-size: 10.2px; }
  .q-tbl th, .q-tbl td { padding: 4px 4px; border-bottom: 1px solid #1b2432; text-align: left; font-variant-numeric: tabular-nums; }
  .q-tbl th { color: #64748b; font-size: 9px; text-transform: uppercase; }
  .q-tbl tr.pass-row { background: rgba(34,197,94,.07); }
  .q-tbl tr.active-row { background: rgba(234,179,8,.12); outline: 1px solid rgba(234,179,8,.45); }
  .q-active-banner {
    background: linear-gradient(90deg, rgba(34,197,94,.14), rgba(56,189,248,.10));
    border: 1px solid rgba(34,197,94,.45); border-radius: 9px; padding: 7px 10px;
    display: flex; align-items: center; justify-content: space-between; gap: 6px; font-size: 11px;
  }
  .q-issue { padding: 6px 8px; border-radius: 7px; margin-bottom: 5px; font-size: 11px; line-height: 1.38; border-left: 3px solid #64748b; background: #090d12; }
  .q-issue.err { border-left-color: #ef4444; }
  .q-issue.warn { border-left-color: #f59e0b; }
  .q-issue.ok { border-left-color: #22c55e; }
  .q-drop {
    border: 1.5px dashed #334155; border-radius: 10px; padding: 15px 12px;
    text-align: center; cursor: pointer; background: #090d12; color: #94a3b8; transition: .15s;
  }
  .q-drop:hover, .q-drop.dragover { border-color: #38bdf8; color: #e2e8f0; background: rgba(56,189,248,.06); }
  .q-drop img { max-width: 100%; max-height: 165px; border-radius: 7px; margin-top: 8px; border: 1px solid #243041; }
  .q-eq-wrap { background: #080c12; border: 1px solid #1b2432; border-radius: 8px; padding: 6px; margin-top: 7px; }
  .q-foot {
    border-top: 1px solid #1c2635; padding: 10px 14px; background: #090d12;
    display: flex; flex-direction: column; gap: 6px;
  }
  .q-try-pill {
    width: 100%; display: flex; align-items: center; justify-content: space-between;
    padding: 8px 12px; border-radius: 99px; background: #141921; border: 1px solid #2b3545;
    color: #e2e8f0; font-size: 11.5px; font-weight: 700; cursor: pointer;
  }
  .q-try-pill:hover { border-color: #eab308; color: #fef08a; }
  .q-note { font-size: 10px; color: #64748b; line-height: 1.35; text-align: center; }
  @media(max-width:720px){ .q-drawer { width: calc(100vw - 46px); } }

  /* ===== Agent Wave Unified Theme + 3 Variations + Smooth Micro-Interactions ===== */
  :root, html[data-theme="obsidian"] {
    --bg: #000000; --panel: rgba(255,255,255,0.032); --card: rgba(255,255,255,0.048); --card-hi: rgba(255,255,255,0.09);
    --line: rgba(255,255,255,0.11); --line-hi: rgba(255,255,255,0.24);
    --text: #f7f7f7; --muted: #9a9a9a; --dim: #6f6f6f;
    --font: "Inter", ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  }
  html[data-theme="graphite"] {
    --bg: #0b0d12; --panel: #12151c; --card: #181c26; --card-hi: #212735;
    --line: #262d3c; --line-hi: #3a455b;
    --text: #eef1f6; --muted: #9ba5b8; --dim: #6b768b;
  }
  html[data-theme="paper"] {
    --bg: #f4f3ef; --panel: #ffffff; --card: #f8f7f4; --card-hi: #eeece6;
    --line: rgba(17,17,17,0.12); --line-hi: rgba(17,17,17,0.26);
    --text: #111111; --muted: #525252; --dim: #737373;
    --bull: #15803d; --bear: #b91c1c; --warn: #b45309; --info: #0369a1; --gold: #a16207;
  }
  html, body {
    background: var(--bg) !important; color: var(--text) !important;
    transition: background-color .18s cubic-bezier(.22,1,.36,1), color .18s ease;
    -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale;
  }
  .box, .pcard, .ncard, .verdict-card, header, .v-rail, .q-drawer, .q-head, .q-foot, .q-card {
    transition: background-color .18s cubic-bezier(.22,1,.36,1), border-color .18s ease, color .18s ease, transform .22s cubic-bezier(.22,1,.36,1), box-shadow .24s ease;
  }
  body::before {
    content: ""; position: fixed; inset: 0; z-index: 999; pointer-events: none; opacity: 0.04;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
  }
  html[data-theme="paper"] body::before { opacity: 0.015; }
  html[data-theme="paper"] header { background: rgba(244,243,239,0.92) !important; border-bottom-color: var(--line) !important; }
  html[data-theme="paper"] .chart-wrap, html[data-theme="paper"] main > .box[style*="090e15"] {
    background: #0a0c11 !important; color: #f1f5f9 !important; border-color: #1f2937 !important;
  }
  html[data-theme="paper"] .chart-wrap .tog, html[data-theme="paper"] main > .box[style*="090e15"] .tog {
    background: #141923; color: #cbd5e1; border-color: #283345;
  }
  html[data-theme="paper"] .v-rail { background: #eae8e1; border-left-color: rgba(17,17,17,0.14); }
  html[data-theme="paper"] .vr-btn { color: #404040; }
  html[data-theme="paper"] .vr-btn:hover { background: #ddd9cf; color: #111; }
  html[data-theme="paper"] .vr-btn.active { background: #111; color: #fff; border-color: #111; }
  html[data-theme="paper"] .vr-quant-btn { background: #111; color: #fff; border-color: #111; }
  html[data-theme="obsidian"] header { background: rgba(0,0,0,0.82) !important; backdrop-filter: blur(18px) !important; }
  html[data-theme="obsidian"] .v-rail { background: #000000; border-left-color: rgba(255,255,255,0.11); }
  html[data-theme="obsidian"] .q-drawer { background: #060606; border-left-color: rgba(255,255,255,0.14); }
  html[data-theme="obsidian"] .q-head, html[data-theme="obsidian"] .q-foot { background: #000000; border-color: rgba(255,255,255,0.10); }
  html[data-theme="obsidian"] .q-card { background: rgba(255,255,255,0.035); border-color: rgba(255,255,255,0.11); }
  html[data-theme="obsidian"] .logo { background: linear-gradient(135deg,#ffffff,#8c8c8c) !important; color: #050505 !important; }
  html[data-theme="obsidian"] .box, html[data-theme="obsidian"] .verdict-card, html[data-theme="obsidian"] .pcard, html[data-theme="obsidian"] .ncard {
    backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
  }
  html[data-theme="obsidian"] h1 { font-weight: 600; letter-spacing: -0.035em; }

  /* Theme Switcher Dots inside right rail (positioned below Reset, clear of bottom badge) */
  .vr-themes { margin-top: 8px; display: flex; flex-direction: column; align-items: center; gap: 8px; padding-top: 10px; border-top: 1px solid rgba(148,163,184,0.22); width: 28px; }
  .vr-tdot {
    width: 18px; height: 18px; border-radius: 50%; cursor: pointer; padding: 0;
    border: 1.5px solid rgba(255,255,255,0.35);
    transition: transform .22s cubic-bezier(.22,1,.36,1), box-shadow .22s ease, border-color .22s ease;
  }
  .vr-tdot:hover { transform: scale(1.18); }
  .vr-tdot.active { border-color: #eab308; box-shadow: 0 0 0 2px rgba(234,179,8,0.38); transform: scale(1.14); }
  .vr-tdot[data-theme-pick="obsidian"] { background: #000000; }
  .vr-tdot[data-theme-pick="graphite"] { background: linear-gradient(135deg,#181c26,#4b5563); }
  .vr-tdot[data-theme-pick="paper"]    { background: #f4f3ef; border-color: rgba(17,17,17,0.45); }

  /* Smooth universal motion & tactile press feedback on every button/card/tab */
  .btn, .tog, .btab, .pcard, .ncard, .vr-btn, .vr-quant-btn, .q-btn, .q-ind-btn, .q-menu-item, .q-close, .q-try-pill, .q-mode-trigger {
    transition: transform .22s cubic-bezier(.22,1,.36,1), background-color .24s ease, border-color .24s ease, color .22s ease, box-shadow .28s ease, opacity .2s ease !important;
  }
  .btn, .q-btn, .vr-quant-btn { position: relative; overflow: hidden; }
  .btn::after {
    content: ""; position: absolute; inset: 0; pointer-events: none;
    background: linear-gradient(115deg, transparent 22%, rgba(255,255,255,0.22) 50%, transparent 78%);
    transform: translateX(-130%); transition: transform .62s cubic-bezier(.22,1,.36,1);
  }
  .btn:hover::after { transform: translateX(130%); }
  .btn:active, .tog:active, .btab:active, .vr-btn:active, .vr-quant-btn:active, .q-btn:active, .q-ind-btn:active, .q-menu-item:active, .q-try-pill:active {
    transform: scale(0.955) !important;
  }
  .pcard:hover { transform: translateY(-3px) !important; box-shadow: 0 10px 24px rgba(0,0,0,0.34); }
  .ncard:hover { transform: translateX(2px); }
  .btab.active { transform: translateY(-1px); }
  .bpane.active, .q-menu.open { animation: qViewIn .32s cubic-bezier(.16,1,.3,1) both; }
  #qBody > * { animation: qViewIn .30s cubic-bezier(.16,1,.3,1) both; }
  @keyframes qViewIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }
  @media(prefers-reduced-motion:reduce) {
    *, *::before, *::after { transition: none !important; animation: none !important; }
    body::before { display: none; }
  }
"""

VELA_HTML = r"""
<nav class="v-rail" id="vRail" aria-label="Chart drawing and Quant tools">
  <button class="vr-quant-btn" id="vrQuantBtn" title="Toggle Quant Studio (7 Live Modes)">
    <span style="font-size:14px;line-height:1">✦</span>
    <span>Quant</span>
  </button>
  <div class="vr-sep"></div>
  <button class="vr-btn active" data-rail-tool="cross" title="Crosshair / Pan">
    <svg viewBox="0 0 24 24"><path d="M5 3l14 9-6 1.5L10.5 20z"/></svg>
  </button>
  <button class="vr-btn" data-rail-tool="trend" title="Trendline">
    <svg viewBox="0 0 24 24"><line x1="4" y1="20" x2="20" y2="4"/><circle cx="5" cy="19" r="1.5"/><circle cx="19" cy="5" r="1.5"/></svg>
  </button>
  <button class="vr-btn" data-rail-tool="fib" title="Fibonacci Retracement">
    <svg viewBox="0 0 24 24"><line x1="3" y1="5" x2="21" y2="5"/><line x1="3" y1="10" x2="21" y2="10"/><line x1="3" y1="15" x2="21" y2="15"/><line x1="3" y1="20" x2="21" y2="20"/></svg>
  </button>
  <button class="vr-btn" data-rail-tool="hline" title="Horizontal Price Level">
    <svg viewBox="0 0 24 24"><line x1="3" y1="12" x2="21" y2="12"/><circle cx="12" cy="12" r="2"/></svg>
  </button>
  <button class="vr-btn" data-rail-tool="ruler" title="Measure / Ruler (% & bars)">
    <svg viewBox="0 0 24 24"><rect x="3" y="9" width="18" height="6" rx="1" transform="rotate(-45 12 12)"/></svg>
  </button>
  <div class="vr-sep"></div>
  <button class="vr-btn" id="vrClearBtn" title="Erase all drawings for this symbol">
    <svg viewBox="0 0 24 24"><path d="M20 20H7L3 16c-.6-.6-.6-1.4 0-2l9.5-9.5c.6-.6 1.4-.6 2 0l5.5 5.5c.6.6.6 1.4 0 2L12 20"/><path d="M8.5 11.5l5 5"/></svg>
  </button>
  <button class="vr-btn" id="vrMagnetBtn" title="Magnet Mode: snap cursor & drawings to candle OHLC">
    <svg viewBox="0 0 24 24"><path d="M6 4v7a6 6 0 0 0 12 0V4"/><line x1="6" y1="8" x2="10" y2="8"/><line x1="14" y1="8" x2="18" y2="8"/><path d="M10 4v7a2 2 0 0 0 4 0V4"/></svg>
  </button>
  <button class="vr-btn" id="vrLockBtn" title="Lock drawings (prevent accidental edits/clear)">
    <svg viewBox="0 0 24 24"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>
  </button>
  <button class="vr-btn" id="vrResetBtn" title="Reset chart zoom & pan">
    <svg viewBox="0 0 24 24"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg>
  </button>
  <div class="vr-themes" aria-label="Theme variations">
    <button class="vr-tdot" data-theme-pick="obsidian" title="Theme: Obsidian (Agent Wave Pure Black)"></button>
    <button class="vr-tdot" data-theme-pick="graphite" title="Theme: Graphite (Institutional Slate)"></button>
    <button class="vr-tdot" data-theme-pick="paper" title="Theme: Paper (Daylight Editorial)"></button>
  </div>
</nav>

<aside class="q-drawer" id="qDrawer" aria-label="Quant Studio">
  <div class="q-head">
    <div class="q-title">
      <span style="color:#eab308">✦</span>
      <span>Quant</span>
      <span class="pill p-info mono" id="qSymBadge" style="font-size:10px">—</span>
    </div>
    <button class="q-close" id="qCloseBtn" title="Close Quant Studio">×</button>
  </div>

  <div class="q-mode-bar">
    <button class="q-mode-trigger" id="qModeBtn" aria-expanded="false">
      <span class="q-mode-left" id="qModeLabel">My chart</span>
      <span style="color:#64748b">▾</span>
    </button>
    <div class="q-menu" id="qMenu" role="menu"></div>
  </div>

  <div class="q-body" id="qBody"></div>

  <div class="q-foot">
    <button class="q-try-pill" id="qTryLoopBtn">
      <span>⇄ Try <strong>Backtest agent loop</strong></span>
      <span style="color:#64748b">→</span>
    </button>
    <div class="q-note">
      Indicators, strategies, brainstorming &amp; loops run <strong>live on chart</strong> (0 credits).<br/>
      Cloud Pine v6 loops unlock after <strong>LuxAlgo OAuth</strong> sign-in.
    </div>
  </div>
</aside>
"""

VELA_JS = r"""
/* ===== Vela Quant Studio — LIVE On-Chart Indicator, Strategy, Brainstorm & Loop Engine ===== */
(function () {
  const MODES = [
    { id: "chart",      label: "My chart",             icon: `<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M3 7V5a2 2 0 0 1 2-2h2M17 3h2a2 2 0 0 1 2 2v2M21 17v2a2 2 0 0 1-2 2h-2M7 21H5a2 2 0 0 1-2-2v-2"/></svg>` },
    { id: "indicator",  label: "Indicator",            icon: `<svg viewBox="0 0 24 24"><path d="M3 3v18h18"/><path d="M7 15l4-5 4 3 5-7"/></svg>` },
    { id: "strategy",   label: "Strategy",             icon: `<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/><line x1="12" y1="2" x2="12" y2="5"/><line x1="12" y1="19" x2="12" y2="22"/></svg>` },
    { id: "loop",       label: "Backtest agent loop",  icon: `<svg viewBox="0 0 24 24"><path d="M17 2l4 4-4 4"/><path d="M3 11V9a3 3 0 0 1 3-3h15"/><path d="M7 22l-4-4 4-4"/><path d="M21 13v2a3 3 0 0 1-3 3H3"/></svg>` },
    { id: "fix",        label: "Fix my code",          icon: `<svg viewBox="0 0 24 24"><path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L4 17v3h3l5.3-5.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.5-2.5z"/></svg>` },
    { id: "screenshot", label: "From a screenshot",    icon: `<svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8.5" cy="9.5" r="1.5"/><path d="M21 15l-5-5L5 20"/></svg>` },
    { id: "brainstorm", label: "Brainstorm",           icon: `<svg viewBox="0 0 24 24"><path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.2 1 2v.3h6v-.3c0-.8.4-1.5 1-2A7 7 0 0 0 12 2z"/></svg>` },
  ];

  const EXTRA_INDS = [
    { key: "supertrend", label: "Supertrend (10,3)", color: "#22c55e" },
    { key: "donchian",   label: "Donchian (20)",     color: "#f97316" },
    { key: "keltner",    label: "Keltner (20,1.5)",  color: "#ec4899" },
    { key: "vwap",       label: "Rolling VWAP",      color: "#eab308" },
  ];

  const RULES = [
    { id: "rsi2_10",    label: "RSI(2)<10 Dip",       desc: "V2 mean-reversion dip: enter next open when RSI(2)<10; exit RSI(2)>70 or max hold / hard SL." },
    { id: "rsi2_15",    label: "RSI(2)<15 Dip",       desc: "Slightly looser RSI(2)<15 pullback; exit RSI(2)>70 or max hold / hard SL." },
    { id: "rsi2_25",    label: "RSI(2)<25 Dip",       desc: "Higher-frequency RSI(2)<25 dip; more signals, watch OOS expectancy after costs." },
    { id: "ema9_pb",    label: "9 EMA Pullback",      desc: "Slope Δ3>0 and EMA9>EMA20; touch EMA9 and close ≥EMA9; target 1.5R or hard SL." },
    { id: "bo10",       label: "10d Breakout",        desc: "Close above prior 10-bar high; target 1.8R or hard SL / max hold." },
    { id: "bb_reclaim", label: "BB(20,1.8) Reclaim",  desc: "Wick below lower Bollinger band then bullish close; exit RSI(2)>70 or hard SL." },
    { id: "st_flip",    label: "Supertrend Flip",     desc: "Fresh Supertrend(10,3) bearish→bullish flip; exit on flip down, max hold, or hard SL." },
  ];

  let qOpen = false;
  let qMode = "chart";
  let magnetOn = false;
  let lockOn = false;
  let autoApplyBest = true;

  // Draft strategy editor state
  let draftRule = "rsi2_10";
  let draftSl = 3.0;
  let draftHold = 10;

  // Applied live-on-chart state (persisted per symbol!)
  let activeExtras = { supertrend: false, donchian: false, keltner: false, vwap: false };
  let appliedStrat = null; // { ruleId, label, slMult, maxHold, stats, trades, costPct, sym }

  let lastPlan = null;
  let lastLoopRes = null;
  let shotDataUrl = "";
  let shotMeta = "";
  let fixerCode = "";
  let fixerRes = null;
  let brainPrompt = "";
  let brainMsg = "";
  let loadedSym = "";

  const escQ = s => String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
  const copyTxt = (txt, btn) => {
    const done = () => { if (!btn) return; const o = btn.textContent; btn.textContent = "Copied ✓"; setTimeout(() => { btn.textContent = o; }, 1400); };
    try { if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(txt).then(done).catch(() => fallbackCopy(txt, done)); return; } } catch (_) {}
    fallbackCopy(txt, done);
  };
  const fallbackCopy = (txt, cb) => {
    try { const ta = document.createElement("textarea"); ta.value = txt; ta.style.position = "fixed"; ta.style.opacity = "0"; document.body.appendChild(ta); ta.select(); document.execCommand("copy"); document.body.removeChild(ta); } catch (_) {}
    if (cb) cb();
  };

  const lsGet = k => { try { return JSON.parse(localStorage.getItem(k) || "null"); } catch (_) { return null; } };
  const lsSet = (k, v) => { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, JSON.stringify(v)); } catch (_) {} };

  function getHost() { return window.__VELA_HOST__ || null; }
  function getHostData() { const h = getHost(); return (h && h.getSymbolData) ? h.getSymbolData() : null; }
  function redrawHost() { const h = getHost(); if (h && h.redraw) h.redraw(); }

  function loadPersistedForSym(d) {
    if (!d || !d.sym || d.sym === loadedSym) return;
    loadedSym = d.sym;
    const indS = lsGet("q_ind_" + d.sym);
    activeExtras = {
      supertrend: !!(indS && indS.supertrend),
      donchian: !!(indS && indS.donchian),
      keltner: !!(indS && indS.keltner),
      vwap: !!(indS && indS.vwap),
    };
    const stS = lsGet("q_strat_" + d.sym);
    if (stS && stS.ruleId) {
      appliedStrat = executeStrategy(d, stS.ruleId, stS.slMult || 3.0, stS.maxHold || 10);
      draftRule = stS.ruleId; draftSl = stS.slMult || 3.0; draftHold = stS.maxHold || 10;
    } else {
      appliedStrat = null;
    }
  }

  /* ===== Technical Indicator Engines (Strict Causal) ===== */
  function calcRsi(closes, p) {
    const out = Array(closes.length).fill(null);
    let g = 0, l = 0;
    for (let i = 1; i < closes.length; i++) {
      const d = closes[i] - closes[i - 1], gn = Math.max(0, d), ls = Math.max(0, -d);
      if (i <= p) { g += gn; l += ls; if (i === p) { g /= p; l /= p; out[i] = l === 0 ? 100 : 100 - 100 / (1 + g / l); } }
      else { g = (g * (p - 1) + gn) / p; l = (l * (p - 1) + ls) / p; out[i] = l === 0 ? 100 : 100 - 100 / (1 + g / l); }
    }
    return out;
  }

  function calcAtr(bars, p) {
    const out = Array(bars.length).fill(null);
    let sum = 0;
    for (let i = 0; i < bars.length; i++) {
      const pc = i > 0 ? bars[i - 1][4] : bars[i][1];
      const tr = Math.max(bars[i][2] - bars[i][3], Math.abs(bars[i][2] - pc), Math.abs(bars[i][3] - pc));
      if (i < p) { sum += tr; if (i === p - 1) out[i] = sum / p; }
      else { out[i] = (out[i - 1] * (p - 1) + tr) / p; }
    }
    return out;
  }

  function calcSupertrend(bars, period, mult) {
    const n = bars.length, atr = calcAtr(bars, period || 10);
    const st = Array(n).fill(null), dir = Array(n).fill(0);
    let prevUp = 0, prevDn = 0, prevDir = 1;
    for (let i = 0; i < n; i++) {
      if (atr[i] == null) continue;
      const hl2 = (bars[i][2] + bars[i][3]) / 2;
      let up = hl2 - mult * atr[i];
      let dn = hl2 + mult * atr[i];
      const pc = i > 0 ? bars[i - 1][4] : bars[i][4];
      if (prevUp && pc > prevUp) up = Math.max(up, prevUp);
      if (prevDn && pc < prevDn) dn = Math.min(dn, prevDn);
      let d = prevDir;
      if (bars[i][4] > (prevDn || dn)) d = 1;
      else if (bars[i][4] < (prevUp || up)) d = -1;
      st[i] = d === 1 ? up : dn;
      dir[i] = d;
      prevUp = up; prevDn = dn; prevDir = d;
    }
    return { st, dir };
  }

  function calcDonchian(bars, p) {
    const hi = Array(bars.length).fill(null), lo = Array(bars.length).fill(null);
    for (let i = p; i < bars.length; i++) {
      let mx = -Infinity, mn = Infinity;
      for (let k = i - p; k < i; k++) { mx = Math.max(mx, bars[k][2]); mn = Math.min(mn, bars[k][3]); }
      hi[i] = mx; lo[i] = mn;
    }
    return { hi, lo };
  }

  function calcKeltner(bars, mult) {
    const atr = calcAtr(bars, 14);
    const up = Array(bars.length).fill(null), lo = Array(bars.length).fill(null);
    for (let i = 0; i < bars.length; i++) {
      const mid = bars[i][7] != null ? bars[i][7] : bars[i][4];
      if (atr[i] == null) continue;
      up[i] = mid + mult * atr[i]; lo[i] = mid - mult * atr[i];
    }
    return { up, lo };
  }

  function calcVwap(bars, vs) {
    const out = Array(bars.length).fill(null);
    let pv = 0, vv = 0;
    for (let i = Math.max(0, vs); i < bars.length; i++) {
      const tp = (bars[i][2] + bars[i][3] + bars[i][4]) / 3;
      const vol = Math.max(1, bars[i][5] || 1);
      pv += tp * vol; vv += vol;
      out[i] = pv / vv;
    }
    return out;
  }

  /* ===== Strict Causal Strategy Backtester (returns trade list + equity curve!) ===== */
  function evalTradesFull(bars, closes, rsi2, atr14, stObj, startI, endI, rule, slMult, maxHold, costPct) {
    const trades = [];
    let i = Math.max(12, startI);
    const limit = Math.min(bars.length - 1, endI);
    while (i < limit) {
      const b = bars[i], c = closes[i], e9 = b[6], e9p = bars[i - 3][6], e20 = b[7], a = atr14[i] || (b[2] - b[3]);
      if (!a || a <= 0) { i++; continue; }
      let sig = false;
      if (rule === "rsi2_10") sig = rsi2[i] != null && rsi2[i] < 10;
      else if (rule === "rsi2_15") sig = rsi2[i] != null && rsi2[i] < 15;
      else if (rule === "rsi2_25") sig = rsi2[i] != null && rsi2[i] < 25;
      else if (rule === "ema9_pb") sig = e9 != null && e9p != null && e20 != null && e9 > e9p && e9 > e20 && b[3] <= e9 * 1.006 && c >= e9;
      else if (rule === "bo10") {
        let hi10 = -Infinity;
        for (let k = Math.max(0, i - 10); k < i; k++) hi10 = Math.max(hi10, bars[k][2]);
        sig = c > hi10;
      } else if (rule === "bb_reclaim") {
        const sl = closes.slice(Math.max(0, i - 19), i + 1);
        const m = sl.reduce((x, y) => x + y, 0) / sl.length;
        const sd = Math.sqrt(sl.reduce((x, y) => x + (y - m) * (y - m), 0) / sl.length);
        sig = b[3] <= m - 1.8 * sd && c > b[1];
      } else if (rule === "st_flip") {
        sig = stObj.dir[i] === 1 && stObj.dir[i - 1] === -1;
      }
      if (!sig) { i++; continue; }
      const entryI = i + 1;
      if (entryI >= bars.length) break;
      const entryPx = bars[entryI][1];
      const slPx = entryPx - slMult * a;
      let exitI = Math.min(bars.length - 1, entryI + Math.max(2, maxHold));
      let exitPx = bars[exitI][4], reason = "TIME";
      for (let j = entryI; j <= exitI; j++) {
        if (bars[j][3] <= slPx) { exitI = j; exitPx = Math.min(bars[j][1], slPx); reason = "SL"; break; }
        const r2j = rsi2[j];
        if ((rule.startsWith("rsi2") || rule === "bb_reclaim") && r2j != null && r2j > 70 && j > entryI) { exitI = j; exitPx = bars[j][4]; reason = "RSI2>70"; break; }
        if (rule === "ema9_pb" && bars[j][4] >= entryPx + 1.5 * (entryPx - slPx)) { exitI = j; exitPx = entryPx + 1.5 * (entryPx - slPx); reason = "T1_1.5R"; break; }
        if (rule === "bo10" && bars[j][4] >= entryPx + 1.8 * (entryPx - slPx)) { exitI = j; exitPx = entryPx + 1.8 * (entryPx - slPx); reason = "T1_1.8R"; break; }
        if (rule === "st_flip" && stObj.dir[j] === -1 && j > entryI) { exitI = j; exitPx = bars[j][4]; reason = "ST_DN"; break; }
      }
      const retPct = +(((exitPx / entryPx) - 1) * 100 - costPct).toFixed(2);
      trades.push({ entryI, entryDate: bars[entryI][0], entryPx, slPx, exitI, exitDate: bars[exitI][0], exitPx, retPct, reason });
      i = exitI + 1;
    }
    const n = trades.length;
    const eqCurve = [0];
    let eq = 0, peak = 0, dd = 0;
    trades.forEach(t => { eq += t.retPct; peak = Math.max(peak, eq); dd = Math.max(dd, peak - eq); eqCurve.push(+eq.toFixed(2)); });
    if (!n) return { n: 0, win: 0, avg: 0, net: 0, pf: 0, dd: 0, trades, eqCurve };
    const wins = trades.filter(t => t.retPct > 0);
    const losses = trades.filter(t => t.retPct <= 0);
    const gp = wins.reduce((x, y) => x + y.retPct, 0);
    const gl = Math.abs(losses.reduce((x, y) => x + y.retPct, 0));
    return {
      n,
      win: +(wins.length / n * 100).toFixed(1),
      avg: +(eq / n).toFixed(2),
      net: +eq.toFixed(2),
      pf: gl > 0 ? +(gp / gl).toFixed(2) : (gp > 0 ? 9.99 : 0),
      dd: +dd.toFixed(2),
      trades, eqCurve,
    };
  }

  function executeStrategy(d, ruleId, slMult, maxHold) {
    const bars = d.bars || [];
    const closes = bars.map(b => b[4]);
    const rsi2 = calcRsi(closes, 2);
    const atr14 = calcAtr(bars, 14);
    const stObj = calcSupertrend(bars, 10, 3.0);
    const costPct = d.isCommodity ? 0.10 : 0.20;
    const rule = RULES.find(r => r.id === ruleId) || RULES[0];
    const stats = evalTradesFull(bars, closes, rsi2, atr14, stObj, 12, bars.length - 1, rule.id, slMult, maxHold, costPct);
    return { sym: d.sym, ruleId: rule.id, label: `${rule.label} · ${slMult}ATR`, slMult, maxHold, costPct, stats, trades: stats.trades };
  }

  function applyStrategyToChart(d, ruleId, slMult, maxHold, persist) {
    appliedStrat = executeStrategy(d, ruleId, slMult, maxHold);
    draftRule = ruleId; draftSl = slMult; draftHold = maxHold;
    if (persist !== false) lsSet("q_strat_" + d.sym, { ruleId, slMult, maxHold });
    redrawHost();
    return appliedStrat;
  }

  function clearStrategyFromChart(d) {
    appliedStrat = null;
    if (d && d.sym) lsSet("q_strat_" + d.sym, null);
    redrawHost();
  }

  function equitySvg(eqCurve) {
    if (!eqCurve || eqCurve.length < 2) return `<div style="font-size:10px;color:#64748b;text-align:center;padding:8px">No closed trades in window</div>`;
    const W = 360, H = 64, P = 6;
    const mn = Math.min(0, ...eqCurve), mx = Math.max(0.5, ...eqCurve);
    const rng = Math.max(0.5, mx - mn);
    const xOf = i => P + (i / (eqCurve.length - 1)) * (W - 2 * P);
    const yOf = v => P + (1 - (v - mn) / rng) * (H - 2 * P);
    const pts = eqCurve.map((v, i) => `${xOf(i).toFixed(1)},${yOf(v).toFixed(1)}`).join(" ");
    const col = eqCurve[eqCurve.length - 1] >= 0 ? "#22c55e" : "#ef4444";
    const y0 = yOf(0).toFixed(1);
    return `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:64px;display:block">
      <line x1="${P}" y1="${y0}" x2="${W - P}" y2="${y0}" stroke="#334155" stroke-dasharray="3,3" stroke-width="1"/>
      <polyline points="${pts}" fill="none" stroke="${col}" stroke-width="2" stroke-linejoin="round"/>
      <text x="${W - P}" y="12" fill="${col}" font-size="10" font-family="ui-monospace,monospace" text-anchor="end">${eqCurve[eqCurve.length - 1] >= 0 ? "+" : ""}${eqCurve[eqCurve.length - 1]}%</text>
    </svg>`;
  }

  /* ===== Pine Script v6 Generators (Synced to Live Applied Overlays & Strategy!) ===== */
  function pineIndicator(d, hostOv) {
    const sym = d.sym || "SYMBOL";
    const lines = [
      `//@version=6`,
      `indicator("Desk OS · ${sym} Live Suite", overlay=true, max_labels_count=60)`,
      `ema9  = ta.ema(close, 9)`,
      `ema20 = ta.ema(close, 20)`,
      `sma50 = ta.sma(close, 50)`,
      `plot(ema9,  "EMA9",  color=${hostOv.ema9 ? "#38bdf8" : "na"}, linewidth=2)`,
      `plot(ema20, "EMA20", color=${hostOv.ema20 ? "#f59e0b" : "na"}, linewidth=1)`,
      `plot(sma50, "SMA50", color=${hostOv.sma50 ? "#c084fc" : "na"}, linewidth=2)`,
    ];
    if (hostOv.bb) lines.push(`[_, bbU, bbL] = ta.bb(close, 20, 2.0)\nplot(bbU, "BB Up", color=color.new(#a78bfa,40))\nplot(bbL, "BB Lo", color=color.new(#a78bfa,40))`);
    if (activeExtras.supertrend) lines.push(`[stVal, stDir] = ta.supertrend(3.0, 10)\nplot(stVal, "Supertrend(10,3)", color=stDir<0 ? color.green : color.red, linewidth=2)`);
    if (activeExtras.donchian) lines.push(`plot(ta.highest(high[1],20), "Donchian Hi", color=color.orange)\nplot(ta.lowest(low[1],20), "Donchian Lo", color=color.orange)`);
    if (activeExtras.keltner) lines.push(`[_, kcU, kcL] = ta.kc(close, 20, 1.5)\nplot(kcU, "KC Up", color=#ec4899)\nplot(kcL, "KC Lo", color=#ec4899)`);
    if (activeExtras.vwap) lines.push(`plot(ta.vwap(hlc3), "VWAP", color=color.yellow, linewidth=2)`);
    return lines.join("\n");
  }

  function pineStrategy(d, ruleId, slMult, maxHold) {
    const sym = d.sym || "SYMBOL";
    const comm = d.isCommodity ? "0.05" : "0.10";
    const condMap = {
      rsi2_10:    `longSig = ta.rsi(close, 2) < 10`,
      rsi2_15:    `longSig = ta.rsi(close, 2) < 15`,
      rsi2_25:    `longSig = ta.rsi(close, 2) < 25`,
      ema9_pb:    `e9 = ta.ema(close,9)\ne20 = ta.ema(close,20)\nlongSig = e9 > e9[3] and e9 > e20 and low <= e9 * 1.006 and close >= e9`,
      bo10:       `longSig = close > ta.highest(high[1], 10)`,
      bb_reclaim: `[bbM, _, bbL] = ta.bb(close, 20, 1.8)\nlongSig = low <= bbL and close > open`,
      st_flip:    `[stVal, stDir] = ta.supertrend(3.0, 10)\nlongSig = stDir < 0 and stDir[1] > 0`,
    };
    const exitMap = {
      ema9_pb: `strategy.exit("T1_1.5R", "L", stop=slPx, limit=close + 1.5 * (close - slPx))`,
      bo10:    `strategy.exit("T1_1.8R", "L", stop=slPx, limit=close + 1.8 * (close - slPx))`,
      st_flip: `if stDir > 0\n    strategy.close("L", comment="ST Flip Down")`,
    };
    return `//@version=6
strategy("Desk OS · ${sym} ${ruleId} (${slMult}ATR)", overlay=true, initial_capital=100000,
     default_qty_type=strategy.percent_of_equity, default_qty_value=10,
     commission_type=strategy.commission.percent, commission_value=${comm}, calc_on_every_tick=false)

atr14 = ta.atr(14)
${condMap[ruleId] || condMap.rsi2_10}
var int eBar = na
var float slPx = na
if longSig and strategy.position_size == 0
    slPx := close - ${slMult} * atr14
    eBar := bar_index
    strategy.entry("L", strategy.long)
    strategy.exit("SL", "L", stop=slPx)
${exitMap[ruleId] || `if strategy.position_size > 0 and (ta.rsi(close, 2) > 70 or (bar_index - eBar) >= ${maxHold})\n    strategy.close("L", comment="RSI2>70/MaxHold")`}`;
  }

  /* ===== Backtest Agent Loop (14 Iterations: 7 Rules × 2 Stops, IS 65% / OOS 35%) ===== */
  function proposeLoopPlan(d) {
    const nBars = d.bars.length;
    const splitIdx = Math.max(20, Math.floor(nBars * 0.65));
    const costPct = d.isCommodity ? 0.10 : 0.20;
    const planId = "loop_" + (d.sym || "SYM").toLowerCase() + "_" + Date.now().toString(36).slice(-5);
    return {
      planId, sym: d.sym, nBars, splitIdx,
      isRange: `${d.bars[0][0]} → ${d.bars[splitIdx - 1][0]}`,
      oosRange: `${d.bars[splitIdx][0]} → ${d.bars[nBars - 1][0]}`,
      costPct, rules: RULES, slMults: [2.0, 3.0], maxHold: 10,
    };
  }

  function runLoopPlan(d, plan) {
    const bars = d.bars, closes = bars.map(b => b[4]);
    const rsi2 = calcRsi(closes, 2), atr14 = calcAtr(bars, 14), stObj = calcSupertrend(bars, 10, 3.0);
    const attempts = [];
    plan.rules.forEach(rule => {
      plan.slMults.forEach(slm => {
        const isR = evalTradesFull(bars, closes, rsi2, atr14, stObj, 12, plan.splitIdx, rule.id, slm, plan.maxHold, plan.costPct);
        const oosR = evalTradesFull(bars, closes, rsi2, atr14, stObj, plan.splitIdx, bars.length - 1, rule.id, slm, plan.maxHold, plan.costPct);
        const pass = oosR.n >= 2 && oosR.pf > 1.15 && oosR.avg > 0;
        attempts.push({ name: `${rule.label} · ${slm}ATR`, ruleId: rule.id, slm, maxHold: plan.maxHold, is: isR, oos: oosR, pass });
      });
    });
    attempts.sort((a, b) => (b.pass - a.pass) || (b.oos.pf - a.oos.pf) || (b.oos.avg - a.oos.avg));
    return { plan, attempts, best: attempts[0] };
  }

  /* ===== Natural-Language Brainstorm Parser ===== */
  function parseIdeaPrompt(txt) {
    const t = String(txt || "").toLowerCase();
    let ruleId = "rsi2_10", slMult = 3.0, maxHold = 10;
    if (t.includes("supertrend") || t.includes("st flip")) ruleId = "st_flip";
    else if (t.includes("breakout") || t.includes("donchian") || t.includes("high")) ruleId = "bo10";
    else if (t.includes("bollinger") || t.includes("bb")) ruleId = "bb_reclaim";
    else if (t.includes("ema") || t.includes("pullback")) ruleId = "ema9_pb";
    else if (t.includes("25")) ruleId = "rsi2_25";
    else if (t.includes("15")) ruleId = "rsi2_15";
    const mSl = t.match(/(\d(?:\.\d)?)\s*atr/);
    if (mSl) slMult = Math.max(1.0, Math.min(5.0, parseFloat(mSl[1])));
    const mH = t.match(/(\d+)\s*(?:bar|day|d\b)/);
    if (mH) maxHold = Math.max(3, Math.min(25, parseInt(mH[1], 10)));
    return { ruleId, slMult, maxHold };
  }

  /* ===== Static Linter ===== */
  function lintQuantCode(code) {
    const lines = String(code || "").split(/\r?\n/), issues = [];
    const isPine = /@version=|\bstrategy\.|\bindicator\(|\bstudy\(|\bta\./.test(code);
    const isPy = /\bdef\s+|\bimport\s+|\.shift\(/.test(code);
    const hasV6 = /@version=6/.test(code);
    let hasEntry = false, hasExit = false;
    lines.forEach((ln, idx) => {
      const n = idx + 1, t = ln.trim();
      if (!t || t.startsWith("//") || t.startsWith("#")) return;
      if (/\bstudy\s*\(/.test(ln)) issues.push({ line: n, sev: "err", msg: "Deprecated v4 `study()` — replace with `indicator()` and `//@version=6`." });
      if (/request\.security\s*\(/.test(ln) && /lookahead_on/.test(ln)) issues.push({ line: n, sev: "err", msg: "Future look-ahead leak: `barmerge.lookahead_on` repaints historical bars." });
      if (/request\.security\s*\(/.test(ln) && !/lookahead_off/.test(ln)) issues.push({ line: n, sev: "warn", msg: "Pass `lookahead=barmerge.lookahead_off` in `request.security()`." });
      if (/\bsecurity\s*\(/.test(ln) && !/request\.security/.test(ln)) issues.push({ line: n, sev: "err", msg: "Deprecated v4 `security()` — use `request.security()`." });
      if (/\b(rsi|ema|sma|atr|macd)\s*\(/.test(ln) && !/\bta\.\w+\s*\(/.test(ln) && isPine && !/\bdef\b/.test(ln)) issues.push({ line: n, sev: "warn", msg: "Use `ta.` prefix in Pine v5/v6 (`ta.rsi`, `ta.ema`, `ta.atr`, etc.)." });
      if (/strategy\.entry\s*\(/.test(ln)) hasEntry = true;
      if (/strategy\.(exit|close)\s*\(/.test(ln)) hasExit = true;
      if (/\.shift\(\s*-\d+\s*\)/.test(ln)) issues.push({ line: n, sev: "err", msg: "Python look-ahead bug: negative `.shift(-k)` leaks future prices." });
      if (/\bvar\s+/.test(ln) && /^\s{4,}/.test(ln)) issues.push({ line: n, sev: "warn", msg: "`var` inside conditional block — consider top-level declaration." });
    });
    if (isPine && !hasV6) issues.unshift({ line: 1, sev: "warn", msg: "Missing `//@version=6` directive at top of script." });
    if (hasEntry && !hasExit) issues.push({ line: 1, sev: "err", msg: "`strategy.entry()` has no matching `strategy.exit()` / `strategy.close()`." });
    if (!lines.some(l => l.trim())) issues.push({ line: 1, sev: "warn", msg: "Paste Pine Script® or Python code above, or click Load Sample Buggy Script." });
    return { kind: isPine ? "Pine Script" : (isPy ? "Python" : "Generic"), issues };
  }

  /* ===== Live Canvas Overlay Renderer (Called by both charts!) ===== */
  function renderOverlays(ctx, g) {
    const d = getHostData(); if (!d || !d.bars) return;
    loadPersistedForSym(d);
    const { fb, bars, vs, N, pL, pR, pT, plotH, xMax, W, xL, xG, yO, dec, cs } = g;

    // 1. Extra Live Indicators
    if (activeExtras.donchian) {
      const dc = calcDonchian(fb, 20);
      [dc.hi, dc.lo].forEach(arr => {
        ctx.strokeStyle = "rgba(249,115,22,0.68)"; ctx.lineWidth = 1.25; ctx.setLineDash([3,3]); ctx.beginPath();
        let st = false; for (let i = 0; i < N; i++) { const v = arr[vs + i]; if (v == null) continue; st ? ctx.lineTo(xL(i), yO(v)) : (ctx.moveTo(xL(i), yO(v)), st = true); }
        ctx.stroke(); ctx.setLineDash([]);
      });
    }
    if (activeExtras.keltner) {
      const kc = calcKeltner(fb, 1.5);
      [kc.up, kc.lo].forEach(arr => {
        ctx.strokeStyle = "rgba(236,72,153,0.62)"; ctx.lineWidth = 1.2; ctx.beginPath();
        let st = false; for (let i = 0; i < N; i++) { const v = arr[vs + i]; if (v == null) continue; st ? ctx.lineTo(xL(i), yO(v)) : (ctx.moveTo(xL(i), yO(v)), st = true); }
        ctx.stroke();
      });
    }
    if (activeExtras.vwap) {
      const vw = calcVwap(fb, vs);
      ctx.strokeStyle = "#eab308"; ctx.lineWidth = 1.7; ctx.beginPath();
      let st = false; for (let i = 0; i < N; i++) { const v = vw[vs + i]; if (v == null) continue; st ? ctx.lineTo(xL(i), yO(v)) : (ctx.moveTo(xL(i), yO(v)), st = true); }
      ctx.stroke();
    }
    if (activeExtras.supertrend) {
      const { st, dir } = calcSupertrend(fb, 10, 3.0);
      for (let i = 1; i < N; i++) {
        const v0 = st[vs + i - 1], v1 = st[vs + i], d1 = dir[vs + i];
        if (v0 == null || v1 == null) continue;
        ctx.strokeStyle = d1 === 1 ? "#22c55e" : "#ef4444";
        ctx.lineWidth = 2.0; ctx.beginPath();
        ctx.moveTo(xL(i - 1), yO(v0)); ctx.lineTo(xL(i), yO(v1)); ctx.stroke();
      }
    }

    // 2. Live Applied Strategy Markers (Buy ▲, Exit ▼, Trade Connector, Last Stop Line!)
    if (appliedStrat && appliedStrat.sym === d.sym && appliedStrat.trades) {
      ctx.font = "bold 10px ui-monospace, monospace";
      appliedStrat.trades.forEach((tr, ti) => {
        const xE = xG(tr.entryI), xX = xG(tr.exitI);
        const yE = yO(tr.entryPx), yX = yO(tr.exitPx);
        const inViewE = tr.entryI >= vs && tr.entryI < vs + N;
        const inViewX = tr.exitI >= vs && tr.exitI < vs + N;
        if (inViewE || inViewX) {
          ctx.strokeStyle = tr.retPct >= 0 ? "rgba(34,197,94,0.55)" : "rgba(239,68,68,0.55)";
          ctx.lineWidth = 1.25; ctx.setLineDash([3, 3]);
          ctx.beginPath(); ctx.moveTo(Math.max(pL, xE), yE); ctx.lineTo(Math.min(xMax, xX), yX); ctx.stroke();
          ctx.setLineDash([]);
        }
        if (inViewE) {
          const yLow = yO(fb[tr.entryI][3]) + 15;
          ctx.fillStyle = "#22c55e";
          ctx.beginPath(); ctx.moveTo(xE, yLow - 9); ctx.lineTo(xE - 6, yLow + 1); ctx.lineTo(xE + 6, yLow + 1); ctx.closePath(); ctx.fill();
          ctx.fillText("B", xE - 3, yLow + 11);
        }
        if (inViewX) {
          const yHi = yO(fb[tr.exitI][2]) - 14;
          const col = tr.retPct >= 0 ? "#38bdf8" : "#ef4444";
          ctx.fillStyle = col;
          ctx.beginPath(); ctx.moveTo(xX, yHi + 9); ctx.lineTo(xX - 6, yHi - 1); ctx.lineTo(xX + 6, yHi - 1); ctx.closePath(); ctx.fill();
          ctx.fillText(`${tr.retPct >= 0 ? "+" : ""}${tr.retPct}%`, xX - 14, yHi - 4);
        }
        if (ti === appliedStrat.trades.length - 1) {
          const ys = yO(tr.slPx);
          if (ys >= pT && ys <= pT + plotH) {
            ctx.strokeStyle = "rgba(239,68,68,0.7)"; ctx.setLineDash([4, 2]);
            ctx.beginPath(); ctx.moveTo(Math.max(pL, xE), ys); ctx.lineTo(W - pR, ys); ctx.stroke();
            ctx.setLineDash([]);
          }
        }
      });
      // Active Strategy Watermark Pill inside top-left of chart
      const st = appliedStrat.stats;
      const badge = `STRATEGY: ${appliedStrat.label} | n=${st.n} Win ${st.win}% Net ${st.net >= 0 ? "+" : ""}${st.net}%`;
      ctx.fillStyle = "rgba(9,13,18,0.86)";
      ctx.fillRect(pL + 4, pT + 3, Math.min(xMax - pL - 8, badge.length * 6.4 + 14), 17);
      ctx.fillStyle = st.net >= 0 ? "#4ade80" : "#fca5a5";
      ctx.fillText(badge, pL + 10, pT + 15);
    }
  }

  /* ===== Drawer Rendering ===== */
  function renderMenu() {
    const m = document.getElementById("qMenu"); if (!m) return;
    m.innerHTML = MODES.map(x => `<button class="q-menu-item ${x.id === qMode ? "active" : ""}" data-qmode="${x.id}" role="menuitem">${x.icon}<span>${x.label}</span></button>`).join("");
    m.querySelectorAll("[data-qmode]").forEach(btn => btn.addEventListener("click", () => {
      qMode = btn.dataset.qmode;
      m.classList.remove("open");
      document.getElementById("qModeBtn").setAttribute("aria-expanded", "false");
      renderDrawer();
    }));
  }

  function activeStratBanner(d) {
    if (!appliedStrat || appliedStrat.sym !== d.sym) return "";
    const st = appliedStrat.stats;
    return `<div class="q-active-banner">
      <span><strong style="color:#4ade80">● LIVE ON CHART:</strong> ${escQ(appliedStrat.label)} · n=${st.n} (${st.win}% / ${st.net >= 0 ? "+" : ""}${st.net}%)</span>
      <button class="q-btn mini danger" id="qClrStratBtn">Clear</button>
    </div>`;
  }

  function bindClrStrat(d) {
    const b = document.getElementById("qClrStratBtn");
    if (b) b.addEventListener("click", () => { clearStrategyFromChart(d); renderDrawer(); });
  }

  function renderDrawer() {
    const d = getHostData(); if (!d) return;
    loadPersistedForSym(d);
    const h = getHost();
    const hostOv = (h && h.getOverlay) ? h.getOverlay() : {};
    const symB = document.getElementById("qSymBadge"); if (symB) symB.textContent = d.sym;
    const curMode = MODES.find(x => x.id === qMode) || MODES[0];
    const lbl = document.getElementById("qModeLabel");
    if (lbl) lbl.innerHTML = `<span style="display:inline-flex;align-items:center;gap:7px;color:${qMode==="loop"?"#eab308":"#f1f5f9"}">${curMode.icon.replace("<svg", '<svg style="width:15px;height:15px;stroke:currentColor;fill:none;stroke-width:1.8"')}<span>${curMode.label}</span></span>`;
    renderMenu();
    const body = document.getElementById("qBody"); if (!body) return;

    const bars = d.bars || [], last = bars[bars.length - 1] || [];
    const closes = bars.map(b => b[4]);
    const r2 = calcRsi(closes, 2)[bars.length - 1];
    const r14 = calcRsi(closes, 14)[bars.length - 1];
    const atr = calcAtr(bars, 14)[bars.length - 1];
    const cur = d.currency || "", dec = d.close < 10 ? 3 : (d.close < 100 ? 2 : 1);

    if (qMode === "chart") {
      const stack = (last[6] != null && last[7] != null) ? (last[4] >= last[6] && last[6] >= last[7] ? "BULLISH STACK" : (last[4] < last[6] && last[6] < last[7] ? "BEARISH STACK" : "MIXED / CHOP")) : "—";
      const onExtras = EXTRA_INDS.filter(x => activeExtras[x.key]).map(x => x.label);
      body.innerHTML = `${activeStratBanner(d)}
        <div class="q-card">
          <h3><span>Live Chart Snapshot · ${escQ(d.sym)}</span><span class="pill ${d.chg >= 0 ? "p-bull" : "p-bear"}">${d.chg >= 0 ? "+" : ""}${Number(d.chg || 0).toFixed(2)}%</span></h3>
          <div class="q-kv">
            <div><span>Close (${escQ(last[0] || "")})</span><strong>${cur}${Number(d.close || 0).toFixed(dec)}</strong></div>
            <div><span>MA Structure</span><strong>${stack}</strong></div>
            <div><span>EMA9 / EMA20</span><strong>${last[6] != null ? last[6].toFixed(dec) : "—"} / ${last[7] != null ? last[7].toFixed(dec) : "—"}</strong></div>
            <div><span>SMA50 / ATR14</span><strong>${last[8] != null ? last[8].toFixed(dec) : "—"} / ${atr != null ? atr.toFixed(dec) : "—"}</strong></div>
            <div><span>RSI(2) / RSI(14)</span><strong>${r2 != null ? r2.toFixed(1) : "—"} / ${r14 != null ? r14.toFixed(1) : "—"}</strong></div>
            <div><span>S20 / R20</span><strong>${d.sup20 ?? "—"} / ${d.res20 ?? "—"}</strong></div>
            <div><span>80% 10d Cone</span><strong>${d.coneLo ?? "—"}–${d.coneHi ?? "—"}</strong></div>
            <div><span>Desk Verdict</span><strong>${escQ(d.verdict || "—")}</strong></div>
          </div>
          ${d.extraNote ? `<div style="margin-top:8px;font-size:11px;color:#94a3b8">${escQ(d.extraNote)}</div>` : ""}
        </div>
        <div class="q-card">
          <h3>Apply Anything Instantly</h3>
          <div class="q-btn-row">
            <button class="q-btn go" data-qjump="indicator">∿ Apply Indicators</button>
            <button class="q-btn primary" data-qjump="strategy">⊕ Apply Strategy</button>
            <button class="q-btn" data-qjump="loop">⇄ Backtest Loop</button>
            <button class="q-btn" data-qjump="brainstorm">💡 Brainstorm</button>
          </div>
          <div style="font-size:10.5px;color:#94a3b8;margin-top:7px">Extra Indicators ON: <strong>${onExtras.length ? escQ(onExtras.join(", ")) : "None"}</strong> · Magnet: <strong>${magnetOn ? "ON" : "OFF"}</strong></div>
        </div>`;
      bindClrStrat(d);
      body.querySelectorAll("[data-qjump]").forEach(b => b.addEventListener("click", () => { qMode = b.dataset.qjump; renderDrawer(); }));
    } else if (qMode === "indicator") {
      const coreList = [
        { key: "ema9", label: "EMA 9", color: "#38bdf8" },
        { key: "ema20", label: "EMA 20", color: "#f59e0b" },
        { key: "sma50", label: "SMA 50", color: "#c084fc" },
        { key: "bb", label: "BB (20,2)", color: "#a78bfa" },
        { key: "sr", label: "S20 / R20", color: "#22c55e" },
        { key: "cone", label: "80% 10d Cone", color: "#38bdf8" },
      ];
      const code = pineIndicator(d, hostOv);
      body.innerHTML = `${activeStratBanner(d)}
        <div class="q-card">
          <h3><span>Click to Apply LIVE on Chart</span><span class="pill p-bull">Instant</span></h3>
          <div class="q-ind-grid">
            ${coreList.map(x => `<button class="q-ind-btn ${hostOv[x.key] ? "on" : ""}" data-core-ind="${x.key}"><span><span class="q-ind-dot" style="background:${x.color}"></span>${x.label}</span><span>${hostOv[x.key] ? "ON" : "OFF"}</span></button>`).join("")}
            ${EXTRA_INDS.map(x => `<button class="q-ind-btn ${activeExtras[x.key] ? "on" : ""}" data-extra-ind="${x.key}"><span><span class="q-ind-dot" style="background:${x.color}"></span>${x.label}</span><span>${activeExtras[x.key] ? "ON" : "OFF"}</span></button>`).join("")}
          </div>
          <div class="q-btn-row" style="margin-top:8px">
            <button class="q-btn go" id="qAllExtraOn">Enable Supertrend + VWAP</button>
            <button class="q-btn" id="qAllExtraOff">Reset Extras</button>
          </div>
        </div>
        <div class="q-card">
          <h3><span>Synced Pine Script® v6</span><button class="q-btn mini primary" id="qCopyInd">Copy Pine v6</button></h3>
          <pre class="q-code">${escQ(code)}</pre>
        </div>`;
      bindClrStrat(d);
      body.querySelectorAll("[data-core-ind]").forEach(b => b.addEventListener("click", () => {
        if (h && h.toggleOverlay) h.toggleOverlay(b.dataset.coreInd);
        renderDrawer();
      }));
      body.querySelectorAll("[data-extra-ind]").forEach(b => b.addEventListener("click", () => {
        const k = b.dataset.extraInd;
        activeExtras[k] = !activeExtras[k];
        lsSet("q_ind_" + d.sym, activeExtras);
        redrawHost(); renderDrawer();
      }));
      document.getElementById("qAllExtraOn").addEventListener("click", () => {
        activeExtras.supertrend = true; activeExtras.vwap = true;
        lsSet("q_ind_" + d.sym, activeExtras); redrawHost(); renderDrawer();
      });
      document.getElementById("qAllExtraOff").addEventListener("click", () => {
        activeExtras = { supertrend: false, donchian: false, keltner: false, vwap: false };
        lsSet("q_ind_" + d.sym, activeExtras); redrawHost(); renderDrawer();
      });
      document.getElementById("qCopyInd").addEventListener("click", e => copyTxt(code, e.target));
    } else if (qMode === "strategy") {
      const ruleObj = RULES.find(r => r.id === draftRule) || RULES[0];
      const preview = executeStrategy(d, draftRule, draftSl, draftHold);
      const st = preview.stats;
      const code = pineStrategy(d, draftRule, draftSl, draftHold);
      body.innerHTML = `${activeStratBanner(d)}
        <div class="q-card">
          <h3><span>Apply Strategy LIVE on Chart</span><span class="pill p-info">Causal</span></h3>
          <div style="display:grid;grid-template-columns:1fr;gap:6px;margin-bottom:7px">
            <select class="q-select" id="qRuleSel">${RULES.map(r => `<option value="${r.id}" ${r.id === draftRule ? "selected" : ""}>${r.label}</option>`).join("")}</select>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px">
              <select class="q-select" id="qSlSel">${[1.5, 2.0, 2.5, 3.0].map(v => `<option value="${v}" ${v === draftSl ? "selected" : ""}>Stop: ${v} × ATR</option>`).join("")}</select>
              <select class="q-select" id="qHoldSel">${[5, 8, 10, 15].map(v => `<option value="${v}" ${v === draftHold ? "selected" : ""}>Max Hold: ${v} bars</option>`).join("")}</select>
            </div>
          </div>
          <div style="font-size:10.5px;color:#94a3b8;margin-bottom:7px">${escQ(ruleObj.desc)}</div>
          <div class="q-btn-row">
            <button class="q-btn go" id="qApplyStratBtn">✓ Apply to Chart (Draw Arrows)</button>
            <button class="q-btn danger" id="qRemoveStratBtn">Clear</button>
          </div>
          <div class="q-kv" style="margin-top:8px">
            <div><span>Trades / Win %</span><strong>${st.n} / ${st.win}%</strong></div>
            <div><span>Net % / PF</span><strong class="${st.net >= 0 ? "up" : "dn"}">${st.net >= 0 ? "+" : ""}${st.net}% / ${st.pf}</strong></div>
            <div><span>Avg Trade / Max DD</span><strong>${st.avg >= 0 ? "+" : ""}${st.avg}% / -${st.dd}%</strong></div>
            <div><span>RT Cost Deducted</span><strong>${preview.costPct.toFixed(2)}%</strong></div>
          </div>
          <div class="q-eq-wrap">${equitySvg(st.eqCurve)}</div>
        </div>
        ${st.trades.length ? `<div class="q-card"><h3>Trade Log (${st.trades.length})</h3><table class="q-tbl"><thead><tr><th>Entry</th><th>Exit</th><th>Reason</th><th>Ret%</th></tr></thead><tbody>${st.trades.map(t => `<tr><td>${t.entryDate.slice(5)}</td><td>${t.exitDate.slice(5)}</td><td>${t.reason}</td><td class="${t.retPct >= 0 ? "up" : "dn"}"><strong>${t.retPct >= 0 ? "+" : ""}${t.retPct}%</strong></td></tr>`).join("")}</tbody></table></div>` : ""}
        <div class="q-card">
          <h3><span>Pine Script® v6 Export</span><button class="q-btn mini primary" id="qCopyStrat">Copy Pine v6</button></h3>
          <pre class="q-code">${escQ(code)}</pre>
        </div>`;
      bindClrStrat(d);
      document.getElementById("qRuleSel").addEventListener("change", e => { draftRule = e.target.value; renderDrawer(); });
      document.getElementById("qSlSel").addEventListener("change", e => { draftSl = parseFloat(e.target.value); renderDrawer(); });
      document.getElementById("qHoldSel").addEventListener("change", e => { draftHold = parseInt(e.target.value, 10); renderDrawer(); });
      document.getElementById("qApplyStratBtn").addEventListener("click", () => { applyStrategyToChart(d, draftRule, draftSl, draftHold, true); renderDrawer(); });
      document.getElementById("qRemoveStratBtn").addEventListener("click", () => { clearStrategyFromChart(d); renderDrawer(); });
      document.getElementById("qCopyStrat").addEventListener("click", e => copyTxt(code, e.target));
    } else if (qMode === "loop") {
      const plan = (lastPlan && lastPlan.sym === d.sym) ? lastPlan : proposeLoopPlan(d);
      lastPlan = plan;
      const res = (lastLoopRes && lastLoopRes.plan.planId === plan.planId) ? lastLoopRes : null;
      let resHtml = "";
      if (res) {
        const b = res.best, passCnt = res.attempts.filter(a => a.pass).length;
        resHtml = `
          <div class="q-card" style="border-color:${b.pass ? "rgba(34,197,94,.5)" : "rgba(245,158,11,.5)"}">
            <h3><span>Loop Report · ${res.attempts.length} tests</span><span class="pill ${b.pass ? "p-bull" : "p-warn"}">${passCnt} PASS OOS</span></h3>
            <div class="q-kv">
              <div><span>#1 Setup</span><strong style="font-size:10px">${escQ(b.name)}</strong></div>
              <div><span>OOS Verdict</span><strong class="${b.pass ? "up" : "wn"}">${b.pass ? "CANDIDATE" : "UNPROVEN"}</strong></div>
              <div><span>IS Win/PF (n=${b.is.n})</span><strong>${b.is.win}% / ${b.is.pf}</strong></div>
              <div><span>OOS Win/PF (n=${b.oos.n})</span><strong class="${b.oos.avg > 0 ? "up" : "dn"}">${b.oos.win}% / ${b.oos.pf}</strong></div>
            </div>
            <div style="overflow-x:auto;margin-top:8px">
              <table class="q-tbl">
                <thead><tr><th>Strategy</th><th>IS</th><th>OOS n/Avg</th><th>PF</th><th>Chart</th></tr></thead>
                <tbody>${res.attempts.map((a, idx) => {
                  const isAct = appliedStrat && appliedStrat.sym === d.sym && appliedStrat.ruleId === a.ruleId && appliedStrat.slMult === a.slm;
                  return `<tr class="${isAct ? "active-row" : (a.pass ? "pass-row" : "")}">
                    <td>${escQ(a.name)}</td>
                    <td>${a.is.avg}%</td>
                    <td class="${a.oos.avg > 0 ? "up" : "dn"}">${a.oos.n}/${a.oos.avg > 0 ? "+" : ""}${a.oos.avg}%</td>
                    <td><strong>${a.oos.pf}</strong></td>
                    <td><button class="q-btn mini ${isAct ? "go" : "primary"}" data-loop-apply="${idx}">${isAct ? "ON" : "Apply"}</button></td>
                  </tr>`;
                }).join("")}</tbody>
              </table>
            </div>
            <div style="font-size:10px;color:#94a3b8;margin-top:7px">⚠ 65 daily bars gives a small OOS sample (${plan.oosRange}). Verify with the 218-F&amp;O 5-yr engine &amp; 50-trade paper gate before risking capital.</div>
          </div>`;
      }
      body.innerHTML = `${activeStratBanner(d)}
        <div class="q-card">
          <h3><span>1. Proposed Backtest Agent Loop</span><span class="pill p-info mono">${escQ(plan.planId)}</span></h3>
          <div class="q-kv">
            <div><span>In-Sample (65%)</span><strong style="font-size:10px">${plan.isRange}</strong></div>
            <div><span>OOS Holdout (35%)</span><strong style="font-size:10px">${plan.oosRange}</strong></div>
            <div><span>Iterations</span><strong>${plan.rules.length * plan.slMults.length} tests</strong></div>
            <div><span>Round-Trip Cost</span><strong>${plan.costPct.toFixed(2)}%</strong></div>
          </div>
          <label style="display:flex;align-items:center;gap:6px;font-size:11px;color:#cbd5e1;margin:8px 0;cursor:pointer">
            <input type="checkbox" id="qAutoApplyChk" ${autoApplyBest ? "checked" : ""} style="width:auto" /> Auto-apply #1 winning OOS strategy to chart
          </label>
          <div class="q-btn-row">
            <button class="q-btn primary" id="qRunLoopBtn">▶ Approve &amp; Run Loop</button>
            <button class="q-btn" id="qNewPlanBtn">↻ New Plan</button>
          </div>
        </div>
        ${resHtml}`;
      bindClrStrat(d);
      document.getElementById("qAutoApplyChk").addEventListener("change", e => { autoApplyBest = !!e.target.checked; });
      document.getElementById("qRunLoopBtn").addEventListener("click", () => {
        lastLoopRes = runLoopPlan(d, plan);
        if (autoApplyBest && lastLoopRes.best) applyStrategyToChart(d, lastLoopRes.best.ruleId, lastLoopRes.best.slm, plan.maxHold, true);
        renderDrawer();
      });
      document.getElementById("qNewPlanBtn").addEventListener("click", () => { lastPlan = proposeLoopPlan(d); lastLoopRes = null; renderDrawer(); });
      body.querySelectorAll("[data-loop-apply]").forEach(btn => btn.addEventListener("click", () => {
        const a = res.attempts[parseInt(btn.dataset.loopApply, 10)];
        if (a) { applyStrategyToChart(d, a.ruleId, a.slm, plan.maxHold, true); renderDrawer(); }
      }));
    } else if (qMode === "brainstorm") {
      const hyps = [
        { title: "Supertrend(10,3) Flip Long", ruleId: "st_flip", slMult: 3.0, maxHold: 12, test: `Enter on fresh bearish→bullish Supertrend flip; also turns on the green/red Supertrend line.`, gate: "Only trust if OOS PF > 1.20 after costs." },
        { title: "RSI(2) < 15 Pullback (3-ATR SL)", ruleId: "rsi2_15", slMult: 3.0, maxHold: 10, test: `Wider 3-ATR stop avoids noise shakeouts vs 2-ATR (218 F&O: 2.0% vs 5.2% winners stopped out).`, gate: "Reject if OOS Avg % falls below +0.25%." },
        { title: "9 EMA Pullback Continuation", ruleId: "ema9_pb", slMult: 2.0, maxHold: 10, test: `Slope Δ3>0 and EMA9>EMA20 pullback touch; fixed 1.5R target exit.`, gate: "Compare vs buy-and-hold & RSI(2) dip." },
        { title: "10d Breakout (Momentum)", ruleId: "bo10", slMult: 2.5, maxHold: 10, test: `Close > prior 10-bar high; target 1.8R. Test honestly — breakouts often have <45% win rate.`, gate: "Need Avg % > +0.3% after RT costs." },
      ];
      body.innerHTML = `${activeStratBanner(d)}
        <div class="q-card">
          <h3><span>Brainstorm &amp; Run Idea Live</span><span class="pill p-gold">Interactive</span></h3>
          <input class="q-input" id="qBrainIn" placeholder="Type idea: e.g. 'supertrend 3 atr', 'rsi2 15 10 days', '9 ema pullback'…" value="${escQ(brainPrompt)}" />
          <div class="q-btn-row" style="margin-top:7px">
            <button class="q-btn go" id="qBrainRunBtn">⚡ Test &amp; Apply on Chart</button>
            <button class="q-btn" id="qBrainToLoopBtn">⇄ Sweep All 14</button>
          </div>
          ${brainMsg ? `<div style="margin-top:7px;font-size:11px;color:#38bdf8">${escQ(brainMsg)}</div>` : ""}
        </div>
        ${hyps.map((h, i) => `
          <div class="q-card">
            <h3><span>#${i + 1} · ${escQ(h.title)}</span><span class="pill p-mute">1-Var Test</span></h3>
            <div style="font-size:11px;color:#dbe4f0;margin-bottom:4px">${escQ(h.test)}</div>
            <div style="font-size:10px;color:#94a3b8;margin-bottom:7px"><strong style="color:#4ade80">Gate:</strong> ${escQ(h.gate)}</div>
            <button class="q-btn primary" data-br-apply="${i}">▶ Run &amp; Apply on Chart</button>
          </div>`).join("")}`;
      bindClrStrat(d);
      const inp = document.getElementById("qBrainIn");
      inp.addEventListener("input", () => { brainPrompt = inp.value; });
      document.getElementById("qBrainRunBtn").addEventListener("click", () => {
        brainPrompt = inp.value;
        const p = parseIdeaPrompt(brainPrompt);
        if (p.ruleId === "st_flip") { activeExtras.supertrend = true; lsSet("q_ind_" + d.sym, activeExtras); }
        const res = applyStrategyToChart(d, p.ruleId, p.slMult, p.maxHold, true);
        brainMsg = `Applied ${res.label} (${res.maxHold}b): n=${res.stats.n}, Win ${res.stats.win}%, Net ${res.stats.net >= 0 ? "+" : ""}${res.stats.net}%, PF ${res.stats.pf}.`;
        renderDrawer();
      });
      document.getElementById("qBrainToLoopBtn").addEventListener("click", () => { qMode = "loop"; renderDrawer(); });
      body.querySelectorAll("[data-br-apply]").forEach(btn => btn.addEventListener("click", () => {
        const hItem = hyps[parseInt(btn.dataset.brApply, 10)];
        if (hItem.ruleId === "st_flip") { activeExtras.supertrend = true; lsSet("q_ind_" + d.sym, activeExtras); }
        const res = applyStrategyToChart(d, hItem.ruleId, hItem.slMult, hItem.maxHold, true);
        brainMsg = `Applied #${parseInt(btn.dataset.brApply, 10) + 1} (${res.label}): n=${res.stats.n}, Win ${res.stats.win}%, Net ${res.stats.net >= 0 ? "+" : ""}${res.stats.net}%.`;
        renderDrawer();
      }));
    } else if (qMode === "fix") {
      const sample = `study("Buggy Momentum")\nhtf = security(syminfo.tickerid, "D", close, lookahead=barmerge.lookahead_on)\nval = rsi(close, 2)\nif val < 10\n    var count = 0\n    strategy.entry("L", strategy.long)`;
      const issueHtml = fixerRes ? `
        <div class="q-card">
          <h3><span>Static Lint Report (${escQ(fixerRes.kind)})</span><span class="pill ${fixerRes.issues.some(x => x.sev === "err") ? "p-bear" : (fixerRes.issues.length ? "p-warn" : "p-bull")}">${fixerRes.issues.length} issue(s)</span></h3>
          ${fixerRes.issues.length ? fixerRes.issues.map(i => `<div class="q-issue ${i.sev}"><strong>L${i.line} [${i.sev.toUpperCase()}]:</strong> ${escQ(i.msg)}</div>`).join("") : `<div class="q-issue ok"><strong>PASS:</strong> No deprecated syntax, look-ahead leaks, or missing exit rules detected.</div>`}
        </div>` : "";
      body.innerHTML = `
        <div class="q-card">
          <h3><span>Fix My Code · Static Linter</span><span class="pill p-mute">Pine / Python</span></h3>
          <textarea class="q-textarea" id="qFixIn" placeholder="Paste Pine Script® or Python backtest code…">${escQ(fixerCode)}</textarea>
          <div class="q-btn-row" style="margin-top:8px">
            <button class="q-btn primary" id="qRunLintBtn">🔧 Inspect Code</button>
            <button class="q-btn" id="qSampleBugBtn">Load Sample Buggy Script</button>
            <button class="q-btn" id="qClearLintBtn">Clear</button>
          </div>
        </div>${issueHtml}`;
      const ta = document.getElementById("qFixIn");
      ta.addEventListener("input", () => { fixerCode = ta.value; });
      document.getElementById("qRunLintBtn").addEventListener("click", () => { fixerCode = ta.value; fixerRes = lintQuantCode(fixerCode); renderDrawer(); });
      document.getElementById("qSampleBugBtn").addEventListener("click", () => { fixerCode = sample; fixerRes = lintQuantCode(sample); renderDrawer(); });
      document.getElementById("qClearLintBtn").addEventListener("click", () => { fixerCode = ""; fixerRes = null; renderDrawer(); });
    } else if (qMode === "screenshot") {
      const promptTxt = `Analyze this ${d.sym} chart screenshot (${shotMeta || "attach image"}) like an institutional quant trader.\n1. Extract visible indicators, S/R zones, BOS/CHoCH, and trend.\n2. Translate into strict causal Pine Script® v6 (//@version=6, barmerge.lookahead_off, hard 3-ATR SL-L).\n3. Propose an IS/OOS test plan with ${d.isCommodity ? "0.10%" : "0.20%"} round-trip cost.`;
      body.innerHTML = `
        <div class="q-card">
          <h3><span>From a Screenshot → Pine v6 Prompt</span><span class="pill p-info">Upload / Paste</span></h3>
          <div class="q-drop" id="qDropZone">
            <div>Drop image here, <strong>click to pick</strong>, or press <strong>Ctrl+V</strong></div>
            <input type="file" id="qShotFile" accept="image/*" style="display:none" />
            ${shotDataUrl ? `<img src="${shotDataUrl}" alt="Uploaded chart preview" /><div style="font-size:10px;margin-top:5px;color:#38bdf8">${escQ(shotMeta)}</div>` : ""}
          </div>
          <pre class="q-code" style="margin-top:8px;max-height:130px">${escQ(promptTxt)}</pre>
          <div class="q-btn-row" style="margin-top:8px">
            <button class="q-btn primary" id="qCopyShotPrompt">Copy Structured Prompt</button>
          </div>
        </div>`;
      const dz = document.getElementById("qDropZone"), fi = document.getElementById("qShotFile");
      const loadImgFile = f => { if (!f || !f.type.startsWith("image/")) return; const rd = new FileReader(); rd.onload = ev => { shotDataUrl = ev.target.result; shotMeta = `${f.name || "clipboard.png"} (${Math.round(f.size / 1024)} KB)`; renderDrawer(); }; rd.readAsDataURL(f); };
      dz.addEventListener("click", () => fi.click());
      fi.addEventListener("change", () => loadImgFile(fi.files && fi.files[0]));
      dz.addEventListener("dragover", e => { e.preventDefault(); dz.classList.add("dragover"); });
      dz.addEventListener("dragleave", () => dz.classList.remove("dragover"));
      dz.addEventListener("drop", e => { e.preventDefault(); dz.classList.remove("dragover"); loadImgFile(e.dataTransfer && e.dataTransfer.files[0]); });
      document.getElementById("qCopyShotPrompt").addEventListener("click", e => copyTxt(promptTxt, e.target));
    }
  }

  function setDrawerOpen(open) {
    qOpen = !!open;
    const dr = document.getElementById("qDrawer"), bt = document.getElementById("vrQuantBtn");
    if (dr) dr.classList.toggle("open", qOpen);
    if (bt) bt.classList.toggle("open", qOpen);
    if (qOpen) renderDrawer();
  }

  function syncRailTool(t) {
    document.querySelectorAll("[data-rail-tool]").forEach(b => b.classList.toggle("active", b.dataset.railTool === t));
  }

  function applyTheme(t) {
    const allowed = ["obsidian", "graphite", "paper"];
    const name = allowed.includes(t) ? t : "obsidian";
    if (document.documentElement && document.documentElement.setAttribute) {
      document.documentElement.setAttribute("data-theme", name);
    }
    lsSet("q_theme", name);
    document.querySelectorAll("[data-theme-pick]").forEach(b => {
      b.classList.toggle("active", b.dataset.themePick === name);
    });
  }

  function initVelaUI() {
    document.body.classList.add("has-vrail");
    applyTheme(lsGet("q_theme") || "obsidian");
    document.querySelectorAll("[data-theme-pick]").forEach(b => b.addEventListener("click", () => {
      applyTheme(b.dataset.themePick);
      redrawHost();
    }));
    document.getElementById("vrQuantBtn").addEventListener("click", () => setDrawerOpen(!qOpen));
    document.getElementById("qCloseBtn").addEventListener("click", () => setDrawerOpen(false));
    document.getElementById("qModeBtn").addEventListener("click", () => {
      const m = document.getElementById("qMenu"), open = !m.classList.contains("open");
      m.classList.toggle("open", open);
      document.getElementById("qModeBtn").setAttribute("aria-expanded", String(open));
    });
    document.getElementById("qTryLoopBtn").addEventListener("click", () => { qMode = "loop"; setDrawerOpen(true); });

    document.querySelectorAll("[data-rail-tool]").forEach(b => b.addEventListener("click", () => {
      const t = b.dataset.railTool; syncRailTool(t);
      const h = getHost(); if (h && h.setTool) h.setTool(t);
    }));
    document.getElementById("vrClearBtn").addEventListener("click", () => { if (lockOn) return; const h = getHost(); if (h && h.clearDrawings) h.clearDrawings(); });
    document.getElementById("vrMagnetBtn").addEventListener("click", e => {
      magnetOn = !magnetOn; e.currentTarget.classList.toggle("mag-on", magnetOn);
      const h = getHost(); if (h && h.onMagnetChange) h.onMagnetChange(magnetOn);
      if (qOpen && qMode === "chart") renderDrawer();
    });
    document.getElementById("vrLockBtn").addEventListener("click", e => {
      lockOn = !lockOn; e.currentTarget.classList.toggle("lock-on", lockOn);
      const h = getHost(); if (h && h.onLockChange) h.onLockChange(lockOn);
      if (qOpen && qMode === "chart") renderDrawer();
    });
    document.getElementById("vrResetBtn").addEventListener("click", () => { const h = getHost(); if (h && h.resetView) h.resetView(); });

    window.addEventListener("paste", e => {
      if (!qOpen || qMode !== "screenshot" || !e.clipboardData) return;
      const items = e.clipboardData.items || [];
      for (let i = 0; i < items.length; i++) {
        if (items[i].type && items[i].type.startsWith("image/")) {
          const f = items[i].getAsFile(); if (!f) continue;
          const rd = new FileReader(); rd.onload = ev => { shotDataUrl = ev.target.result; shotMeta = `clipboard.png (${Math.round(f.size / 1024)} KB)`; renderDrawer(); };
          rd.readAsDataURL(f); break;
        }
      }
    });

    window.__VELA_UI__ = {
      refresh: () => { const d = getHostData(); if (d) loadPersistedForSym(d); if (qOpen) renderDrawer(); redrawHost(); },
      syncTool: syncRailTool,
      setTheme: applyTheme,
      getTheme: () => (document.documentElement && document.documentElement.getAttribute && document.documentElement.getAttribute("data-theme")) || "obsidian",
      isMagnetOn: () => magnetOn,
      isLocked: () => lockOn,
      getAppliedStrategy: () => appliedStrat,
      getExtraIndicators: () => ({ ...activeExtras }),
      renderOverlays,
      openMode: m => { qMode = m || "chart"; setDrawerOpen(true); },
      snapOHLC: (bar, rawPx) => {
        if (!magnetOn || !bar) return rawPx;
        let best = rawPx, md = Infinity;
        for (const v of [bar[1], bar[2], bar[3], bar[4]]) { const dd = Math.abs(v - rawPx); if (dd < md) { md = dd; best = v; } }
        return best;
      },
    };
    const d0 = getHostData(); if (d0) { loadPersistedForSym(d0); redrawHost(); }
    renderMenu();
  }

  initVelaUI();
})();
"""
