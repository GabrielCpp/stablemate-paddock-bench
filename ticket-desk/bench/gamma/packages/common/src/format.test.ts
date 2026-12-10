import { create } from "@bufbuild/protobuf";
import { TimestampSchema } from "@bufbuild/protobuf/wkt";
import { describe, expect, it } from "vitest";
import { nextStatuses } from "./domain";
import { formatDuration, formatSize, slaRemainingMinutes, toDateInput, fromDateInput } from "./format";
import { renderMarkdown } from "./markdown";
import { TicketStatus } from "@gamma/protobuf/ticket";

describe("formatting", () => {
  it("renders durations in the unit that reads best", () => {
    expect(formatDuration(45)).toBe("45 min");
    expect(formatDuration(125)).toBe("2 h 5 min");
    expect(formatDuration(-90)).toBe("-1 h 30 min");
    expect(formatDuration(60 * 72)).toBe("3 d");
  });

  it("renders file sizes", () => {
    expect(formatSize(12n)).toBe("12 B");
    expect(formatSize(2048n)).toBe("2.0 KB");
  });

  it("measures the minutes left to a deadline", () => {
    const due = create(TimestampSchema, { seconds: 7_200n });
    expect(slaRemainingMinutes(due, new Date(3_600_000))).toBe(60);
    expect(slaRemainingMinutes(undefined)).toBeUndefined();
  });

  it("round-trips a date input", () => {
    expect(toDateInput(fromDateInput("2026-03-04"))).toBe("2026-03-04");
    expect(fromDateInput("")).toBeUndefined();
  });
});

describe("status machine", () => {
  it("offers the moves the backend accepts", () => {
    expect(nextStatuses(TicketStatus.TRIAGED)).toContain(TicketStatus.PENDING_CUSTOMER);
    expect(nextStatuses(TicketStatus.RESOLVED)).toEqual([TicketStatus.CLOSED]);
    expect(nextStatuses(TicketStatus.CANCELLED)).toEqual([]);
  });
});

describe("renderMarkdown", () => {
  it("escapes html before formatting", () => {
    expect(renderMarkdown("<script>alert(1)</script>")).toBe("<p>&lt;script&gt;alert(1)&lt;/script&gt;</p>");
  });

  it("renders headings, lists, emphasis, code and links", () => {
    const html = renderMarkdown("# Reset\n\n- **one**\n- `two`\n\nSee [docs](https://docs.example.com/a).");
    expect(html).toContain("<h1>Reset</h1>");
    expect(html).toContain("<ul>");
    expect(html).toContain("<li><strong>one</strong></li>");
    expect(html).toContain("<li><code>two</code></li>");
    expect(html).toContain('<a href="https://docs.example.com/a" rel="noopener noreferrer">docs</a>');
  });

  it("does not turn other schemes into links", () => {
    expect(renderMarkdown("[x](javascript:alert(1))")).not.toContain("<a ");
  });
});
