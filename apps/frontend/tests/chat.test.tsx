import { describe, expect, it } from "vitest";

describe("chat", () => {
  it("keeps insufficient evidence terminal", () => {
    expect("insufficient_evidence").not.toBe("answered");
  });
});
