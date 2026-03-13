"use client";
import { useAuthStore } from "@/stores/authStore";
import api from "@/lib/api";
import type { LoginRequest, RegisterRequest } from "@/types/auth";
import { useRouter } from "next/navigation";

export function useAuth() {
  const { user, token, setAuth, clearAuth, isAuthenticated } = useAuthStore();
  const router = useRouter();

  const login = async (data: LoginRequest) => {
    const res = await api.post("/auth/login", data);
    const { access_token } = res.data;
    const meRes = await api.get("/auth/me", {
      headers: { Authorization: `Bearer ${access_token}` },
    });
    setAuth(meRes.data, access_token);
    router.push("/projects");
  };

  const register = async (data: RegisterRequest) => {
    await api.post("/auth/register", data);
    await login({ email: data.email, password: data.password });
  };

  const logout = () => {
    clearAuth();
    router.push("/auth/login");
  };

  return { user, token, isAuthenticated, login, register, logout };
}
