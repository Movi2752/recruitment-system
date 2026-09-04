import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import api from "../api/client";
import { Application, Resume, Vacancy, errorText } from "../api/types";
import { useAuth } from "../auth";

const STATUSES = ["new", "viewed", "rejected", "invited"] as const;

export default function ApplicationsPage() {
  const { vacancyId } = useParams();
  const { user } = useAuth();
  const [apps, setApps] = useState<Application[]>([]);
  const [resumes, setResumes] = useState<Record<number, Resume>>({});
  const [vacancies, setVacancies] = useState<Record<number, Vacancy>>({});
  const [error, setError] = useState("");
  const forVacancy = Boolean(vacancyId);

  const load = async () => {
    setError("");
    try {
      const list = forVacancy
        ? (await api.get<Application[]>(`/vacancies/${vacancyId}/applications`)).data
        : (await api.get<Application[]>("/applications/my")).data;
      setApps(list);
      if (forVacancy) {
        const rs: Record<number, Resume> = {};
        await Promise.all(list.map(async (a) => { try { rs[a.resume_id] = (await api.get<Resume>(`/resumes/${a.resume_id}`)).data; } catch { /* нет доступа */ } }));
        setResumes(rs);
      } else {
        const vs: Record<number, Vacancy> = {};
        await Promise.all(list.map(async (a) => { try { vs[a.vacancy_id] = (await api.get<Vacancy>(`/vacancies/${a.vacancy_id}`)).data; } catch { /* закрыта */ } }));
        setVacancies(vs);
      }
    } catch (e) { setError(errorText(e)); }
  };
  useEffect(() => { load(); }, [vacancyId]);

  const setStatus = async (id: number, status: string) => {
    try { await api.put(`/applications/${id}/status`, { status }); await load(); } catch (e) { setError(errorText(e)); }
  };

  return (
    <>
      <h1>{forVacancy ? `Отклики на вакансию №${vacancyId}` : "Мои отклики"}</h1>
      {error && <div className="error">{error}</div>}
      {apps.length === 0 && <div className="muted">Откликов нет</div>}
      {apps.length > 0 && (
        <table>
          <thead><tr><th>№</th><th>{forVacancy ? "Резюме" : "Вакансия"}</th><th>Статус</th>{forVacancy && <th>Изменить</th>}</tr></thead>
          <tbody>
            {apps.map((a) => (
              <tr key={a.id}>
                <td>{a.id}</td>
                <td>{forVacancy
                  ? (resumes[a.resume_id] ? `${resumes[a.resume_id].title} (${resumes[a.resume_id].city ?? "—"}, ${resumes[a.resume_id].skills.join(", ")})` : `резюме №${a.resume_id}`)
                  : (vacancies[a.vacancy_id]?.title ?? `вакансия №${a.vacancy_id}`)}</td>
                <td>{a.status}</td>
                {forVacancy && user?.role !== "candidate" && (
                  <td><select value={a.status} onChange={(e) => setStatus(a.id, e.target.value)}>
                    {STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
                  </select></td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  );
}
