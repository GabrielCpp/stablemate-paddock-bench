import { describe, expect, it } from "vitest";
import { swapOrigin } from "./oidc";

describe("swapOrigin", () => {
  it("moves a url on the source origin to the target origin", () => {
    const out = swapOrigin(new URL("http://idp:9000/authorize?x=1"), "http://idp:9000", "http://localhost:9000");
    expect(out.toString()).toBe("http://localhost:9000/authorize?x=1");
  });

  it("leaves other origins alone", () => {
    const out = swapOrigin(new URL("https://other.example.com/a"), "http://idp:9000", "http://localhost:9000");
    expect(out.toString()).toBe("https://other.example.com/a");
  });
});
