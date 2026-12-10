import { create } from "@bufbuild/protobuf";
import { alex, casey, fakeEvent, stubClients } from "@gamma/common/testing";
import type { ListTicketsRequest } from "@gamma/protobuf/ticket";
import { ArticleSchema } from "@gamma/protobuf/knowledge";
import { AssetSchema } from "@gamma/protobuf/asset";
import { CommentSchema, GetTicketResponseSchema, TicketSchema, TicketStatus } from "@gamma/protobuf/ticket";
import { UserRole } from "@gamma/protobuf/user";
import { describe, expect, it, vi } from "vitest";
import { actions as assetActions } from "./assets/+page.server";
import { actions as ticketActions, load as loadTicket } from "./tickets/[id]/+page.server";
import { actions as articleActions } from "./knowledge/new/+page.server";
import { load as loadAdmin } from "./admin/+layout.server";
import { actions as roleActions } from "./admin/+page.server";
import { load as loadAudit } from "./admin/audit/+page.server";
import { actions as queueActions, load as loadQueue } from "./+page.server";

type Event<T> = Parameters<T extends (event: infer E) => unknown ? (event: E) => unknown : never>[0];

describe("queue", () => {
  it("lists with the filters from the query and resolves who holds each ticket", async () => {
    const seen: ListTicketsRequest[] = [];
    const clients = stubClients({
      ticket: {
        listTickets: (request) => {
          seen.push(request as ListTicketsRequest);
          return {
            tickets: [create(TicketSchema, { id: "t-1", assigneeId: "u-alex", status: TicketStatus.OPEN })],
            total: 1,
          };
        },
        getQueueSummary: () => ({ total: 1 }),
      },
      sla: { listAtRisk: () => ({ tickets: [{ timer: "resolution", remainingMinutes: 30n, sla: { ticketId: "t-1" } }] }) },
      user: { getUser: () => ({ name: "Alex" }) },
    });
    const event = fakeEvent<Event<typeof loadQueue>>({
      clients,
      user: alex,
      url: `http://localhost/?status=${TicketStatus.OPEN}&assignee=me`,
    });
    const result = await loadQueue(event);
    expect(seen[0]).toMatchObject({ statuses: [TicketStatus.OPEN], assigneeId: "u-alex" });
    expect(result.names).toEqual({ "u-alex": "Alex" });
    expect(result.atRisk).toHaveLength(1);
    expect(result).not.toHaveProperty("views");
  });

  it("keeps only unassigned tickets for the unassigned filter", async () => {
    const clients = stubClients({
      ticket: {
        listTickets: () => ({
          tickets: [
            create(TicketSchema, { id: "t-1", assigneeId: "u-alex" }),
            create(TicketSchema, { id: "t-2", assigneeId: "" }),
          ],
          total: 2,
        }),
        getQueueSummary: () => ({ total: 2 }),
      },
      sla: { listAtRisk: () => ({ tickets: [] }) },
      user: { getUser: () => ({ name: "Alex" }) },
    });
    const event = fakeEvent<Event<typeof loadQueue>>({ clients, user: alex, url: "http://localhost/?assignee=none" });
    const result = await loadQueue(event);
    expect(result.tickets.map((item) => item.id)).toEqual(["t-2"]);
  });
});

describe("ticket detail", () => {
  it("gathers the ticket with its links, history and choices", async () => {
    const record = create(TicketSchema, { id: "t-1", assetIds: ["as-1"], articleIds: ["a-1"], customerId: "u-casey" });
    const clients = stubClients({
      ticket: {
        getTicket: () => create(GetTicketResponseSchema, { ticket: record }),
        listComments: () => ({ comments: [create(CommentSchema, { id: "c-1", internal: true, authorId: "u-alex" })] }),
        listHistory: () => ({ entries: [{ id: "h-1", actorId: "u-alex", field: "status" }] }),
      },
      sla: { getTicketSla: () => ({}) },
      user: { listAgents: () => ({ agents: [{ sub: "u-alex", name: "Alex" }] }), getUser: () => ({ name: "Alex" }) },
      asset: {
        listAssets: () => ({ assets: [create(AssetSchema, { id: "as-1" }), create(AssetSchema, { id: "as-2" })] }),
        getAsset: () => create(AssetSchema, { id: "as-1", tag: "LT-1" }),
      },
      knowledge: {
        listArticles: () => ({ articles: [create(ArticleSchema, { id: "a-1" }), create(ArticleSchema, { id: "a-2" })] }),
        getArticle: () => create(ArticleSchema, { id: "a-1" }),
      },
    });
    const result = await loadTicket(fakeEvent<Event<typeof loadTicket>>({ clients, user: alex, params: { id: "t-1" } }));
    expect(result.assetChoices.map((item) => item.id)).toEqual(["as-2"]);
    expect(result.articleChoices.map((item) => item.id)).toEqual(["a-2"]);
    expect(result.linkedAssets).toHaveLength(1);
    expect(result.history).toHaveLength(1);
    expect(result.comments[0].internal).toBe(true);
  });

  it("assigns to the signed in agent with their team", async () => {
    const assignTicket = vi.fn(() => create(TicketSchema, {}));
    const event = fakeEvent<Parameters<typeof ticketActions.assignSelf>[0]>({
      clients: stubClients({ ticket: { assignTicket } }),
      user: alex,
      params: { id: "t-1" },
    });
    await ticketActions.assignSelf(event);
    expect(assignTicket).toHaveBeenCalledWith({ ticketId: "t-1", assigneeId: "u-alex", teamId: "team-1" });
  });

  it("moves the ticket with a note and rejects an empty choice", async () => {
    const transitionTicket = vi.fn(() => create(TicketSchema, {}));
    const clients = stubClients({ ticket: { transitionTicket } });
    const moved = fakeEvent<Parameters<typeof ticketActions.transition>[0]>({
      clients,
      user: alex,
      params: { id: "t-1" },
      form: { toStatus: String(TicketStatus.PENDING_CUSTOMER), comment: "Which cable?" },
    });
    await ticketActions.transition(moved);
    expect(transitionTicket).toHaveBeenCalledWith({
      ticketId: "t-1",
      toStatus: TicketStatus.PENDING_CUSTOMER,
      comment: "Which cable?",
    });
    const empty = fakeEvent<Parameters<typeof ticketActions.transition>[0]>({
      clients,
      user: alex,
      params: { id: "t-1" },
      form: { toStatus: "0" },
    });
    expect(await ticketActions.transition(empty)).toMatchObject({ status: 400 });
  });

  it("posts an internal comment", async () => {
    const addComment = vi.fn(() => create(CommentSchema, {}));
    const event = fakeEvent<Parameters<typeof ticketActions.comment>[0]>({
      clients: stubClients({ ticket: { addComment } }),
      user: alex,
      params: { id: "t-1" },
      form: { body: "@casey ping", visibility: "internal" },
    });
    await ticketActions.comment(event);
    expect(addComment).toHaveBeenCalledWith(expect.objectContaining({ internal: true, body: "@casey ping" }));
  });

  it("links a device", async () => {
    const linkAsset = vi.fn(() => create(TicketSchema, {}));
    const event = fakeEvent<Parameters<typeof ticketActions.linkAsset>[0]>({
      clients: stubClients({ ticket: { linkAsset } }),
      user: alex,
      params: { id: "t-1" },
      form: { assetId: "as-1" },
    });
    await ticketActions.linkAsset(event);
    expect(linkAsset).toHaveBeenCalledWith({ ticketId: "t-1", assetId: "as-1" });
  });
});

describe("assets and knowledge", () => {
  it("creates an asset and opens it", async () => {
    const createAsset = vi.fn(() => create(AssetSchema, { id: "as-9" }));
    const event = fakeEvent<Parameters<typeof assetActions.create>[0]>({
      clients: stubClients({ asset: { createAsset } }),
      user: alex,
      form: { tag: "LT-9", model: "ThinkPad", kind: "1", warrantyEnd: "2028-01-31" },
    });
    await expect(assetActions.create(event)).rejects.toMatchObject({ status: 303, location: "/assets/as-9" });
    expect(createAsset).toHaveBeenCalledWith(expect.objectContaining({ tag: "LT-9", model: "ThinkPad" }));
  });

  it("creates an article draft with split tags", async () => {
    const createArticle = vi.fn(() => create(ArticleSchema, { id: "a-5" }));
    const event = fakeEvent<Parameters<typeof articleActions.create>[0]>({
      clients: stubClients({ knowledge: { createArticle } }),
      user: alex,
      form: { title: "Reset VPN", body: "Steps", category: "network", tags: "vpn, remote ," },
    });
    await expect(articleActions.create(event)).rejects.toMatchObject({ location: "/knowledge/a-5" });
    expect(createArticle).toHaveBeenCalledWith({ title: "Reset VPN", body: "Steps", category: "network", tags: ["vpn", "remote"] });
  });
});

describe("admin", () => {
  it("refuses everyone but an administrator", () => {
    const event = (user: typeof alex) => fakeEvent<Event<typeof loadAdmin>>({ clients: stubClients({}), user });
    expect(() => loadAdmin(event(alex))).toThrow();
    expect(() => loadAdmin(event(casey))).toThrow();
    expect(loadAdmin(event({ ...alex, role: "admin" }))).toEqual({});
  });

  it("sets a role", async () => {
    const setRole = vi.fn(() => ({}));
    const event = fakeEvent<Parameters<typeof roleActions.setRole>[0]>({
      clients: stubClients({ user: { setRole } }),
      user: { ...alex, role: "admin" },
      form: { sub: "u-blair", role: String(UserRole.AGENT) },
    });
    await roleActions.setRole(event);
    expect(setRole).toHaveBeenCalledWith({ sub: "u-blair", role: UserRole.AGENT });
  });

  it("reads the audit chain of one ticket", async () => {
    const listAuditEvents = vi.fn(() => ({ events: [{ id: "e-1", action: "ticket.created" }] }));
    const result = await loadAudit(
      fakeEvent<Event<typeof loadAudit>>({
        clients: stubClients({ audit: { listAuditEvents } }),
        url: "http://localhost/admin/audit?objectKind=ticket&objectId=t-1",
      }),
    );
    expect(result.events).toHaveLength(1);
    expect(listAuditEvents).toHaveBeenCalledWith(expect.objectContaining({ objectKind: "ticket", objectId: "t-1" }));
  });
});
