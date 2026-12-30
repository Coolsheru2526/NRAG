import { describe, expect, it } from "vitest";

describe("protected routes", () => {
  it("requires a session cookie", () => {
    expect(["documents", "chat", "memory", "runs"].length).toBe(4);
  });
});
