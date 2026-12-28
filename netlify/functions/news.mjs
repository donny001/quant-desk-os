import { fetchGoogleNews, jsonResp } from "./lib/market.mjs";

export const config = { path: "/api/news" };

export default async (req) => {
  const url = new URL(req.url);
  const sym = url.searchParams.get("sym") || "MACRO";
  const payload = await fetchGoogleNews(sym);
  return jsonResp(payload, payload.items.length ? 300 : 30);
};
