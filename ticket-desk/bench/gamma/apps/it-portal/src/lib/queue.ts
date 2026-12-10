import { parseEnum, ticketCategories, ticketPriorities, ticketStatuses } from "@gamma/common";
import { TicketCategory, TicketPriority, TicketSort, TicketStatus } from "@gamma/protobuf/ticket";

export interface QueueFilter {
  statuses: TicketStatus[];
  category: TicketCategory;
  priority: TicketPriority;
  assignee: string;
  team: string;
  sort: TicketSort;
  descending: boolean;
  query: string;
}

const sorts = [TicketSort.CREATED, TicketSort.UPDATED, TicketSort.PRIORITY, TicketSort.SLA_DUE] as const;

export function parseQueueFilter(params: URLSearchParams): QueueFilter {
  return {
    statuses: params
      .getAll("status")
      .map((raw) => parseEnum(ticketStatuses, raw, TicketStatus.UNSPECIFIED))
      .filter((status) => status !== TicketStatus.UNSPECIFIED),
    category: parseEnum(ticketCategories, params.get("category"), TicketCategory.UNSPECIFIED),
    priority: parseEnum(ticketPriorities, params.get("priority"), TicketPriority.UNSPECIFIED),
    assignee: params.get("assignee") ?? "",
    team: params.get("team") ?? "",
    sort: parseEnum(sorts, params.get("sort"), TicketSort.UPDATED),
    descending: params.get("order") !== "asc",
    query: (params.get("q") ?? "").trim(),
  };
}
