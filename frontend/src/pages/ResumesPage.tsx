import { FormEvent, useEffect, useState } from "react";
import api from "../api/client";
import { Resume, errorText } from "../api/types";
import { useAuth } from "../auth";

const empty = { title: "", summary: "", experience_years: 0, salary_expectation: "", city: "", skills: "" };

function ResumeCard({ r, onDelete }: { r: Resume; onDelete?: (id: number) => void }) {
  return (
    <div className="card">
      <h3>{r.title}</h3>
      <div className="muted">{r.city || "—"} · стаж {r.experience_years} лет · ожидания {r.salary_expectation ?? "—"} ₽ · id {r.id}</div>
      <p>{r.summary}</p>
      <div>{r.skills.map((s) => <span className="tag" key={s}>{s}</span>)}</div>
      {onDelete && <div className="row" style={{ marginTop: 8 }}><button className="danger" onClick={() => onDelete(r.id)}>Удалить</button></div>}
    </div>
  );
}

export default function ResumesPage() {
  const { user } = useAuth();
  const [items, setItems] = useState<Resume[]>([]);
  const [form, setForm] = useState(empty);
  const [filter, setFilter] = useState({ skills: "", city: "", min_experience: "", salary_max: "" });
  const [error, setError] = useState("");
  const isCandidate = user?.role === "candidate";

  const load = async () => {
    setError("");
    try {
      if (isCandidate) setItems((await api.get<Resume[]>("/resumes/my")).data);
      else {
        const params = Object.fromEntries(Object.entries(filter).filter(([, v]) => v !== ""));
        setItems((await api.get<Resume[]>("/resumes/", { params })).data);
      }
    } catch (e) { setError(errorText(e)); }
  };
  useEffect(() => { load(); }, []);

  const create = async (e: FormEvent) => {
    e.preventDefault(); setError("");
    try {
      await api.post("/resumes/", {
        ...form, salary_expectation: form.salary_expectation ? Number(form.salary_expectation) : null,
        experience_years: Number(form.experience_years), skills: form.skills.split(",").map((s) => s.trim()).filter(Boolean),
      });
      setForm(empty); await load();
    } catch (err) { setError(errorText(err)); }
  };
  const remove = async (id: number) => { await api.delete(`/resumes/${id}`); await load(); };
  const set = (k: string) => (e: { target: { value: string } }) => setForm({ ...form, [k]: e.target.value });
  const setF = (k: string) => (e: { target: { value: string } }) => setFilter({ ...filter, [k]: e.target.value });

  return (
    <>
      <h1>{isCandidate ? "Мои резюме" : "Поиск резюме"}</h1>
      {isCandidate ? (
        <form className="card" onSubmit={create}>
          <label>Желаемая должность<input value={form.title} onChange={set("title")} required /></label>
          <label>Описание опыта<textarea value={form.summary} onChange={set("summary")} rows={3} /></label>
          <div className="row">
            <label>Стаж, лет<input type="number" min={0} value={form.experience_years} onChange={set("experience_years")} /></label>
            <label>Ожидаемая зарплата, ₽<input type="number" value={form.salary_expectation} onChange={set("salary_expectation")} /></label>
            <label>Город<input value={form.city} onChange={set("city")} /></label>
          </div>
          <label>Навыки через запятую<input value={form.skills} onChange={set("skills")} placeholder="Python, PostgreSQL" /></label>
          {error && <div className="error">{error}</div>}
          <div><button type="submit">Создать резюме</button></div>
        </form>
      ) : (
        <form className="card inline" onSubmit={(e) => { e.preventDefault(); load(); }}>
          <label>Навыки<input value={filter.skills} onChange={setF("skills")} placeholder="python, sql" /></label>
          <label>Город<input value={filter.city} onChange={setF("city")} /></label>
          <label>Стаж от, лет<input type="number" value={filter.min_experience} onChange={setF("min_experience")} /></label>
          <label>Зарплата до, ₽<input type="number" value={filter.salary_max} onChange={setF("salary_max")} /></label>
          <button type="submit">Найти</button>
          {error && <div className="error">{error}</div>}
        </form>
      )}
      {items.length === 0 && <div className="muted">Ничего не найдено</div>}
      {items.map((r) => <ResumeCard key={r.id} r={r} onDelete={isCandidate || user?.role === "admin" ? remove : undefined} />)}
    </>
  );
}
