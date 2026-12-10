import { describe, expect, it } from "vitest";
import { parseQueueFilter } from "./queue";
import { addView, parseViews, readViews, removeView, viewsStorageKey, writeViews } from "./views";
import { TicketCategory, TicketSort, TicketStatus } from "@gamma/protobuf/ticket";

describe("saved views", () => {
  it("ignores stored text that is not a list of views", () => {
    expect(parseViews(undefined)).toEqual([]);
    expect(parseViews("not json")).toEqual([]);
    expect(parseViews('{"name":"x"}')).toEqual([]);
    expect(parseViews('[{"name":"a","query":"q=1"},{"name":3}]')).toEqual([{ name: "a", query: "q=1" }]);
  });

  it("replaces a view of the same name and removes by name", () => {
    const views = addView([{ name: "mine", query: "assignee=me" }], { name: "mine", query: "assignee=none" });
    expect(views).toEqual([{ name: "mine", query: "assignee=none" }]);
    expect(removeView(views, "mine")).toEqual([]);
  });
});

describe("saved views storage", () => {
  it("round-trips the list under one key", () => {
    const store = new Map<string, string>();
    const storage = { getItem: (key: string) => store.get(key) ?? null, setItem: (key: string, value: string) => void store.set(key, value) };
    expect(readViews(storage)).toEqual([]);
    writeViews(storage, [{ name: "mine", query: "assignee=me" }]);
    expect([...store.keys()]).toEqual([viewsStorageKey]);
    expect(readViews(storage)).toEqual([{ name: "mine", query: "assignee=me" }]);
  });
});

describe("queue filter", () => {
  it("reads statuses, category, sort and order from the query", () => {
    const filter = parseQueueFilter(
      new URLSearchParams(
        `status=${TicketStatus.OPEN}&status=${TicketStatus.TRIAGED}&category=${TicketCategory.NETWORK}&sort=${TicketSort.SLA_DUE}&order=asc&q=vpn`,
      ),
    );
    expect(filter).toMatchObject({
      statuses: [TicketStatus.OPEN, TicketStatus.TRIAGED],
      category: TicketCategory.NETWORK,
      sort: TicketSort.SLA_DUE,
      descending: false,
      query: "vpn",
    });
  });

  it("defaults to the newest update first", () => {
    expect(parseQueueFilter(new URLSearchParams(""))).toMatchObject({
      sort: TicketSort.UPDATED,
      descending: true,
      statuses: [],
    });
  });
});
