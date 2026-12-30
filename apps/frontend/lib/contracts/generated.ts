export type Principal = {
  user_id: string;
  workspace_id: string;
};

export type DocumentSummary = {
  id: string;
  display_name: string;
  status: string;
  created_at: string;
  active_publication_id: string | null;
};

export type Citation = {
  citation_key: string;
  chunk_id: string;
  document_id: string;
  publication_id: string;
  source_ref: string;
  location: Record<string, unknown>;
};

export type AgentResult = {
  run_id: string;
  status: "answered" | "insufficient_evidence" | "cancelled" | "failed_safe";
  answer: string;
  citations: Citation[];
  retry_count: number;
  groundedness_score: number;
  trace: TraceEvent[];
};

export type TraceEvent = {
  node: string;
  decision?: string;
  duration_ms: number;
  [key: string]: unknown;
};

export type MemoryItem = {
  id: string;
  category: string;
  content: string;
  status: string;
  expires_at: string | null;
  created_at: string;
  updated_at: string;
};
