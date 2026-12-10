import { create, type MessageInitShape } from "@bufbuild/protobuf";
import { fakeEvent, stubClients } from "@gamma/common/testing";
import { ArticleSchema, ArticleStatus } from "@gamma/protobuf/knowledge";
import { ScanStatus, AttachmentSchema } from "@gamma/protobuf/attachment";
import {
  CommentSchema,
  GetTicketResponseSchema,
  TicketCategory,
  TicketPriority,
  TicketSchema,
  TicketStatus,
} from "@gamma/protobuf/ticket";
import { SetPreferencesRequestSchema } from "@gamma/protobuf/user";
import { describe, expect, it, vi } from "vitest";
import { load as loadHome } from "./+page.server";
import { load as loadLayout } from "./+layout.server";
import { actions as newActions } from "./tickets/new/+page.server";
import { actions as detailActions, load as loadDetail } from "./tickets/[id]/+page.server";
import { load as loadList } from "./tickets/+page.server";
import { actions as inboxActions } from "./inbox/+page.server";
import { actions as settingsActions, load as loadSettings } from "./settings/+page.server";

function ticket(id: string, status: TicketStatus, title = `Ticket ${id}`) {
  return create(TicketSchema, { id, title, status, priority: TicketPriority.NORMAL });
}

type Event<T> = Parameters<T extends (event: infer E) => unknown ? (event: E) => unknown : never>[0];

describe("layout", () => {
  it("returns the unread count and the signed in user", async () => {
    const clients = stubClients({ notifications: { listUnread: () => ({ unreadCount: 3, notifications: [] }) } });
    const result = await loadLayout(fakeEvent<Event<typeof loadLayout>>({ clients }));
    expect(result).toMatchObject({ unread: 3, user: { email: "casey@example.com" } });
  });

  it("falls back to zero when the inbox is down", async () => {
    const clients = stubClients({});
    const result = await loadLayout(fakeEvent<Event<typeof loadLayout>>({ clients }));
    expect(result).toMatchObject({ unread: 0 });
  });
});

describe("home", () => {
  it("lists only active tickets and suggests articles for the newest", async () => {
    const suggest = vi.fn(() => ({
      articles: [create(ArticleSchema, { id: "a-1", title: "Fix Wi-Fi", status: ArticleStatus.PUBLISHED })],
    }));
    const clients = stubClients({
      ticket: {
        listMyTickets: () => ({
          tickets: [ticket("t-1", TicketStatus.OPEN, "Wi-Fi drops"), ticket("t-2", TicketStatus.CLOSED)],
        }),
      },
      knowledge: { suggestArticles: suggest },
    });
    const result = await loadHome(fakeEvent<Event<typeof loadHome>>({ clients }));
    expect(result?.open.map((item) => item.id)).toEqual(["t-1"]);
    expect(result?.reading.map((item) => item.id)).toEqual(["a-1"]);
    expect(suggest).toHaveBeenCalledWith({ title: "Wi-Fi drops", category: "" });
  });

  it("shows published articles when nothing is open", async () => {
    const clients = stubClients({
      ticket: { listMyTickets: () => ({ tickets: [] }) },
      knowledge: {
        listArticles: () => ({ articles: [create(ArticleSchema, { id: "a-2", status: ArticleStatus.PUBLISHED })] }),
      },
    });
    const result = await loadHome(fakeEvent<Event<typeof loadHome>>({ clients }));
    expect(result?.reading.map((item) => item.id)).toEqual(["a-2"]);
  });
});

describe("my tickets", () => {
  it("filters by the status in the query", async () => {
    const clients = stubClients({
      ticket: {
        listMyTickets: () => ({
          tickets: [ticket("t-1", TicketStatus.OPEN), ticket("t-2", TicketStatus.RESOLVED)],
        }),
      },
      user: { getUser: () => ({ name: "Alex" }) },
    });
    const result = await loadList(
      fakeEvent<Event<typeof loadList>>({ clients, url: `http://localhost/tickets?status=${TicketStatus.RESOLVED}` }),
    );
    expect(result?.tickets.map((item) => item.id)).toEqual(["t-2"]);
  });
});

describe("new ticket", () => {
  it("creates the ticket with the chosen device and attachments, then redirects", async () => {
    const createTicket = vi.fn(() => ticket("t-9", TicketStatus.OPEN));
    const clients = stubClients({ ticket: { createTicket } });
    const event = fakeEvent<Parameters<typeof newActions.create>[0]>({
      clients,
      form: {
        title: "Laptop will not boot",
        description: "Black screen",
        category: String(TicketCategory.HARDWARE),
        priority: String(TicketPriority.LOW),
        assetId: "as-1",
        attachmentId: ["att-1"],
      },
    });
    await expect(newActions.create(event)).rejects.toMatchObject({ status: 303, location: "/tickets/t-9" });
    expect(createTicket).toHaveBeenCalledWith(
      expect.objectContaining({
        title: "Laptop will not boot",
        category: TicketCategory.HARDWARE,
        priority: TicketPriority.LOW,
        assetIds: ["as-1"],
        attachmentIds: ["att-1"],
      }),
    );
  });

  it("does not let a customer pick critical", async () => {
    const createTicket = vi.fn(() => ticket("t-9", TicketStatus.OPEN));
    const clients = stubClients({ ticket: { createTicket } });
    const event = fakeEvent<Parameters<typeof newActions.create>[0]>({
      clients,
      form: { title: "x", priority: String(TicketPriority.CRITICAL) },
    });
    await expect(newActions.create(event)).rejects.toMatchObject({ status: 303 });
    expect(createTicket).toHaveBeenCalledWith(expect.objectContaining({ priority: TicketPriority.NORMAL }));
  });

  it("asks for a title", async () => {
    const event = fakeEvent<Parameters<typeof newActions.create>[0]>({
      clients: stubClients({}),
      form: { title: "  " },
    });
    expect(await newActions.create(event)).toMatchObject({ status: 400 });
  });

  it("suggests articles for a typed title", async () => {
    const clients = stubClients({
      knowledge: {
        suggestArticles: ({ title, category }) => {
          expect(title).toBe("vpn is down");
          expect(category).toBe("network");
          return { articles: [create(ArticleSchema, { id: "a-7", title: "Reset the VPN" })] };
        },
      },
    });
    const event = fakeEvent<Parameters<typeof newActions.suggest>[0]>({
      clients,
      form: { title: "vpn is down", category: String(TicketCategory.NETWORK) },
    });
    expect(await newActions.suggest(event)).toEqual({ suggestions: [{ id: "a-7", title: "Reset the VPN" }] });
  });
});

describe("ticket detail", () => {
  it("assembles the ticket, thread, files and timers", async () => {
    const record = create(TicketSchema, {
      id: "t-1",
      title: "Laptop",
      attachmentIds: ["att-1"],
      assigneeId: "u-alex",
    });
    const clients = stubClients({
      ticket: {
        getTicket: () => create(GetTicketResponseSchema, { ticket: record }),
        listComments: () => ({
          comments: [create(CommentSchema, { id: "c-1", authorId: "u-alex", body: "Hi", attachmentIds: [] })],
        }),
      },
      sla: { getTicketSla: () => ({ response: { breached: false }, resolution: { breached: false } }) },
      attachment: {
        listAttachments: () => ({
          attachments: [create(AttachmentSchema, { id: "att-1", fileName: "a.png", scanStatus: ScanStatus.CLEAN })],
        }),
        getDownloadUrl: () => ({ url: "http://files.example.com/a.png" }),
      },
      user: { getUser: () => ({ name: "Alex" }) },
    });
    const result = await loadDetail(fakeEvent<Event<typeof loadDetail>>({ clients, params: { id: "t-1" } }));
    expect(result?.ticket.id).toBe("t-1");
    expect(result?.comments).toHaveLength(1);
    expect(result?.urls).toEqual({ "att-1": "http://files.example.com/a.png" });
    expect(result?.names["u-alex"]).toBe("Alex");
  });

  it("sends a public reply", async () => {
    const addComment = vi.fn(() => create(CommentSchema, {}));
    const event = fakeEvent<Parameters<typeof detailActions.comment>[0]>({
      clients: stubClients({ ticket: { addComment } }),
      params: { id: "t-1" },
      form: { body: "It is plugged in", attachmentId: ["att-2"] },
    });
    expect(await detailActions.comment(event)).toEqual({ notice: "Reply sent." });
    expect(addComment).toHaveBeenCalledWith({
      ticketId: "t-1",
      body: "It is plugged in",
      internal: false,
      attachmentIds: ["att-2"],
    });
  });

  it("reopens a resolved ticket", async () => {
    const reopenTicket = vi.fn(() => ticket("t-1", TicketStatus.OPEN));
    const event = fakeEvent<Parameters<typeof detailActions.reopen>[0]>({
      clients: stubClients({ ticket: { reopenTicket } }),
      params: { id: "t-1" },
    });
    await detailActions.reopen(event);
    expect(reopenTicket).toHaveBeenCalledWith({ ticketId: "t-1" });
  });
});

describe("inbox", () => {
  it("marks one notification read", async () => {
    const markRead = vi.fn(() => ({ marked: 1 }));
    const event = fakeEvent<Parameters<typeof inboxActions.read>[0]>({
      clients: stubClients({ notifications: { markRead } }),
      form: { id: "n-1" },
    });
    await inboxActions.read(event);
    expect(markRead).toHaveBeenCalledWith({ ids: ["n-1"] });
  });
});

describe("settings", () => {
  it("reads and saves a preference per notification kind", async () => {
    let sent: MessageInitShape<typeof SetPreferencesRequestSchema> | undefined;
    const clients = stubClients({
      user: {
        getPreferences: () => ({ kinds: [{ kind: "ticket.status", push: false, sms: true, inApp: true }], locale: "en", timeZone: "UTC" }),
        setPreferences: (request) => {
          sent = request;
          return { kinds: [], locale: "", timeZone: "" };
        },
      },
    });
    const loaded = await loadSettings(fakeEvent<Event<typeof loadSettings>>({ clients }));
    expect(loaded?.kinds.find((item) => item.kind === "ticket.status")).toMatchObject({ push: false, sms: true });

    const event = fakeEvent<Parameters<typeof settingsActions.save>[0]>({
      clients,
      form: { locale: "en", timeZone: "UTC", "sms:ticket.status": "on" },
    });
    await settingsActions.save(event);
    const saved = sent?.preferences?.kinds?.find((item) => item.kind === "ticket.status");
    expect(saved).toEqual({ kind: "ticket.status", push: false, sms: true, inApp: false });
  });
});
