import { describe, expect, it, vi } from "vitest";
import { api } from "../lib/api/client";

describe("api client", () => {
  it("returns the envelope data", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(new Response(JSON.stringify({ data: { ok: true } }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      })),
    );
    await expect(api.get("/health/live")).resolves.toEqual({ ok: true });
  });

  it("maps safe errors", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(new Response(JSON.stringify({ error: { message: "Denied" } }), {
        status: 403,
        headers: { "Content-Type": "application/json" },
      })),
    );
    await expect(api.get("/private")).rejects.toThrow("Denied");
  });
});
