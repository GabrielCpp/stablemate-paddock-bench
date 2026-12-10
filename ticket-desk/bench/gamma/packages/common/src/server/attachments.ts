import { ScanStatus, type Attachment } from "@gamma/protobuf/attachment";
import type { Clients } from "./clients";

export async function downloadUrls(
  clients: Clients,
  attachments: readonly Attachment[],
): Promise<Record<string, string>> {
  const ready = attachments.filter((item) => item.scanStatus === ScanStatus.CLEAN);
  const found = await Promise.all(
    ready.map(async (item): Promise<[string, string] | undefined> => {
      try {
        const reply = await clients.attachment.getDownloadUrl({ attachmentId: item.id });
        return [item.id, reply.url];
      } catch {
        return undefined;
      }
    }),
  );
  return Object.fromEntries(found.filter((entry) => entry !== undefined));
}

export async function ticketAttachments(
  clients: Clients,
  ids: readonly string[],
): Promise<{ attachments: Attachment[]; urls: Record<string, string> }> {
  if (ids.length === 0) {
    return { attachments: [], urls: {} };
  }
  try {
    const reply = await clients.attachment.listAttachments({ ids: [...ids] });
    return { attachments: reply.attachments, urls: await downloadUrls(clients, reply.attachments) };
  } catch {
    return { attachments: [], urls: {} };
  }
}
