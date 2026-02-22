"use client";

import { Layers } from "lucide-react";
import { useEffect, useState } from "react";
import Link from "next/link";
import {
  getApiKey,
  getApiUrl,
  setApiSettings,
  fetchProjects,
  type ProjectSummary,
} from "@/lib/api";

export default function Home() {
  const [apiKey, setApiKeyState] = useState<string | null>(null);
  const [apiBase, setApiBaseState] = useState("");
  const [projects, setProjects] = useState<ProjectSummary[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [inputKey, setInputKey] = useState("");
  const [inputBase, setInputBase] = useState("");

  useEffect(() => {
    const key = getApiKey();
    const base = getApiUrl();
    setApiKeyState(key);
    setApiBaseState(base);
    setInputKey(key || "");
    setInputBase(base || "http://localhost:8000");
  }, []);

  useEffect(() => {
    if (!apiKey || !apiBase) {
      setProjects([]);
      return;
    }
    setLoading(true);
    setError(null);
    fetchProjects(apiBase, apiKey)
      .then(setProjects)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [apiKey, apiBase]);

  const handleSave = () => {
    const base = (inputBase || "http://localhost:8000").trim().replace(/\/$/, "");
    const key = inputKey.trim();
    if (!key) return;
    setApiSettings(base, key);
    setApiKeyState(key);
    setApiBaseState(base);
  };

  return (
    <main className="min-h-screen bg-gray-50 text-gray-900 p-6 md:p-12">
      <div className="max-w-3xl mx-auto">
        <div className="flex items-center gap-3 mb-8">
          <Layers className="w-10 h-10 text-blue-600" />
          <h1 className="text-2xl font-bold">HTML5 Banner Convertor</h1>
        </div>

        <div className="bg-white rounded-lg border border-gray-200 p-6 mb-8">
          <h2 className="text-sm font-medium text-gray-700 mb-2">API settings</h2>
          <p className="text-sm text-gray-500 mb-4">
            Use the same API key in the AE plugin. For testing use <code className="bg-gray-100 px-1 rounded">test_token_123</code>.
            Ensure the API server is running (e.g. <code className="bg-gray-100 px-1 rounded text-xs">uvicorn app.main:app --reload</code> in <code className="bg-gray-100 px-1 rounded text-xs">apps/api-server</code>).
          </p>
          <div className="space-y-3">
            <div>
              <label className="block text-xs text-gray-500 mb-1">API Base URL</label>
              <input
                type="text"
                value={inputBase}
                onChange={(e) => setInputBase(e.target.value)}
                placeholder="http://localhost:8000"
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">API Key</label>
              <input
                type="password"
                value={inputKey}
                onChange={(e) => setInputKey(e.target.value)}
                placeholder="API Key"
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm"
              />
            </div>
            <button
              type="button"
              onClick={handleSave}
              className="px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-md hover:bg-blue-700"
            >
              Save & load projects
            </button>
          </div>
        </div>

        {error && (
          <div className="mb-4 p-4 bg-amber-50 border border-amber-200 rounded-md text-sm text-amber-800" role="alert">
            <p className="font-medium mb-1">Помилка з’єднання з API</p>
            <p className="whitespace-pre-wrap">{error}</p>
          </div>
        )}

        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h2 className="text-sm font-medium text-gray-700 mb-4">Projects</h2>
          {!apiKey ? (
            <p className="text-sm text-gray-500">Enter your API key above to see projects.</p>
          ) : loading ? (
            <p className="text-sm text-gray-500">Loading…</p>
          ) : projects.length === 0 ? (
            <p className="text-sm text-gray-500">No projects yet. Convert a composition from the AE plugin.</p>
          ) : (
            <ul className="space-y-2">
              {projects.map((p) => (
                <li key={p.id}>
                  <Link
                    href={`/project/${p.id}`}
                    className="block p-3 rounded-md border border-gray-200 hover:bg-gray-50 text-sm font-medium text-blue-600"
                  >
                    {p.name || "Untitled"} <span className="text-gray-400 font-normal">({p.id.slice(0, 8)}…)</span>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </main>
  );
}
