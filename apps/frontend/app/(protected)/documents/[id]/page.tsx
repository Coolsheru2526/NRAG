"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { api, csrfCookie } from "@/lib/api/client";
import { Button } from "@/components/ui/button";

type DocumentDetail = {
  id: string;
  display_name: string;
  status: string;
  created_at: string;
};

export default function DocumentDetailPage() {
  const params = useParams<{ id: string }>();
  const [document, setDocument] = useState<DocumentDetail | null>(null);
  const [error, setError] = useState("");

  async function load() {
    try {
      const items = await api.get<DocumentDetail[]>("/documents");
      setDocument(items.find((item) => item.id === params.id) ?? null);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not load source");
    }
  }

  useEffect(() => {
    const timer = window.setTimeout(() => {
      api.get<DocumentDetail[]>("/documents")
        .then((items) => setDocument(items.find((item) => item.id === params.id) ?? null))
        .catch((caught) =>
          setError(caught instanceof Error ? caught.message : "Could not load source"),
        );
    }, 0);
    return () => window.clearTimeout(timer);
  }, [params.id]);

  async function reprocess() {
    await api.post(`/documents/${params.id}/reprocess`, {}, csrfCookie());
    await load();
  }

  if (error) return <p role="alert" className="text-red-700">{error}</p>;
  if (!document) return <p>Loading source…</p>;
  return (
    <section className="rounded-xl border bg-white p-6 shadow-sm">
      <p className="text-sm uppercase tracking-widest text-accent">Source</p>
      <h1 className="mt-1 text-3xl font-bold">{document.display_name}</h1>
      <p className="mt-2 text-slate-600">Status: {document.status}</p>
      <p className="text-sm text-slate-500">Created {new Date(document.created_at).toLocaleString()}</p>
      <Button className="mt-6" onClick={() => void reprocess()}>Reprocess</Button>
    </section>
  );
}
