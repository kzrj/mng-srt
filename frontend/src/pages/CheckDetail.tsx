import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { fetchCheck } from "../api";
import type { CheckDetail as CheckDetailType } from "../types";

const CONFIDENCE_COLOR: Record<string, string> = {
  high: "#2dc653",
  medium: "#f4a261",
  low: "#e63946",
};

const SHELF_LABEL: Record<string, string> = {
  top: "Верхняя",
  middle: "Средняя",
  bottom: "Нижняя",
};

export default function CheckDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [check, setCheck] = useState<CheckDetailType | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = async () => {
    try {
      const data = await fetchCheck(id!);
      setCheck(data);
    } catch (e) {
      setError(String(e));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // poll while processing
    const interval = setInterval(async () => {
      const data = await fetchCheck(id!).catch(() => null);
      if (data) {
        setCheck(data);
        if (data.status === "done" || data.status === "error") clearInterval(interval);
      }
    }, 4000);
    return () => clearInterval(interval);
  }, [id]);

  if (loading) return <p>Загрузка...</p>;
  if (error) return <p style={{ color: "red" }}>{error}</p>;
  if (!check) return <p>Не найдено</p>;

  const photoUrl = `/uploads/${check.photo_path.split(/[\\/]/).pop()}`;

  return (
    <div style={{ maxWidth: 960 }}>
      <button onClick={() => navigate(-1)} style={{ background: "#aaa", marginBottom: 20 }}>← Назад</button>

      <h2 style={{ fontSize: 18, fontWeight: 700, marginBottom: 4 }}>Проверка #{check.id}</h2>
      <p style={{ color: "#888", marginBottom: 20, fontSize: 13 }}>
        {new Date(check.created_at).toLocaleString("ru-RU")}
        {check.merchandiser && ` · ${check.merchandiser.full_name || check.merchandiser.username}`}
        {check.store && ` · ${check.store.name}`}
      </p>

      <div style={{ display: "grid", gridTemplateColumns: "minmax(0,1fr) minmax(0,1fr)", gap: 24 }}>
        {/* photo */}
        <div>
          <img
            src={photoUrl}
            alt="shelf photo"
            style={{ width: "100%", borderRadius: 8, border: "1px solid #e0e0e0", maxHeight: 500, objectFit: "contain", background: "#000" }}
          />
          {check.photo_quality && (
            <p style={{ marginTop: 8, fontSize: 13, color: "#666" }}>
              Качество: <strong>{check.photo_quality}</strong>
              {check.photo_issues?.length ? ` · Проблемы: ${check.photo_issues.join(", ")}` : ""}
            </p>
          )}
        </div>

        {/* results */}
        <div>
          {check.status === "pending" || check.status === "processing" ? (
            <div style={{ textAlign: "center", padding: 40, color: "#888" }}>
              <p style={{ fontSize: 24, marginBottom: 12 }}>⏳</p>
              <p>Обрабатываем фото...</p>
            </div>
          ) : check.status === "error" ? (
            <div style={{ background: "#fff0f0", borderRadius: 8, padding: 16 }}>
              <p style={{ color: "#e63946", fontWeight: 600 }}>Ошибка обработки</p>
              <p style={{ marginTop: 8, fontSize: 13, color: "#555" }}>{check.error_message}</p>
            </div>
          ) : check.products.length === 0 ? (
            <p style={{ color: "#888" }}>Товары не распознаны</p>
          ) : (
            <>
              <h3 style={{ marginBottom: 12, fontSize: 15 }}>Распознано товаров: {check.products.length}</h3>
              <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                {check.products.map((p, index) => (
                  <div
                    key={`${index}-${p.brand ?? ""}-${p.product_name ?? ""}-${p.shelf_level ?? ""}`}
                    style={{
                      background: "#fff",
                      border: "1px solid #e8e8ee",
                      borderRadius: 8,
                      padding: "10px 14px",
                    }}
                  >
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
                      <div>
                        <span style={{ fontWeight: 600 }}>{p.brand ?? "—"}</span>
                        {p.product_name && <span style={{ color: "#555", marginLeft: 6 }}>{p.product_name}</span>}
                      </div>
                      {p.confidence && (
                        <span
                          style={{
                            background: CONFIDENCE_COLOR[p.confidence] ?? "#aaa",
                            color: "#fff",
                            borderRadius: 4,
                            padding: "1px 7px",
                            fontSize: 11,
                          }}
                        >
                          {p.confidence}
                        </span>
                      )}
                    </div>
                    <div style={{ marginTop: 4, fontSize: 12, color: "#888", display: "flex", gap: 12 }}>
                      {p.category && <span>{p.category}</span>}
                      {p.shelf_level && <span>{SHELF_LABEL[p.shelf_level] ?? p.shelf_level} полка</span>}
                      {p.total_facings != null && <span>{p.total_facings} фейсинг{p.total_facings !== 1 ? "ов" : ""}</span>}
                    </div>
                  </div>
                ))}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
