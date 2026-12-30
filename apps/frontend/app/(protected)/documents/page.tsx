"use client";

import { ChangeEvent, useEffect, useState } from "react";
import { api, csrfCookie } from "@/lib/api/client";
import type { DocumentSummary } from "@/lib/contracts/generated";
import { Button } from "@/components/ui/button";

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<DocumentSummary[]>([]);
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");

  async function load() {
    try {
      setDocuments(await api.get<DocumentSummary[]>("/documents"));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not load documents");
    }
  }

  useEffect(() => {
    const timer = window.setTimeout(() => {
      api.get<DocumentSummary[]>("/documents").then(setDocuments).catch((caught) => {
        setError(caught instanceof Error ? caught.message : "Could not load documents");
      });
    }, 0);
    return () => window.clearTimeout(timer);
  }, []);

  async function upload(event: ChangeEvent<HTMLInputElement> | "upload") {
    if (event !== "upload" && event.target.files?.[0]) setFile(event.target.files[0]);
  }

  async function submit() {
    if (!file) return;
    const form = new FormData();
    form.set("file", file);
    setStatus("Uploading…");
    setError("");
    try {
      const result = await api.post<{ ingestion_run_id: string; status: string }>(
        "/documents/upload",
        form,
        csrfCookie(),
      );
      setStatus(`Job ${result.ingestion_run_id}: ${result.status}`);
      setFile(null);
      await load();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Upload failed");
      setStatus("");
    }
  }

  async function remove(id: string) {
    await api.post(`/documents/${id}/delete`, {}, csrfCookie());
    await load();
  }

  return (
    <section>
      <div className="flex items-end justify-between gap-4">
        <div>
          <p className="text-sm font-bold uppercase tracking-widest text-accent">Knowledge base</p>
          <h1 className="text-3xl font-bold">Documents</h1>
        </div>
        <label className="rounded-xl border bg-white p-4 shadow-sm">
          <span className="block text-sm font-medium">Upload PDF, office, image, audio, or video</span>
          <input className="mt-2" type="file" onChange={(event) => void upload(event)} />
          <Button className="ml-3" disabled={!file} onClick={() => void submit()}>Ingest</Button>
        </label>
      </div>
      {status && <p className="mt-4 rounded-lg bg-blue-50 p-3 text-blue-800">{status}</p>}
      {error && <p className="mt-4 rounded-lg bg-red-50 p-3 text-red-800" role="alert">{error}</p>}
      <div className="mt-6 grid gap-4 md:grid-cols-2">
        {documents.map((document) => (
          <article key={document.id} className="rounded-xl border bg-white p-5 shadow-sm">
            <div className="flex items-start justify-between gap-4">
              <div>
                <h2 className="font-bold">{document.display_name}</h2>
                <p className="text-sm text-slate-500">{document.status}</p>
              </div>
              <Button
                className="bg-red-600"
                onClick={() => void remove(document.id)}
                aria-label={`Delete ${document.display_name}`}
              >
                Delete
              </Button>
            </div>
          </article>
        ))}
        {!documents.length && <p className="text-slate-600">No documents yet. Upload the first POC source.</p>}
      </div>
    </section>
  );
}
