export type Role = "candidate" | "recruiter" | "admin";

export interface User { id: number; email: string; first_name: string; last_name: string; role: Role; is_active?: boolean; }

export interface Resume {
  id: number; user_id: number; title: string; summary?: string | null; experience_years: number;
  salary_expectation?: number | null; city?: string | null; skills: string[];
}

export interface Vacancy {
  id: number; recruiter_id: number; title: string; description?: string | null; company?: string | null;
  salary_min?: number | null; salary_max?: number | null; city?: string | null;
  status: "draft" | "active" | "closed"; required_skills: string[];
}

export interface Application {
  id: number; vacancy_id: number; candidate_id: number; resume_id: number;
  status: "new" | "viewed" | "rejected" | "invited";
}

export function errorText(e: unknown): string {
  const detail = (e as { response?: { data?: { detail?: unknown } } })?.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) return detail.map((d) => d.msg ?? JSON.stringify(d)).join("; ");
  return "Ошибка запроса";
}
