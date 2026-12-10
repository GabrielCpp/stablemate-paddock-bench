import { call, resolveNames } from "@gamma/common/server";
import { parseEnum, ticketStatuses } from "@gamma/common";
import { TicketStatus } from "@gamma/protobuf/ticket";
import type { PageServerLoad } from "./$types";

export const load = (async ({ locals, url }) => {
  const reply = await call(locals.clients.ticket.listMyTickets({ pageSize: 100 }));
  const status = parseEnum(ticketStatuses, url.searchParams.get("status"), TicketStatus.UNSPECIFIED);
  const tickets = reply.tickets
    .filter((item) => status === TicketStatus.UNSPECIFIED || item.status === status)
    .sort((a, b) => Number(b.updatedAt?.seconds ?? 0n) - Number(a.updatedAt?.seconds ?? 0n));
  const names = await resolveNames(
    locals.clients,
    tickets.map((item) => item.assigneeId),
  );
  return { tickets, status, names };
}) satisfies PageServerLoad;
