const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const STORAGE_KEY = "galika_api_key";
const STORAGE_BASE = "galika_api_base";

export function getApiUrl(): string {
  if (typeof window === "undefined") return API_URL;
  return localStorage.getItem(STORAGE_BASE) || API_URL;
}

export function getApiKey(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(STORAGE_KEY);
}

export function setApiSettings(baseUrl: string, apiKey: string): void {
  if (typeof window === "undefined") return;
  localStorage.setItem(STORAGE_BASE, baseUrl.replace(/\/$/, ""));
  localStorage.setItem(STORAGE_KEY, apiKey);
}

export interface ProjectSummary {
  id: string;
  name: string;
  previewUrl: string;
  createdAt: string;
}

function isNetworkError(e: unknown): boolean {
  if (e instanceof TypeError && e.message === "Failed to fetch") return true;
  if (e instanceof Error && /fetch|network|connection refused/i.test(e.message)) return true;
  return false;
}

export function apiConnectionHint(apiUrl: string): string {
  return `Не вдалося підключитися до API (${apiUrl}). Переконайтеся, що сервер запущено, наприклад: cd apps/api-server && uvicorn app.main:app --reload`;
}

export async function fetchProjects(apiUrl: string, apiKey: string): Promise<ProjectSummary[]> {
  try {
    const res = await fetch(`${apiUrl}/api/v1/projects`, {
      headers: { "X-API-Key": apiKey },
    });
    if (!res.ok) throw new Error(await res.text().then((t) => t || "Failed to load projects"));
    const data = await res.json();
    return data.projects || [];
  } catch (e) {
    if (isNetworkError(e)) throw new Error(apiConnectionHint(apiUrl));
    throw e;
  }
}

export interface ProjectDetail {
  id: string;
  name: string;
  width?: number;
  height?: number;
  sizeKb?: number;
  createdAt?: string;
  previewUrl: string;
}

export async function fetchProject(
  apiUrl: string,
  apiKey: string,
  projectId: string
): Promise<ProjectDetail> {
  try {
    const res = await fetch(`${apiUrl}/api/v1/projects/${projectId}`, {
      headers: { "X-API-Key": apiKey },
    });
    if (!res.ok) throw new Error(await res.text().then((t) => t || "Project not found"));
    return res.json();
  } catch (e) {
    if (isNetworkError(e)) throw new Error(apiConnectionHint(apiUrl));
    throw e;
  }
}

export function previewUrlWithToken(apiUrl: string, projectId: string, apiKey: string): string {
  return `${apiUrl}/api/v1/projects/${projectId}/preview?token=${encodeURIComponent(apiKey)}`;
}

export function bannerZipUrl(apiUrl: string, projectId: string, apiKey: string): string {
  return `${apiUrl}/api/v1/projects/${projectId}/banner.zip?token=${encodeURIComponent(apiKey)}`;
}
