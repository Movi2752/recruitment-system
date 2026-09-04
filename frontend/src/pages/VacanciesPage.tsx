import { FormEvent, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../api/client";
import { Vacancy, Resume, errorText } from "../api/types";
import { useAuth } from "../auth";

const empty = { title: "", description: "", company: "", salary_min: "", salary_max: "", city: "", status: "active", required_skills: "" };

export default function VacanciesPage() {
  const { user } = useAuth();
  const [items, setItems] = useState<Vacancy[]>([]);
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [form, setForm] = useState(empty);
  const [filter, setFilter] = useState({ skills: "", city: "", salary_min: "" });
  const [mine, setMine] = useState(false);
  const [error, setError] = useState(""); const [info, setInfo] = useState("");
  const isRecruiter = user?.role === "recruiter"; const isCandidate = user?.role === "candidate";

  const load = async () => {
    setError("");
    try {
      const params: Record<string, string | boolean> = Object.fromEntries(Object.entries(filter).filter(([, v]) => v !== ""));
      if (mine) params.mine = true;
      setItems((await api.get<Vacancy[]>("/vacancies/", { params })).data);
      if (isCandidate) setResumes((await api.get<Resume[]>("/resumes/my")).data);
    } catch (e) { setError(errorText(e)); }
  };
  useEffect(() => { load(); }, [mine]);

  const create = async (e: FormEvent) => {
    e.preventDefault(); setError("");
    try {
      await api.post("/vacancies/", {
        ...form, salary_min: form.salary_min ? Number(form.salary_min) : null, salary_max: form.salary_max ? Number(form.salary_max) : null,
        required_skills: form.required_skills.split(",").map((s) => s.trim()).filter(Boolean),
      });
      setForm(empty); await load();
    } catch (err) { setError(errorText(err)); }
  };
  const apply = async (vacancyId: number, resumeId: number) => {
    setError(""); setInfo("");
    try { await api.post(`/vacancies/${vacancyId}/apply`, { resume_id: resumeId }); setInfo("Отклик отправлен"); }
    catch (err) { setError(errorText(err)); }
  };
  const setStatus = async (v: Vacancy, status: string) => { await api.put(`/vacancies/${v.id}`, { status }); await load(); };
  const remove = async (id: number) => { await api.delete(`/vacancies/${id}`); await load(); };
  const set = (k: string) => (e: { target: { value: string } }) => setForm({ ...form, [k]: e.target.value });
  const setF = (k: string) => (e: { target: { value: string } }) => setFilter({ ...filter, [k]: e.target.value });

  return (
    <>
      <h1>Вакансии</h1>
      {isRecruiter && (
        <form className="card" onSubmit={create}>
          <label>Название<input value={form.title} onChange={set("title")} required /></label>
          <label>Описание<textarea value={form.description} onChange={set("description")} rows={3} /></label>
          <div className="row">
            <label>Компания<input value={form.company} onChange={set("company")} /></label>
            <label>Зарплата от<input type="number" value={form.salary_min} onChange={set("salary_min")} /></label>
            <label>Зарплата до<input type="number" value={form.salary_max} onChange={set("salary_max")} /></label>
            <label>Город<input value={form.city} onChange={set("city")} /></label>
            <label>Статус<select value={form.status} onChange={set("status")}><option value="active">active</option><option value="draft">draft</option></select></label>
          </div>
          <label>Требуемые навыки через запятую<input value={form.required_skills} onChange={set("required_skills")} /></label>
          <div><button type="submit">Создать вакансию</button></div>
        </form>
      )}
      <form className="card inline" onSubmit={(e) => { e.preventDefault(); load(); }}>
        <label>Навыки<input value={filter.skills} onChange={setF("skills")} /></label>
        <label>Город<input value={filter.city} onChange={setF("city")} /></label>
        <label>Зарплата от, ₽<input type="number" value={filter.salary_min} onChange={setF("salary_min")} /></label>
        {isRecruiter && <label><span><input type="checkbox" checked={mine} onChange={(e) => setMine(e.target.checked)} /> только мои</span></label>}
        <button type="submit">Найти</button>
      </form>
      {error && <div className="error">{error}</div>}
      {info && <div className="muted">{info}</div>}
      {items.length === 0 && <div className="muted">Вакансий нет</div>}
      {items.map((v) => (
        <div className="card" key={v.id}>
          <h3>{v.title} <span className="muted">· {v.status}</span></h3>
          <div className="muted">{v.company || "—"} · {v.city || "—"} · {v.salary_min ?? "—"}–{v.salary_max ?? "—"} ₽</div>
          <p>{v.description}</p>
          <div>{v.required_skills.map((s) => <span className="tag" key={s}>{s}</span>)}</div>
          <div className="row" style={{ marginTop: 8 }}>
            {isCandidate && resumes.length > 0 && (
              <select onChange={(e) => e.target.value && apply(v.id, Number(e.target.value))} defaultValue="">
                <option value="">Откликнуться резюме…</option>
                {resumes.map((r) => <option key={r.id} value={r.id}>{r.title}</option>)}
              </select>
            )}
            {isCandidate && resumes.length === 0 && <span className="muted">Создайте резюме, чтобы откликнуться</span>}
            {(v.recruiter_id === user?.id || user?.role === "admin") && <Link to={`/vacancies/${v.id}/applications`}>Отклики</Link>}
            {v.recruiter_id === user?.id && v.status !== "closed" && <button className="secondary" onClick={() => setStatus(v, "closed")}>Закрыть</button>}
            {v.recruiter_id === user?.id && v.status === "draft" && <button className="secondary" onClick={() => setStatus(v, "active")}>Опубликовать</button>}
            {(v.recruiter_id === user?.id || user?.role === "admin") && <button className="danger" onClick={() => remove(v.id)}>Удалить</button>}
          </div>
        </div>
      ))}
    </>
  );
}
