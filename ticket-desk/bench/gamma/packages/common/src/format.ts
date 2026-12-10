import { timestampDate, timestampFromDate, type Timestamp } from "@bufbuild/protobuf/wkt";

export function toDate(timestamp: Timestamp | undefined): Date | undefined {
  return timestamp ? timestampDate(timestamp) : undefined;
}

export function fromDateInput(value: string): Timestamp | undefined {
  if (!value) {
    return undefined;
  }
  const date = new Date(`${value}T00:00:00Z`);
  return Number.isNaN(date.getTime()) ? undefined : timestampFromDate(date);
}

export function toDateInput(timestamp: Timestamp | undefined): string {
  const date = toDate(timestamp);
  return date && date.getTime() > 0 ? date.toISOString().slice(0, 10) : "";
}

export function formatDateTime(timestamp: Timestamp | undefined): string {
  const date = toDate(timestamp);
  return date && date.getTime() > 0 ? date.toLocaleString() : "";
}

export function formatDate(timestamp: Timestamp | undefined): string {
  const date = toDate(timestamp);
  return date && date.getTime() > 0 ? date.toLocaleDateString() : "";
}

export function formatAge(timestamp: Timestamp | undefined, now: Date = new Date()): string {
  const date = toDate(timestamp);
  if (!date) {
    return "";
  }
  const minutes = Math.max(0, Math.floor((now.getTime() - date.getTime()) / 60_000));
  if (minutes < 1) {
    return "just now";
  }
  if (minutes < 60) {
    return `${minutes} min`;
  }
  const hours = Math.floor(minutes / 60);
  if (hours < 48) {
    return `${hours} h`;
  }
  return `${Math.floor(hours / 24)} d`;
}

export function formatDuration(totalMinutes: number): string {
  const sign = totalMinutes < 0 ? "-" : "";
  const minutes = Math.abs(Math.round(totalMinutes));
  if (minutes < 60) {
    return `${sign}${minutes} min`;
  }
  const hours = Math.floor(minutes / 60);
  const rest = minutes % 60;
  if (hours < 48) {
    return rest === 0 ? `${sign}${hours} h` : `${sign}${hours} h ${rest} min`;
  }
  return `${sign}${Math.floor(hours / 24)} d`;
}

export function formatSize(bytes: bigint | number): string {
  const size = Number(bytes);
  if (size < 1024) {
    return `${size} B`;
  }
  if (size < 1024 * 1024) {
    return `${(size / 1024).toFixed(1)} KB`;
  }
  return `${(size / (1024 * 1024)).toFixed(1)} MB`;
}

export function createdMillis(timestamp: Timestamp | undefined): number {
  const date = toDate(timestamp);
  return date ? date.getTime() : 0;
}

export function slaRemainingMinutes(due: Timestamp | undefined, now: Date = new Date()): number | undefined {
  const date = toDate(due);
  if (!date || date.getTime() <= 0) {
    return undefined;
  }
  return Math.round((date.getTime() - now.getTime()) / 60_000);
}
