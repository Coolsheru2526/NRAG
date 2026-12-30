# Copilot Working Rules & Engineering Standards

Follow these rules strictly across all coding, refactoring, and review tasks in this repository.

## 1. Workflow & Scope Control
* **One feature at a time**: Never attempt to implement multiple features or broad multi-system changes in a single pass. Break work into isolated, sequential steps.
* **Read project context first**: Before writing or modifying code, inspect the repository and read the current project constitution, specifications, implementation plan, and active task list.
* **Inspect before acting**: Always explore existing modules, patterns, and tests in the codebase before creating new files or altering existing ones.
* **Small, reviewable commits**: Keep changes tightly scoped to the active task so diffs remain clean and easy to review.

## 2. Testing & Quality Gates
* **Tests are mandatory**: Write unit and/or integration tests for every meaningful behavior, edge case, and bug fix.
* **Preserve acceptance criteria**: Never weaken assertions, loosen validation, or alter acceptance criteria just to make failing tests pass. Fix the underlying implementation instead.
* **Pre-commit verification**: Always run the project's formatter, linters/static type checks, and full relevant test suite before finishing a task or preparing a commit.

## 3. Security, Tenancy & Data Integrity
* **Enforce auth in the retrieval path**: Always apply tenant isolation and authorization filters directly inside database/vector retrieval queries—never rely solely on UI or frontend checks.
* **Validate and parameterize queries**: Never execute raw, arbitrary LLM-generated SQL or Cypher directly. Enforce strict schema/allowlist validation and parameterized queries.
* **Database migrations**: Never modify database schemas manually or ad-hoc; always create versioned migration scripts for schema changes.
* **Secrets management**: Never hardcode credentials, API keys, or secrets in code or config files. Load them via environment variables and keep `.env.example` updated with placeholder keys.

## 4. RAG, Knowledge Graph & Agent Reliability
* **Strict provenance**: Every generated answer claim must maintain traceable provenance back to its underlying source document(s) and chunk ID(s).
* **No unverified evidence**: Never treat HyDE (Hypothetical Document Embeddings) outputs, synthetic expansions, or unverified graph facts as ground-truth source evidence in final answers or citations.
* **Bounded agent execution**: Always configure explicit retry limits, timeouts, and maximum recursion/step limits on agent loops and tool-calling workflows.
