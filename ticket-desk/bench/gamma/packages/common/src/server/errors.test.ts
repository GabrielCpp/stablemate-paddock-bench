import { Code, ConnectError } from "@connectrpc/connect";
import { describe, expect, it } from "vitest";
import { call, failed, optional, statusFor } from "./errors";

describe("errors", () => {
  it("maps grpc codes to http statuses", () => {
    expect(statusFor(Code.NotFound)).toBe(404);
    expect(statusFor(Code.PermissionDenied)).toBe(403);
    expect(statusFor(Code.FailedPrecondition)).toBe(409);
    expect(statusFor(Code.Unavailable)).toBe(503);
    expect(statusFor(Code.Internal)).toBe(500);
  });

  it("turns a missing record into an http error in a load", async () => {
    await expect(call(Promise.reject(new ConnectError("no ticket", Code.NotFound)))).rejects.toMatchObject({
      status: 404,
    });
  });

  it("sends an expired token back to sign in", async () => {
    await expect(call(Promise.reject(new ConnectError("expired", Code.Unauthenticated)))).rejects.toMatchObject({
      status: 302,
      location: "/auth/login",
    });
  });

  it("falls back for an optional read", async () => {
    expect(await optional(Promise.reject(new ConnectError("x", Code.Internal)), "fallback")).toBe("fallback");
  });

  it("returns the backend's message from an action", () => {
    const result = failed(new ConnectError("transition not allowed", Code.FailedPrecondition));
    expect(result.status).toBe(409);
    expect(result.data.error).toBe("transition not allowed");
  });
});
