import { useEffect, useState } from "react";
import api from "../api/client";
import { User, errorText } from "../api/types";

export default function UsersPage() {
  const [users, setUsers] = useState<User[]>([]);
  const [error, setError] = useState("");
  const load = async () => { try { setUsers((await api.get<User[]>("/auth/users")).data); } catch (e) { setError(errorText(e)); } };
  useEffect(() => { load(); }, []);
  const toggle = async (u: User) => {
    try { await api.put(`/auth/users/${u.id}/block`, null, { params: { is_active: !u.is_active } }); await load(); }
    catch (e) { setError(errorText(e)); }
  };
  return (
    <>
      <h1>Пользователи</h1>
      {error && <div className="error">{error}</div>}
      <table>
        <thead><tr><th>ID</th><th>Почта</th><th>Имя</th><th>Роль</th><th>Активен</th><th></th></tr></thead>
        <tbody>
          {users.map((u) => (
            <tr key={u.id}>
              <td>{u.id}</td><td>{u.email}</td><td>{u.first_name} {u.last_name}</td><td>{u.role}</td><td>{u.is_active ? "да" : "нет"}</td>
              <td>{u.role !== "admin" && <button className={u.is_active ? "danger" : "secondary"} onClick={() => toggle(u)}>{u.is_active ? "Заблокировать" : "Разблокировать"}</button>}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}
