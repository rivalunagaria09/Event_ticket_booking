import { createContext, useContext, useEffect, useState } from "react";
import { api, tokenStore } from "./api.js";

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try { return JSON.parse(localStorage.getItem("ticketnest_user")); } catch { return null; }
  });

  useEffect(() => {
    if (user) localStorage.setItem("ticketnest_user", JSON.stringify(user));
    else localStorage.removeItem("ticketnest_user");
  }, [user]);

  async function login(email, password) {
    const data = await api("/auth/login", { method: "POST", body: { email, password } });
    tokenStore.set(data.access_token);
    setUser(data.user);
  }

  async function register(full_name, email, password) {
    await api("/auth/register", { method: "POST", body: { full_name, email, password } });
    await login(email, password);
  }

  function logout() {
    tokenStore.clear();
    setUser(null);
  }

  return <AuthContext.Provider value={{ user, login, register, logout }}>{children}</AuthContext.Provider>;
}
