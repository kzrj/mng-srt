import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { createStore, fetchChecks, fetchStores, uploadCheckPhoto } from "../api";
import type { CheckListItem, Store } from "../types";

const STATUS_COLOR: Record<string, string> = {
  pending: "#f4a261",
  processing: "#4361ee",
  done: "#2dc653",
  error: "#e63946",
};

const QUALITY_LABEL: Record<string, string> = {
  good: "Хорошее",
  acceptable: "Норм",
  poor: "Плохое",
};

function StatusBadge({ status }: { status: string }) {
  return (
    <span
      style={{
        background: STATUS_COLOR[status] ?? "#aaa",
        color: "#fff",
        borderRadius: 4,
        padding: "2px 8px",
        fontSize: 12,
        fontWeight: 600,
      }}
    >
      {status}
    </span>
  );
}

function useInterval(fn: () => void, ms: number) {
  const ref = useRef(fn);
  ref.current = fn;
  useEffect(() => {
    const id = setInterval(() => ref.current(), ms);
    return () => clearInterval(id);
  }, [ms]);
}

export default function Dashboard() {
  const navigate = useNavigate();
  const [checks, setChecks] = useState<CheckListItem[]>([]);
  const [stores, setStores] = useState<Store[]>([]);
  const [filterStore, setFilterStore] = useState<string | "">("");
  const [loading, setLoading] = useState(true);

  // new store form
  const [showStoreForm, setShowStoreForm] = useState(false);
  const [newStoreName, setNewStoreName] = useState("");
  const [newStoreAddr, setNewStoreAddr] = useState("");

  const fileInputRef = useRef<HTMLInputElement>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState("");

  const load = async () => {
    try {
      const data = await fetchChecks(filterStore ? { store_id: filterStore } : undefined);
      setChecks(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStores().then(setStores);
  }, []);

  useEffect(() => {
    setLoading(true);
    load();
  }, [filterStore]);

  // auto-refresh every 5s if any check is still processing
  useInterval(() => {
    const hasActive = checks.some((c) => c.status === "pending" || c.status === "processing");
    if (hasActive) load();
  }, 5000);

  const handleCreateStore = async () => {
    if (!newStoreName.trim()) return;
    const s = await createStore(newStoreName.trim(), newStoreAddr.trim() || undefined);
    setStores((prev) => [...prev, s]);
    setNewStoreName("");
    setNewStoreAddr("");
    setShowStoreForm(false);
  };

  const handlePickPhoto = () => {
    setUploadError("");
    fileInputRef.current?.click();
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file || !file.type.startsWith("image/")) {
      setUploadError("Выберите файл изображения.");
      return;
    }
    setUploading(true);
    setUploadError("");
    try {
      const { check_id } = await uploadCheckPhoto(file, {
        storeId: filterStore || undefined,
      });
      await load();
      navigate(`/checks/${check_id}`);
    } catch (err) {
      setUploadError(err instanceof Error ? err.message : "Не удалось загрузить фото");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20 }}>
        <h1 style={{ fontSize: 20, fontWeight: 700 }}>Проверки</h1>
        <div style={{ display: "flex", gap: 12, alignItems: "center", flexWrap: "wrap" }}>
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            style={{ display: "none" }}
            onChange={handleFileChange}
          />
          <button type="button" onClick={handlePickPhoto} disabled={uploading}>
            {uploading ? "Загрузка…" : "Загрузить фото"}
          </button>
          <select
            value={filterStore}
            onChange={(e) => setFilterStore(e.target.value || "")}
            style={{ padding: "6px 10px", borderRadius: 6, border: "1px solid #ddd" }}
          >
            <option value="">Все магазины</option>
            {stores.map((s) => (
              <option key={s.id} value={s.id}>{s.name}</option>
            ))}
          </select>
          <span style={{ fontSize: 12, color: "#666", maxWidth: 220 }}>
            Для привязки к магазину выберите его в списке до загрузки.
          </span>
          <button onClick={() => setShowStoreForm((v) => !v)}>+ Магазин</button>
          <button onClick={load}>Обновить</button>
        </div>
      </div>

      {uploadError ? (
        <p style={{ color: "#c0392b", marginBottom: 12, fontSize: 14 }}>{uploadError}</p>
      ) : null}

      {showStoreForm && (
        <div style={{ background: "#fff", borderRadius: 8, padding: 16, marginBottom: 20, border: "1px solid #e0e0e0", maxWidth: 400 }}>
          <h3 style={{ marginBottom: 12 }}>Новый магазин</h3>
          <input
            placeholder="Название *"
            value={newStoreName}
            onChange={(e) => setNewStoreName(e.target.value)}
            style={{ display: "block", width: "100%", padding: "6px 10px", marginBottom: 8, border: "1px solid #ddd", borderRadius: 6 }}
          />
          <input
            placeholder="Адрес"
            value={newStoreAddr}
            onChange={(e) => setNewStoreAddr(e.target.value)}
            style={{ display: "block", width: "100%", padding: "6px 10px", marginBottom: 12, border: "1px solid #ddd", borderRadius: 6 }}
          />
          <div style={{ display: "flex", gap: 8 }}>
            <button onClick={handleCreateStore} disabled={!newStoreName.trim()}>Создать</button>
            <button onClick={() => setShowStoreForm(false)} style={{ background: "#aaa" }}>Отмена</button>
          </div>
        </div>
      )}

      {loading ? (
        <p>Загрузка...</p>
      ) : checks.length === 0 ? (
        <p style={{ color: "#888" }}>
          Проверок пока нет. Загрузите фото кнопкой выше или отправьте через Telegram-бота.
        </p>
      ) : (
        <div style={{ overflowX: "auto" }}>
          <table style={{ width: "100%", borderCollapse: "collapse", background: "#fff", borderRadius: 8, overflow: "hidden" }}>
            <thead>
              <tr style={{ background: "#f0f0f5", textAlign: "left" }}>
                <th style={th}>ID</th>
                <th style={th}>Дата</th>
                <th style={th}>Мерчендайзер</th>
                <th style={th}>Магазин</th>
                <th style={th}>Качество фото</th>
                <th style={th}>Товаров</th>
                <th style={th}>Статус</th>
              </tr>
            </thead>
            <tbody>
              {checks.map((c) => (
                <tr
                  key={c.id}
                  onClick={() => navigate(`/checks/${c.id}`)}
                  style={{ cursor: "pointer", borderBottom: "1px solid #f0f0f0" }}
                  onMouseEnter={(e) => (e.currentTarget.style.background = "#f8f8ff")}
                  onMouseLeave={(e) => (e.currentTarget.style.background = "")}
                >
                  <td style={td}>#{c.id}</td>
                  <td style={td}>{new Date(c.created_at).toLocaleString("ru-RU")}</td>
                  <td style={td}>{c.merchandiser?.display_name ?? `tg:${c.merchandiser_id}`}</td>
                  <td style={td}>{c.store?.name ?? "—"}</td>
                  <td style={td}>{c.photo_quality ? QUALITY_LABEL[c.photo_quality] ?? c.photo_quality : "—"}</td>
                  <td style={td}>{c.product_count}</td>
                  <td style={td}><StatusBadge status={c.status} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

const th: React.CSSProperties = { padding: "10px 14px", fontWeight: 600, fontSize: 13 };
const td: React.CSSProperties = { padding: "10px 14px" };
