import { FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api/client";
import { errorText } from "../api/types";
import { useAuth } from "../auth";

export default function LoginPage() {
  const [email, setEmail] = useState(""); const [password, setPassword] = useState("");
  const [error, setError] = useState(""); const { login } = useAuth(); const nav = useNavigate();

  const submit = async (e: FormEvent) => {
    e.preventDefault(); setError("");
    try {
      const { data } = await api.post("/auth/login", { email, password });
      await login(data.access_token); nav("/vacancies");
    } catch (err) { setError(errorText(err)); }
  };
  return (
    <main>
      <h1>Вход</h1>
      <form className="card" onSubmit={submit}>
        <label>Электронная почта<input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required /></label>
        <label>Пароль<input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required /></label>
        {error && <div className="error">{error}</div>}
        <div className="row"><button type="submit">Войти</button><Link to="/register">Регистрация</Link></div>
      </form>
    </main>
  );
}
