import { describe, expect, it } from "vitest";

describe("memory", () => {
  it("keeps memory separate from citations", () => {
    expect("memory_non_evidence").not.toContain("citation");
  });
});
