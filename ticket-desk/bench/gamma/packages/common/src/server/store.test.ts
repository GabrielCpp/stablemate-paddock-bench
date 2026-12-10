import { describe, expect, it } from "vitest";
import { sign, unsign } from "./cookies";
import { MemoryStore } from "./store";

describe("MemoryStore", () => {
  it("returns a value until its ttl runs out", async () => {
    let now = 1_000;
    const store = new MemoryStore(() => now);
    await store.set("k", { n: 1 }, 10);
    expect(await store.get("k")).toEqual({ n: 1 });
    now += 10_001;
    expect(await store.get("k")).toBeUndefined();
  });

  it("deletes a value", async () => {
    const store = new MemoryStore();
    await store.set("k", "v", 60);
    await store.delete("k");
    expect(await store.get("k")).toBeUndefined();
  });
});

describe("signed cookie values", () => {
  it("accepts what it signed and rejects tampering", () => {
    const signed = sign("abc", "secret");
    expect(unsign(signed, "secret")).toBe("abc");
    expect(unsign(signed, "other")).toBeUndefined();
    expect(unsign(`abd${signed.slice(3)}`, "secret")).toBeUndefined();
    expect(unsign(undefined, "secret")).toBeUndefined();
    expect(unsign("nodot", "secret")).toBeUndefined();
  });
});
