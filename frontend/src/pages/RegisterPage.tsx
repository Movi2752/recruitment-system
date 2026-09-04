import { FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api/client";
import { errorText } from "../api/types";

export default function RegisterPage() {
  const [form, setForm] = useState({ email: "", password: "", first_name: "", last_name: "", role: "candidate" });
  const [error, setError] = useState(""); const nav = useNavigate();
  const set = (k: string) => (e: { target: { value: string } }) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e: FormEvent) => {
    e.preventDefault(); setError("");
    try { await api.post("/auth/register", form); nav("/login"); }
    catch (err) { setError(errorText(err)); }
  };
  return (
    <main>
      <h1>Регистрация</h1>
      <form className="card" onSubmit={submit}>
        <label>Электронная почта<input type="email" value={form.email} onChange={set("email")} required /></label>
        <label>Пароль<input type="password" value={form.password} onChange={set("password")} required minLength={6} /></label>
        <label>Имя<input value={form.first_name} onChange={set("first_name")} required /></label>
        <label>Фамилия<input value={form.last_name} onChange={set("last_name")} required /></label>
        <label>Роль
          <select value={form.role} onChange={set("role")}>
            <option value="candidate">Соискатель</option>
            <option value="recruiter">Рекрутер</option>
          </select>
        </label>
        {error && <div className="error">{error}</div>}
        <div className="row"><button type="submit">Зарегистрироваться</button><Link to="/login">Уже есть аккаунт</Link></div>
      </form>
    </main>
  );
}
