import { createContext, useContext, useEffect, useState, ReactNode } from "react";
import api from "./api/client";
import { User } from "./api/types";

interface AuthCtx { user: User | null; loading: boolean; login: (t: string) => Promise<void>; logout: () => void; }
const Ctx = createContext<AuthCtx>({ user: null, loading: true, login: async () => {}, logout: () => {} });

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    if (!localStorage.getItem("access_token")) { setUser(null); setLoading(false); return; }
    try { setUser((await api.get<User>("/auth/me")).data); }
    catch { localStorage.removeItem("access_token"); setUser(null); }
    finally { setLoading(false); }
  };
  useEffect(() => { load(); }, []);

  const login = async (token: string) => { localStorage.setItem("access_token", token); setLoading(true); await load(); };
  const logout = () => { localStorage.removeItem("access_token"); setUser(null); };
  return <Ctx.Provider value={{ user, loading, login, logout }}>{children}</Ctx.Provider>;
}

export const useAuth = () => useContext(Ctx);
