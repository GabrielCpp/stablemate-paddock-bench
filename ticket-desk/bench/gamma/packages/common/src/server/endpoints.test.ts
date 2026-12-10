import { create } from "@bufbuild/protobuf";
import { NotificationSchema, StreamNotificationsResponseSchema } from "@gamma/protobuf/notifications";
import { AttachmentSchema, StartUploadResponseSchema } from "@gamma/protobuf/attachment";
import { describe, expect, it, vi } from "vitest";
import type { Clients } from "./clients";
import { handleUpload, relayNotifications } from "./endpoints";

function uploadEvent(form: FormData, clients: Partial<Clients>) {
  const request = new Request("http://localhost/api/attachments", { method: "POST", body: form });
  return { request, locals: { clients } } as unknown as Parameters<typeof handleUpload>[0];
}

describe("handleUpload", () => {
  it("starts the upload, puts the bytes to the presigned url and completes it", async () => {
    const startUpload = vi.fn(async () =>
      create(StartUploadResponseSchema, {
        attachment: create(AttachmentSchema, { id: "AT-1" }),
        uploadUrl: "http://files.example.com/put",
      }),
    );
    const completeUpload = vi.fn(async () => create(AttachmentSchema, { id: "AT-1", fileName: "log.txt", size: 5n }));
    const send = vi.fn(async () => new Response(null, { status: 200 }));
    const form = new FormData();
    form.set("file", new File(["hello"], "log.txt", { type: "text/plain" }));
    const response = await handleUpload(
      uploadEvent(form, { attachment: { startUpload, completeUpload } as unknown as Clients["attachment"] }),
      send as unknown as typeof fetch,
    );
    expect(await response.json()).toEqual({ id: "AT-1", fileName: "log.txt", size: 5 });
    expect(startUpload).toHaveBeenCalledWith(
      expect.objectContaining({ ownerKind: "draft", fileName: "log.txt", contentType: "text/plain", size: 5n }),
    );
    expect(send).toHaveBeenCalledWith("http://files.example.com/put", expect.objectContaining({ method: "PUT" }));
    expect(completeUpload).toHaveBeenCalledWith({ attachmentId: "AT-1" });
  });

  it("rejects a request without a file", async () => {
    const response = await handleUpload(uploadEvent(new FormData(), {}));
    expect(response.status).toBe(400);
  });

  it("reports a refused put as a bad gateway", async () => {
    const startUpload = vi.fn(async () =>
      create(StartUploadResponseSchema, { attachment: create(AttachmentSchema, { id: "AT-2" }), uploadUrl: "http://files.example.com/put" }),
    );
    const form = new FormData();
    form.set("file", new File(["x"], "a.txt"));
    const response = await handleUpload(
      uploadEvent(form, { attachment: { startUpload } as unknown as Clients["attachment"] }),
      (async () => new Response(null, { status: 403 })) as unknown as typeof fetch,
    );
    expect(response.status).toBe(502);
  });
});

describe("relayNotifications", () => {
  it("relays each notification as a server-sent event and keepalives as comments", async () => {
    async function* stream() {
      yield create(StreamNotificationsResponseSchema, { keepalive: true });
      yield create(StreamNotificationsResponseSchema, {
        notification: create(NotificationSchema, { id: "N-1", kind: "ticket.status", title: "Resolved", ticketId: "TD-1" }),
      });
    }
    const streamNotifications = vi.fn(() => stream());
    const response = relayNotifications({
      request: new Request("http://localhost/api/notifications/stream"),
      locals: { clients: { notifications: { streamNotifications } } },
    } as unknown as Parameters<typeof relayNotifications>[0]);
    expect(response.headers.get("content-type")).toBe("text/event-stream");
    const text = await response.text();
    expect(text).toContain(":\n\n");
    expect(text).toContain('data: {"id":"N-1","kind":"ticket.status","title":"Resolved","body":"","ticketId":"TD-1"}');
  });
});
