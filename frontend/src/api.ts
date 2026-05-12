import type { CheckDetail, CheckListItem, Store } from "./types";

const BASE = "/api";

export async function fetchChecks(params?: { store_id?: string; skip?: number; limit?: number }): Promise<CheckListItem[]> {
  const q = new URLSearchParams();
  if (params?.store_id) q.set("store_id", params.store_id);
  if (params?.skip) q.set("skip", String(params.skip));
  if (params?.limit) q.set("limit", String(params.limit));
  const res = await fetch(`${BASE}/checks/?${q}`);
  if (!res.ok) throw new Error("Failed to fetch checks");
  return res.json();
}

export async function fetchCheck(id: string): Promise<CheckDetail> {
  const res = await fetch(`${BASE}/checks/${id}`);
  if (!res.ok) throw new Error("Check not found");
  return res.json();
}

export async function fetchStores(): Promise<Store[]> {
  const res = await fetch(`${BASE}/stores/`);
  if (!res.ok) throw new Error("Failed to fetch stores");
  return res.json();
}

export async function createStore(name: string, address?: string): Promise<Store> {
  const res = await fetch(`${BASE}/stores/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, address }),
  });
  if (!res.ok) throw new Error("Failed to create store");
  return res.json();
}
