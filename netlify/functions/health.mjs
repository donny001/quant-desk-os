import { jsonResp, marketClocks } from "./lib/market.mjs";

export const config = { path: "/api/health" };

export default async () => {
  return jsonResp({
    ok: true,
    server: "Quant Desk OS (Netlify Serverless Backend)",
    mode: "NETLIFY_SERVERLESS",
    clocks: marketClocks(),
    functions: ["/api/live", "/api/news", "/api/agents", "/api/health"],
    connectors: {
      yahoo_finance: true,
      google_news_rss: true,
      live_agents: true,
      market_lab_8810: false,
      local_sse: false,
    },
  }, 15);
};
