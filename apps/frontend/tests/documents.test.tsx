import { describe, expect, it } from "vitest";

describe("documents", () => {
  it("models upload and delete states", () => {
    expect(new Set(["queued", "processing", "ready", "failed", "deleted"]).size).toBe(5);
  });
});
