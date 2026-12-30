import "./globals.css";
import type { ReactNode } from "react";

export const metadata = {
  title: "NRAG1",
  description: "Personal advanced RAG POC",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
