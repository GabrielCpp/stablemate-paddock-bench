import { AssetKind, AssetStatus } from "@gamma/protobuf/asset";
import { ScanStatus } from "@gamma/protobuf/attachment";
import { ArticleStatus } from "@gamma/protobuf/knowledge";
import { TicketCategory, TicketPriority, TicketStatus } from "@gamma/protobuf/ticket";
import { UserRole } from "@gamma/protobuf/user";

export type Tone = "neutral" | "info" | "warning" | "success" | "danger" | "muted";

export const statusLabels: Record<TicketStatus, string> = {
  [TicketStatus.UNSPECIFIED]: "Unknown",
  [TicketStatus.OPEN]: "Open",
  [TicketStatus.TRIAGED]: "Triaged",
  [TicketStatus.IN_PROGRESS]: "In progress",
  [TicketStatus.PENDING_CUSTOMER]: "Pending customer",
  [TicketStatus.RESOLVED]: "Resolved",
  [TicketStatus.CLOSED]: "Closed",
  [TicketStatus.CANCELLED]: "Cancelled",
};

export const statusTones: Record<TicketStatus, Tone> = {
  [TicketStatus.UNSPECIFIED]: "neutral",
  [TicketStatus.OPEN]: "info",
  [TicketStatus.TRIAGED]: "info",
  [TicketStatus.IN_PROGRESS]: "info",
  [TicketStatus.PENDING_CUSTOMER]: "warning",
  [TicketStatus.RESOLVED]: "success",
  [TicketStatus.CLOSED]: "muted",
  [TicketStatus.CANCELLED]: "muted",
};

export const categoryLabels: Record<TicketCategory, string> = {
  [TicketCategory.UNSPECIFIED]: "Unknown",
  [TicketCategory.HARDWARE]: "Hardware",
  [TicketCategory.SOFTWARE]: "Software",
  [TicketCategory.ACCESS]: "Access",
  [TicketCategory.NETWORK]: "Network",
  [TicketCategory.OTHER]: "Other",
};

export const categoryKeys: Record<TicketCategory, string> = {
  [TicketCategory.UNSPECIFIED]: "",
  [TicketCategory.HARDWARE]: "hardware",
  [TicketCategory.SOFTWARE]: "software",
  [TicketCategory.ACCESS]: "access",
  [TicketCategory.NETWORK]: "network",
  [TicketCategory.OTHER]: "other",
};

export const articleCategories: readonly string[] = ["hardware", "software", "access", "network", "other"];

export const priorityLabels: Record<TicketPriority, string> = {
  [TicketPriority.UNSPECIFIED]: "Unknown",
  [TicketPriority.LOW]: "Low",
  [TicketPriority.NORMAL]: "Normal",
  [TicketPriority.HIGH]: "High",
  [TicketPriority.CRITICAL]: "Critical",
};

export const priorityTones: Record<TicketPriority, Tone> = {
  [TicketPriority.UNSPECIFIED]: "neutral",
  [TicketPriority.LOW]: "muted",
  [TicketPriority.NORMAL]: "info",
  [TicketPriority.HIGH]: "warning",
  [TicketPriority.CRITICAL]: "danger",
};

export const assetKindLabels: Record<AssetKind, string> = {
  [AssetKind.UNSPECIFIED]: "Unknown",
  [AssetKind.LAPTOP]: "Laptop",
  [AssetKind.MONITOR]: "Monitor",
  [AssetKind.PHONE]: "Phone",
  [AssetKind.PERIPHERAL]: "Peripheral",
  [AssetKind.LICENSE]: "License",
};

export const assetStatusLabels: Record<AssetStatus, string> = {
  [AssetStatus.UNSPECIFIED]: "Unknown",
  [AssetStatus.IN_STOCK]: "In stock",
  [AssetStatus.ASSIGNED]: "Assigned",
  [AssetStatus.IN_REPAIR]: "In repair",
  [AssetStatus.RETIRED]: "Retired",
};

export const assetStatusTones: Record<AssetStatus, Tone> = {
  [AssetStatus.UNSPECIFIED]: "neutral",
  [AssetStatus.IN_STOCK]: "muted",
  [AssetStatus.ASSIGNED]: "info",
  [AssetStatus.IN_REPAIR]: "warning",
  [AssetStatus.RETIRED]: "muted",
};

export const articleStatusLabels: Record<ArticleStatus, string> = {
  [ArticleStatus.UNSPECIFIED]: "Unknown",
  [ArticleStatus.DRAFT]: "Draft",
  [ArticleStatus.PUBLISHED]: "Published",
  [ArticleStatus.ARCHIVED]: "Archived",
};

export const scanLabels: Record<ScanStatus, string> = {
  [ScanStatus.UNSPECIFIED]: "Unknown",
  [ScanStatus.PENDING]: "Scanning",
  [ScanStatus.CLEAN]: "Clean",
  [ScanStatus.BLOCKED]: "Blocked",
};

export const roleLabels: Record<UserRole, string> = {
  [UserRole.UNSPECIFIED]: "Unknown",
  [UserRole.CUSTOMER]: "Customer",
  [UserRole.AGENT]: "Agent",
  [UserRole.ADMIN]: "Admin",
};

export const ticketStatuses: readonly TicketStatus[] = [
  TicketStatus.OPEN,
  TicketStatus.TRIAGED,
  TicketStatus.IN_PROGRESS,
  TicketStatus.PENDING_CUSTOMER,
  TicketStatus.RESOLVED,
  TicketStatus.CLOSED,
  TicketStatus.CANCELLED,
];

export const activeStatuses: readonly TicketStatus[] = [
  TicketStatus.OPEN,
  TicketStatus.TRIAGED,
  TicketStatus.IN_PROGRESS,
  TicketStatus.PENDING_CUSTOMER,
];

export const ticketCategories: readonly TicketCategory[] = [
  TicketCategory.HARDWARE,
  TicketCategory.SOFTWARE,
  TicketCategory.ACCESS,
  TicketCategory.NETWORK,
  TicketCategory.OTHER,
];

export const ticketPriorities: readonly TicketPriority[] = [
  TicketPriority.LOW,
  TicketPriority.NORMAL,
  TicketPriority.HIGH,
  TicketPriority.CRITICAL,
];

export const customerPriorities: readonly TicketPriority[] = [TicketPriority.LOW, TicketPriority.NORMAL];

export const assetKinds: readonly AssetKind[] = [
  AssetKind.LAPTOP,
  AssetKind.MONITOR,
  AssetKind.PHONE,
  AssetKind.PERIPHERAL,
  AssetKind.LICENSE,
];

export const assetStatuses: readonly AssetStatus[] = [
  AssetStatus.IN_STOCK,
  AssetStatus.ASSIGNED,
  AssetStatus.IN_REPAIR,
  AssetStatus.RETIRED,
];

export const notificationKinds: readonly { kind: string; label: string }[] = [
  { kind: "ticket.assigned", label: "A ticket is assigned" },
  { kind: "ticket.status", label: "A ticket changes status" },
  { kind: "ticket.comment", label: "A ticket gets a comment" },
  { kind: "ticket.mention", label: "Someone mentions you" },
  { kind: "sla.breach_warning", label: "A deadline is close" },
  { kind: "sla.breached", label: "A deadline is missed" },
  { kind: "asset.assigned", label: "A device is assigned to you" },
  { kind: "report.ready", label: "A report is ready" },
];

const forwardTransitions: Record<TicketStatus, readonly TicketStatus[]> = {
  [TicketStatus.UNSPECIFIED]: [],
  [TicketStatus.OPEN]: [TicketStatus.TRIAGED, TicketStatus.IN_PROGRESS],
  [TicketStatus.TRIAGED]: [TicketStatus.IN_PROGRESS, TicketStatus.PENDING_CUSTOMER],
  [TicketStatus.IN_PROGRESS]: [TicketStatus.PENDING_CUSTOMER, TicketStatus.RESOLVED],
  [TicketStatus.PENDING_CUSTOMER]: [TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED],
  [TicketStatus.RESOLVED]: [TicketStatus.CLOSED],
  [TicketStatus.CLOSED]: [],
  [TicketStatus.CANCELLED]: [],
};

export function nextStatuses(from: TicketStatus): readonly TicketStatus[] {
  return forwardTransitions[from];
}

export function isTerminal(status: TicketStatus): boolean {
  return status === TicketStatus.CLOSED || status === TicketStatus.CANCELLED;
}

export function canReopen(status: TicketStatus): boolean {
  return status === TicketStatus.RESOLVED;
}

export function acceptsComments(status: TicketStatus): boolean {
  return !isTerminal(status);
}

export function parseEnum<E extends number>(
  values: readonly E[],
  raw: FormDataEntryValue | string | null | undefined,
  fallback: E,
): E {
  const parsed = Number(raw);
  return values.includes(parsed as E) ? (parsed as E) : fallback;
}
