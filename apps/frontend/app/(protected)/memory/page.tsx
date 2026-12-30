"use client";

import { FormEvent, useEffect, useState } from "react";
import { api, csrfCookie } from "@/lib/api/client";
import type { MemoryItem } from "@/lib/contracts/generated";
import { Button } from "@/components/ui/button";

export default function MemoryPage() {
  const [items, setItems] = useState<MemoryItem[]>([]);
  const [content, setContent] = useState("");
  const [consented, setConsented] = useState(false);
  const [error, setError] = useState("");

  async function load() {
    try { setItems(await api.get<MemoryItem[]>("/memory")); }
    catch (caught) { setError(caught instanceof Error ? caught.message : "Could not load memory"); }
  }
  useEffect(() => {
    const timer = window.setTimeout(() => {
      api.get<MemoryItem[]>("/memory").then(setItems).catch((caught) => {
        setError(caught instanceof Error ? caught.message : "Could not load memory");
      });
    }, 0);
    return () => window.clearTimeout(timer);
  }, []);

  async function consent(granted: boolean) {
    await api.put("/memory/consent", { granted, categories: ["preference", "project"] }, csrfCookie());
    setConsented(granted);
  }

  async function add(event: FormEvent) {
    event.preventDefault();
    await api.post("/memory", { category: "preference", content }, csrfCookie());
    setContent("");
    await load();
  }

  async function remove(id: string) {
    await api.delete(`/memory/${id}`, csrfCookie());
    await load();
  }

  return (
    <section>
      <h1 className="text-3xl font-bold">Personal memory</h1>
      <p className="mt-2 max-w-2xl text-slate-600">
        Memory is separate from document evidence. Only stable, opted-in preferences or project
        context are retained.
      </p>
      <div className="mt-5 flex gap-3">
        <Button onClick={() => void consent(true)}>Enable memory</Button>
        <Button className="bg-slate-700" onClick={() => void consent(false)}>Revoke and disable</Button>
      </div>
      <form onSubmit={add} className="mt-6 rounded-xl border bg-white p-5">
        <label className="block text-sm font-medium" htmlFor="memory">Stable preference</label>
        <input
          id="memory"
          value={content}
          onChange={(event) => setContent(event.target.value)}
          className="mt-2 w-full rounded-lg border p-3"
        />
        <Button className="mt-3" disabled={!consented}>Save memory</Button>
      </form>
      {error && <p className="mt-4 text-red-700" role="alert">{error}</p>}
      <div className="mt-6 space-y-3">
        {items.map((item) => (
          <article key={item.id} className="flex justify-between gap-4 rounded-xl border bg-white p-4">
            <div>
              <strong>{item.category}</strong>
              <p className="mt-1">{item.content}</p>
              <p className="text-xs text-slate-500">Updated {new Date(item.updated_at).toLocaleString()}</p>
            </div>
            <Button className="bg-red-600" onClick={() => void remove(item.id)}>Delete</Button>
          </article>
        ))}
      </div>
    </section>
  );
}
