import { create } from "@bufbuild/protobuf";
import type { Transport } from "@connectrpc/connect";
import { describe, expect, it } from "vitest";
import { createClients, withBearer } from "./clients";
import { serviceBaseUrl, serviceNames } from "./config";

function recorder() {
  const calls: { method: string; headers: Headers }[] = [];
  const transport: Transport = {
    unary: async (method, _signal, _timeout, header) => {
      calls.push({ method: `${method.parent.typeName}/${method.name}`, headers: new Headers(header) });
      return {
        stream: false,
        service: method.parent,
        method,
        header: new Headers(),
        message: create(method.output),
        trailer: new Headers(),
      } as never;
    },
    stream: async () => {
      throw new Error("not used");
    },
  };
  return { calls, transport };
}

describe("createClients", () => {
  it("sends the access token as bearer metadata on every call", async () => {
    const { calls, transport } = recorder();
    const clients = createClients("tok-1", { transportFor: () => transport });
    await clients.ticket.getQueueSummary({});
    await clients.user.getMe({});
    expect(calls.map((call) => call.method)).toEqual([
      "ticket.v1.TicketService/GetQueueSummary",
      "user.v1.UserService/GetMe",
    ]);
    expect(calls.every((call) => call.headers.get("authorization") === "Bearer tok-1")).toBe(true);
  });

  it("builds one client per domain service", () => {
    const { transport } = recorder();
    const clients = createClients("tok", { transportFor: () => transport });
    expect(Object.keys(clients).sort()).toEqual([...serviceNames].sort());
  });

  it("keeps the headers the caller set", async () => {
    const { calls, transport } = recorder();
    await withBearer(transport, "tok-2").unary(
      { parent: { typeName: "x.v1.X" }, name: "Y", output: { typeName: "x.v1.Out" } } as never,
      undefined,
      undefined,
      { "x-request-id": "r-1" },
      {},
    ).catch(() => undefined);
    expect(calls[0]?.headers.get("x-request-id")).toBe("r-1");
    expect(calls[0]?.headers.get("authorization")).toBe("Bearer tok-2");
  });
});

describe("serviceBaseUrl", () => {
  it("reads GRPC_<SERVICE>_ADDR and defaults to the local port", () => {
    expect(serviceBaseUrl("asset", { GRPC_ASSET_ADDR: "asset.internal:9000" })).toBe("http://asset.internal:9000");
    expect(serviceBaseUrl("sla", { GRPC_SLA_ADDR: "https://sla.example.com" })).toBe("https://sla.example.com");
    expect(serviceBaseUrl("ticket", {})).toBe("http://localhost:50051");
    expect(serviceBaseUrl("reporting", {})).toBe("http://localhost:50059");
  });
});
