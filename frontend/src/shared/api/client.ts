import axios from "axios";
import type { FieldError, UserInfo, UserRole } from "./api-types";

export type { UserRole };
export type AuthUser = UserInfo;

export interface ApiErrorBody {
  status: number;
  error: string;
  message: string;
  details: FieldError[];
  path: string;
  timestamp: string;
}

export function requireItems<T>(payload: unknown): T[] {
  if (
    typeof payload !== "object" ||
    payload === null ||
    !("items" in payload) ||
    !Array.isArray(payload.items)
  ) {
    throw new Error("Invalid API list response: expected an items array.");
  }
  return payload.items as T[];
}

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/api",
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem("qldt.token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error: unknown) => {
    if (axios.isAxiosError(error) && error.response?.status === 401) {
      window.dispatchEvent(new Event("qldt:unauthorized"));
    }
    return Promise.reject(error);
  },
);

export function readApiError(error: unknown): ApiErrorBody | undefined {
  if (!axios.isAxiosError(error)) return undefined;
  const raw = error.response?.data;
  if (typeof raw !== "object" || raw === null) return undefined;
  const data = raw as Partial<ApiErrorBody>;
  return {
    status: typeof data.status === "number" ? data.status : (error.response?.status ?? 500),
    error: typeof data.error === "string" ? data.error : "HTTP_ERROR",
    message: typeof data.message === "string" ? data.message : "Yêu cầu chưa thành công.",
    details: Array.isArray(data.details) ? data.details : [],
    path: typeof data.path === "string" ? data.path : "",
    timestamp: typeof data.timestamp === "string" ? data.timestamp : "",
  };
}

export async function signIn(username: string, password: string): Promise<AuthUser> {
  const response = await api.post<{ accessToken: string; user: AuthUser }>(
    "/auth/login",
    { username, password },
  );
  sessionStorage.setItem("qldt.token", response.data.accessToken);
  return response.data.user;
}

export async function fetchCurrentUser(): Promise<AuthUser> {
  const response = await api.get<{ user: AuthUser }>("/auth/me");
  return response.data.user;
}

export function clearSession() {
  sessionStorage.removeItem("qldt.token");
}

export function hasSession() {
  return Boolean(sessionStorage.getItem("qldt.token"));
}

export default api;
