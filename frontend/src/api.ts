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

export async function uploadCheckPhoto(
  file: File,
  opts?: { storeId?: string }
): Promise<{ check_id: string; status: string }> {
  const fd = new FormData();
  fd.append("photo", file);
  if (opts?.storeId) fd.append("store_id", opts.storeId);
  const res = await fetch(`${BASE}/checks/upload`, { method: "POST", body: fd });
  if (!res.ok) {
    let msg = `Ошибка загрузки (${res.status})`;
    try {
      const j = (await res.json()) as { detail?: unknown };
      if (typeof j.detail === "string") msg = j.detail;
      else if (Array.isArray(j.detail)) {
        const parts = j.detail.map((x: { msg?: string }) => x.msg).filter(Boolean);
        if (parts.length) msg = parts.join("; ");
      }
    } catch {
      /* ignore */
    }
    throw new Error(msg);
  }
  return res.json();
}
