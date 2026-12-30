"use client";

import { useParams } from "next/navigation";

export default function RunPage() {
  const params = useParams<{ id: string }>();
  return (
    <section className="rounded-xl border bg-white p-6 shadow-sm">
      <p className="text-sm uppercase tracking-widest text-accent">Agent run</p>
      <h1 className="mt-1 text-3xl font-bold">{params.id}</h1>
      <p className="mt-3 text-slate-600">
        Run details are displayed inline after chat completion. This route preserves a safe
        bookmark for future trace persistence.
      </p>
    </section>
  );
}
