// Shared Yahoo Finance, Google News RSS, IST Clock & CBIC 15% Parity helpers
// Pure ESM, zero npm dependencies. Strictly read-only public market data.

export const TROY_OZ_G = 31.1034768;

export const YMAP = {
  NIFTY: "^NSEI",
  BANKNIFTY: "^NSEBANK",
  VIX: "^INDIAVIX",
  GOLD: "GC=F",
  SILVER: "SI=F",
  CRUDEOIL: "CL=F",
  BRENT: "BZ=F",
  NATURALGAS: "NG=F",
  COPPER: "HG=F",
  DXY: "DX-Y.NYB",
  USDINR: "INR=X",
  US10Y: "^TNX",
  BTC: "BTC-USD",
};

export const NEWS_Q = {
  GOLD: "MCX gold OR XAU USD price India forecast",
  SILVER: "MCX silver OR XAG USD price India forecast",
  CRUDEOIL: "crude oil price MCX Brent WTI OPEC forecast",
  NATURALGAS: "natural gas price MCX Henry Hub forecast",
  COPPER: "copper price MCX LME China demand forecast",
  DXY: "US dollar index DXY Fed yields gold impact",
  MACRO: "NSE Nifty RBI SEBI FII market news India",
};

const BULL = ["surge", "rally", "jump", "gain", "upgrade", "buy", "record", "profit", "beat", "high", "bull", "growth", "expansion", "inflow", "rebound", "boost", "positive", "strong", "deficit", "bid"];
const BEAR = ["fall", "drop", "plunge", "slump", "downgrade", "sell", "loss", "miss", "low", "bear", "cut", "outflow", "weak", "crash", "risk", "tariff", "hike", "pressure", "decline", "warn", "glut"];

export function cleanSym(raw, fallback = "MACRO") {
  const s = String(raw || fallback).toUpperCase().replace(/[^A-Z0-9&-]/g, "").slice(0, 20);
  return s || fallback;
}

export function scoreTilt(title) {
  const t = String(title || "").toLowerCase();
  let b = 0, s = 0;
  for (const w of BULL) if (t.includes(w)) b++;
  for (const w of BEAR) if (t.includes(w)) s++;
  return b > s ? "UP" : (s > b ? "DOWN" : "NEUTRAL");
}

export function marketClocks() {
  const now = new Date();
  const istMs = now.getTime() + 5.5 * 3600 * 1000;
  const ist = new Date(istMs);
  const wd = ist.getUTCDay(); // 0=Sun..6=Sat
  const hh = ist.getUTCHours();
  const mm = ist.getUTCMinutes();
  const ss = ist.getUTCSeconds();
  const hm = hh * 100 + mm;
  const weekday = wd >= 1 && wd <= 5;
  const isHol = ist.getUTCFullYear() === 2026 && ist.getUTCMonth() === 11 && ist.getUTCDate() === 25;
  const nseOpen = weekday && !isHol && hm >= 915 && hm <= 1530;
  const mcxOpen = weekday && !isHol && hm >= 900 && hm <= 2330;
  const ibLock = mcxOpen && hm >= 900 && hm < 930;
  const trimGate = mcxOpen && ((hm >= 1845 && hm <= 1905) || (hm >= 1945 && hm <= 2005));
  const days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
  const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const pad = n => String(n).padStart(2, "0");
  const istStr = `${days[wd]} ${pad(ist.getUTCDate())} ${months[ist.getUTCMonth()]} · ${pad(hh)}:${pad(mm)}:${pad(ss)} IST`;
  const gate = ibLock
    ? "IB LOCKOUT (FLAT)"
    : trimGate
      ? "US DATA T-15M TRIM"
      : mcxOpen
        ? "MCX OPEN · LIVE"
        : "MCX CLOSED · LIVE BENCH";
  return {
    ist: istStr,
    ist_time: istStr,
    nse_open: nseOpen,
    mcx_open: mcxOpen,
    nse_label: nseOpen ? "OPEN · LIVE" : "CLOSED",
    mcx_label: mcxOpen ? "OPEN · LIVE" : "CLOSED",
    gate,
  };
}

async function fetchTimeout(url, ms = 6000) {
  const ctrl = new AbortController();
  const id = setTimeout(() => ctrl.abort(), ms);
  try {
    return await fetch(url, {
      signal: ctrl.signal,
      headers: { "User-Agent": "Mozilla/5.0 QuantDeskOS/1.0" },
    });
  } finally {
    clearTimeout(id);
  }
}

export async function yahooQuote(ysym) {
  const url = `https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(ysym)}?interval=1d&range=5d`;
  try {
    const r = await fetchTimeout(url, 6000);
    if (!r.ok) return null;
    const d = await r.json();
    const res = d?.chart?.result?.[0];
    if (!res?.meta) return null;
    const price = Number(res.meta.regularMarketPrice);
    if (!Number.isFinite(price)) return null;
    const closes = (res.indicators?.quote?.[0]?.close || []).filter(v => Number.isFinite(v));
    const prev = closes.length >= 2 ? Number(closes[closes.length - 2]) : Number(res.meta.chartPreviousClose || price);
    const chg = prev ? ((price / prev) - 1) * 100 : 0;
    return {
      price: +price.toFixed(price < 10 ? 3 : 2),
      prev: +prev.toFixed(prev < 10 ? 3 : 2),
      chg_pct: +chg.toFixed(2),
      currency: res.meta.currency || "USD",
    };
  } catch {
    return null;
  }
}

export async function fetchAllQuotes(activeSym) {
  const entries = Object.entries(YMAP);
  const results = await Promise.all(entries.map(async ([k, ys]) => [k, await yahooQuote(ys)]));
  const quotes = {};
  for (const [k, v] of results) if (v) quotes[k] = v;
  const act = cleanSym(activeSym, "NIFTY");
  if (quotes[act]) {
    quotes.ACTIVE = { sym: act, ...quotes[act] };
  } else if (act && act !== "MACRO") {
    const eq = await yahooQuote(`${act}.NS`);
    if (eq) quotes.ACTIVE = { sym: act, ...eq };
  }
  return quotes;
}

export function computeParity(quotes) {
  const xau = quotes.GOLD?.price ?? 3646.7;
  const xag = quotes.SILVER?.price ?? 42.42;
  const fx = quotes.USDINR?.price ?? 92.93;
  const wti = quotes.CRUDEOIL?.price ?? 80.93;
  const ng = quotes.NATURALGAS?.price ?? 3.44;
  const cu = quotes.COPPER?.price ?? 5.45;
  const gold10g = +((xau / TROY_OZ_G) * 10 * fx * 1.15).toFixed(2);
  const silver1kg = +((xag / TROY_OZ_G) * 1000 * fx * 1.15).toFixed(2);
  return {
    gold_10g: gold10g,
    gold_10g_ex_gst: gold10g,
    gold_1g: +(gold10g / 10).toFixed(2),
    gold_1g_ex_gst: +(gold10g / 10).toFixed(2),
    silver_1kg: silver1kg,
    silver_1kg_ex_gst: silver1kg,
    silver_100g: +(silver1kg / 10).toFixed(2),
    silver_100g_ex_gst: +(silver1kg / 10).toFixed(2),
    gsr: xag > 0 ? +(xau / xag).toFixed(2) : 0,
    crude_inr_bbl: Math.round(wti * fx),
    natgas_inr_mmbtu: +(ng * fx).toFixed(1),
    copper_inr_kg: +(cu * 2.20462 * fx).toFixed(1),
  };
}

function unescapeXml(s) {
  return String(s || "")
    .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, "$1")
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .trim();
}

function pickTag(block, tag) {
  const m = block.match(new RegExp(`<${tag}[^>]*>([\\s\\S]*?)</${tag}>`, "i"));
  return m ? unescapeXml(m[1]) : "";
}

export async function fetchGoogleNews(symRaw) {
  const sym = cleanSym(symRaw, "MACRO");
  const q = NEWS_Q[sym] || `${sym} NSE stock news India OR analyst report`;
  const url = `https://news.google.com/rss/search?q=${encodeURIComponent(q)}&hl=en-IN&gl=IN&ceid=IN:en`;
  const items = [];
  try {
    const r = await fetchTimeout(url, 7000);
    if (r.ok) {
      const xml = await r.text();
      const blocks = xml.match(/<item>[\s\S]*?<\/item>/gi) || [];
      for (const blk of blocks.slice(0, 10)) {
        const title = pickTag(blk, "title");
        if (!title) continue;
        items.push({
          title,
          source: pickTag(blk, "source") || "Verified Feed",
          pub: pickTag(blk, "pubDate"),
          link: pickTag(blk, "link"),
          tilt: scoreTilt(title),
        });
      }
    }
  } catch {
    // caller handles empty fallback
  }
  const up = items.filter(x => x.tilt === "UP").length;
  const dn = items.filter(x => x.tilt === "DOWN").length;
  return {
    sym,
    fetched_utc: new Date().toISOString(),
    up_count: up,
    down_count: dn,
    neutral_count: items.length - up - dn,
    overall_tilt: up > dn ? "BULLISH TILT" : (dn > up ? "BEARISH TILT" : "MIXED / NEUTRAL"),
    note: "Live Google News RSS via Netlify Function — keyword tilt, not a guaranteed price prediction.",
    items,
    cache: items.length ? "LIVE_FRESH" : "EMPTY",
  };
}

export function jsonResp(obj, maxAge = 15, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": maxAge > 0 ? `public, max-age=${maxAge}, s-maxage=${maxAge}` : "no-store",
    },
  });
}
