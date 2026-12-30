"use client";

import { FormEvent, useState } from "react";
import { api, csrfCookie } from "@/lib/api/client";
import type { AgentResult } from "@/lib/contracts/generated";
import { Button } from "@/components/ui/button";

export default function ChatPage() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState<AgentResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      setResult(await api.post<AgentResult>("/agent/runs", { question }, csrfCookie()));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Agent run failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section>
      <p className="text-sm font-bold uppercase tracking-widest text-accent">Grounded agent</p>
      <h1 className="text-3xl font-bold">Chat with your sources</h1>
      <form className="mt-6 rounded-xl border bg-white p-5 shadow-sm" onSubmit={submit}>
        <label className="block text-sm font-medium" htmlFor="question">Question</label>
        <textarea
          id="question"
          required
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          className="mt-2 min-h-28 w-full rounded-lg border p-3"
          placeholder="Ask about the uploaded knowledge base…"
        />
        <Button className="mt-3" disabled={busy}>{busy ? "Planning and retrieving…" : "Ask NRAG1"}</Button>
      </form>
      {error && <p className="mt-4 text-red-700" role="alert">{error}</p>}
      {result && (
        <div className="mt-6 grid gap-6 lg:grid-cols-[2fr,1fr]">
          <article className="rounded-xl border bg-white p-6 shadow-sm">
            <span className="rounded-full bg-violet-100 px-3 py-1 text-xs font-bold uppercase text-violet-800">
              {result.status.replace("_", " ")}
            </span>
            <p className="mt-4 whitespace-pre-wrap leading-7">{result.answer}</p>
            <div className="mt-5 space-y-2">
              {result.citations.map((citation) => (
                <div key={citation.citation_key} className="rounded-lg bg-slate-50 p-3 text-sm">
                  <strong>[{citation.citation_key}]</strong> {citation.source_ref}
                  {citation.location.page ? ` — page ${String(citation.location.page)}` : ""}
                  {citation.location.start_ms ? ` — ${String(citation.location.start_ms)} ms` : ""}
                </div>
              ))}
            </div>
          </article>
          <aside className="rounded-xl border bg-white p-5 shadow-sm">
            <h2 className="font-bold">Run trace</h2>
            <p className="mt-2 text-sm text-slate-600">
              Retries: {result.retry_count} · Groundedness: {result.groundedness_score.toFixed(2)}
            </p>
            <ol className="mt-4 space-y-2 text-sm">
              {result.trace.map((item, index) => (
                <li key={`${item.node}-${index}`} className="border-l-2 border-violet-200 pl-3">
                  <strong>{item.node}</strong> {item.decision ?? ""} · {item.duration_ms} ms
                </li>
              ))}
            </ol>
          </aside>
        </div>
      )}
    </section>
  );
}
