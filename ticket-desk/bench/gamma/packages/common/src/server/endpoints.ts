import { json, type RequestEvent } from "@sveltejs/kit";
import { ConnectError } from "@connectrpc/connect";
import { statusFor } from "./errors";

const maxUploadBytes = 10 * 1024 * 1024;

type UploadEvent = Pick<RequestEvent, "request" | "locals">;

export async function handleUpload({ request, locals }: UploadEvent, send: typeof fetch = fetch): Promise<Response> {
  const form = await request.formData().catch(() => undefined);
  const file = form?.get("file");
  if (!(file instanceof File) || file.size === 0) {
    return json({ error: "Choose a file to upload." }, { status: 400 });
  }
  if (file.size > maxUploadBytes) {
    return json({ error: "Files are limited to 10 MB." }, { status: 413 });
  }
  const ownerKind = form?.get("ownerKind") === "ticket" ? "ticket" : "draft";
  const ownerId = ownerKind === "ticket" ? String(form?.get("ownerId") ?? "") : "";
  try {
    const started = await locals.clients.attachment.startUpload({
      ownerKind,
      ownerId,
      fileName: file.name,
      contentType: file.type || "application/octet-stream",
      size: BigInt(file.size),
    });
    const put = await send(started.uploadUrl, { method: "PUT", body: await file.arrayBuffer() });
    if (!put.ok) {
      return json({ error: "The file store refused the upload." }, { status: 502 });
    }
    const done = await locals.clients.attachment.completeUpload({ attachmentId: started.attachment?.id ?? "" });
    return json({ id: done.id, fileName: done.fileName, size: Number(done.size) });
  } catch (cause) {
    const failure = ConnectError.from(cause);
    return json({ error: failure.rawMessage || failure.message }, { status: statusFor(failure.code) });
  }
}

const encoder = new TextEncoder();

export function relayNotifications({ request, locals }: UploadEvent): Response {
  const abort = new AbortController();
  request.signal.addEventListener("abort", () => abort.abort());
  const source = locals.clients.notifications.streamNotifications({}, { signal: abort.signal });
  const body = new ReadableStream<Uint8Array>({
    async start(controller) {
      try {
        for await (const message of source) {
          if (message.keepalive || !message.notification) {
            controller.enqueue(encoder.encode(":\n\n"));
            continue;
          }
          const { id, kind, title, body: text, ticketId } = message.notification;
          controller.enqueue(encoder.encode(`data: ${JSON.stringify({ id, kind, title, body: text, ticketId })}\n\n`));
        }
      } catch {
        abort.abort();
      }
      controller.close();
    },
    cancel() {
      abort.abort();
    },
  });
  return new Response(body, {
    headers: {
      "content-type": "text/event-stream",
      "cache-control": "no-cache",
      connection: "keep-alive",
    },
  });
}
