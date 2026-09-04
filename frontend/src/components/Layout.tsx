import { Link, Outlet, Navigate } from "react-router-dom";
import { useAuth } from "../auth";

export default function Layout() {
  const { user, loading, logout } = useAuth();
  if (loading) return <main>Загрузка…</main>;
  if (!user) return <Navigate to="/login" replace />;
  return (
    <>
      <header>
        <Link to="/vacancies">Вакансии</Link>
        {user.role === "candidate" && <Link to="/resumes">Мои резюме</Link>}
        {user.role === "candidate" && <Link to="/applications">Мои отклики</Link>}
        {user.role !== "candidate" && <Link to="/resumes">Поиск резюме</Link>}
        {user.role === "admin" && <Link to="/users">Пользователи</Link>}
        <span className="spacer" />
        <span>{user.first_name} {user.last_name} ({user.role})</span>
        <button className="secondary" onClick={logout}>Выйти</button>
      </header>
      <main><Outlet /></main>
    </>
  );
}
