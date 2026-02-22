"use client";

import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import Link from "next/link";
import {
  getApiKey,
  getApiUrl,
  fetchProject,
  previewUrlWithToken,
  bannerZipUrl,
  type ProjectDetail,
} from "@/lib/api";

export default function ProjectPage() {
  const params = useParams();
  const router = useRouter();
  const id = typeof params.id === "string" ? params.id : params.id?.[0];
  const [project, setProject] = useState<ProjectDetail | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const apiKey = getApiKey();
    const apiUrl = getApiUrl();
    if (!apiKey || !apiUrl || !id) {
      setError("Missing API key or project ID. Set API key on the home page.");
      return;
    }
    fetchProject(apiUrl, apiKey, id)
      .then(setProject)
      .catch((e) => setError(e.message));
  }, [id]);

  if (!id) return null;
  if (error) {
    return (
      <main className="min-h-screen bg-gray-50 p-6">
        <div className="max-w-3xl mx-auto">
          <p className="text-red-600 mb-4">{error}</p>
          <Link href="/" className="text-blue-600 underline">
            Back to dashboard
          </Link>
        </div>
      </main>
    );
  }
  if (!project) {
    return (
      <main className="min-h-screen bg-gray-50 p-6">
        <div className="max-w-3xl mx-auto">Loading…</div>
      </main>
    );
  }

  const apiKey = getApiKey();
  const apiUrl = getApiUrl();
  const previewSrc = apiKey ? previewUrlWithToken(apiUrl, id, apiKey) : "";
  const downloadHref = apiKey ? bannerZipUrl(apiUrl, id, apiKey) : "#";

  return (
    <main className="min-h-screen bg-gray-50 text-gray-900 p-6">
      <div className="max-w-4xl mx-auto">
        <div className="mb-4 flex items-center justify-between">
          <Link href="/" className="text-blue-600 hover:underline text-sm">
            ← Dashboard
          </Link>
        </div>
        <h1 className="text-xl font-bold mb-2">{project.name || "Untitled"}</h1>
        {(project.width != null || project.height != null) && (
          <div className="flex flex-col sm:flex-row sm:items-center gap-4 mb-4">
            <p className="text-sm text-gray-500">
              {project.width}×{project.height}
              {project.createdAt && ` · ${new Date(project.createdAt).toLocaleString()}`}
            </p>
            {project.sizeKb !== undefined && (
              <p className={`text-sm font-medium px-2 py-1 rounded-md inline-block ${
                project.sizeKb > 150 ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'
              }`}>
                {project.sizeKb} KB {project.sizeKb > 150 ? '(Exceeds 150KB Limit!)' : '(Valid Size)'}
              </p>
            )}
          </div>
        )}
        <div className="bg-gray-900 rounded-lg overflow-hidden flex items-center justify-center min-h-[400px] mb-6">
          {previewSrc ? (
            <iframe
              src={previewSrc}
              title="Banner preview"
              className="w-full border-0 bg-white"
              style={{ minHeight: "400px", height: project.height ? `${project.height}px` : "400px" }}
            />
          ) : (
            <p className="text-gray-500 p-4">No preview (set API key on dashboard).</p>
          )}
        </div>
        <a
          href={downloadHref}
          download
          className="inline-flex items-center px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-md hover:bg-blue-700"
        >
          Download banner.zip
        </a>
      </div>
    </main>
  );
}
