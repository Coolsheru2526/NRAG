import Link from "next/link";
import type { ReactNode } from "react";

export default function ProtectedLayout({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen">
      <a href="#main" className="sr-only focus:not-sr-only">Skip to content</a>
      <header className="border-b bg-white">
        <nav className="mx-auto flex max-w-6xl items-center gap-6 px-6 py-4" aria-label="Workspace">
          <Link href="/documents" className="text-xl font-black text-accent">NRAG1</Link>
          <Link href="/documents">Documents</Link>
          <Link href="/chat">Chat</Link>
          <Link href="/memory">Memory</Link>
        </nav>
      </header>
      <main id="main" className="mx-auto max-w-6xl p-6">{children}</main>
    </div>
  );
}
