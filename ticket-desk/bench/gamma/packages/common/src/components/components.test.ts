import { fireEvent, render, screen } from "@testing-library/svelte";
import { create } from "@bufbuild/protobuf";
import { TimestampSchema } from "@bufbuild/protobuf/wkt";
import { ScanStatus, AttachmentSchema } from "@gamma/protobuf/attachment";
import {
  CommentSchema,
  TicketCategory,
  TicketPriority,
  TicketSchema,
  TicketStatus,
} from "@gamma/protobuf/ticket";
import { tick } from "svelte";
import { afterEach, describe, expect, it, vi } from "vitest";
import AttachmentList from "./AttachmentList.svelte";
import CommentThread from "./CommentThread.svelte";
import DataTable from "./DataTable.svelte";
import PriorityChip from "./PriorityChip.svelte";
import SelectField from "./SelectField.svelte";
import SlaCountdown from "./SlaCountdown.svelte";
import SlaCountdownTimer from "./sla_countdown_timer.svelte";
import StatusBadge from "./StatusBadge.svelte";
import TextField from "./TextField.svelte";
import TicketAgeLabel from "./ticket_age_label.svelte";
import TicketCard from "./TicketCard.svelte";
import UploadField from "./UploadField.svelte";

afterEach(() => {
  vi.unstubAllEnvs();
});

describe("StatusBadge", () => {
  it("shows the readable status with its tone", () => {
    render(StatusBadge, { status: TicketStatus.PENDING_CUSTOMER });
    const badge = screen.getByTestId("status-badge");
    expect(badge).toHaveTextContent("Pending customer");
    expect(badge).toHaveClass("badge-warning");
  });
});

describe("TicketCard", () => {
  const ticket = create(TicketSchema, {
    id: "t-1",
    title: "Laptop will not boot",
    category: TicketCategory.HARDWARE,
    status: TicketStatus.OPEN,
    createdAt: create(TimestampSchema, { seconds: 1_000_000n }),
  });

  it("links to the ticket and shows who holds it", () => {
    render(TicketCard, {
      ticket: { ...ticket, assigneeId: "agent-1" },
      href: "/tickets/t-1",
      assigneeName: "Alex Agent",
      now: new Date(1_000_000_000 + 3 * 3_600_000),
    });
    expect(screen.getByRole("link")).toHaveAttribute("href", "/tickets/t-1");
    expect(screen.getByText("t-1 Laptop will not boot")).toBeInTheDocument();
    expect(screen.getByText("Hardware")).toBeInTheDocument();
    expect(screen.getByText("assigned to Alex Agent")).toBeInTheDocument();
  });

  it("shows the age on the card only when the flag is on", () => {
    vi.stubEnv("VITE_SHOW_TICKET_AGE", "true");
    render(TicketCard, { ticket, href: "/tickets/t-1", now: new Date(1_000_000_000 + 3 * 86_400_000) });
    expect(screen.getByText("opened 3 days ago")).toBeInTheDocument();
  });

  it("says unassigned when nobody holds it", () => {
    render(TicketCard, { ticket, href: "/tickets/t-1" });
    expect(screen.getByText("unassigned")).toBeInTheDocument();
  });
});

describe("PriorityChip", () => {
  it("shows the priority with its tone", () => {
    render(PriorityChip, { priority: TicketPriority.CRITICAL });
    expect(screen.getByTestId("priority-chip")).toHaveTextContent("Critical");
    expect(screen.getByTestId("priority-chip")).toHaveClass("chip-danger");
  });
});

describe("SlaCountdown", () => {
  const now = new Date(1_000_000_000);
  const inTwoHours = create(TimestampSchema, { seconds: 1_000_000n + 7_200n });

  it("counts down to the deadline", () => {
    render(SlaCountdown, { label: "Resolution", due: inTwoHours, now });
    expect(screen.getByTestId("sla-countdown")).toHaveTextContent("Resolution due in 2 h");
  });

  it("flags a breach", () => {
    render(SlaCountdown, { due: create(TimestampSchema, { seconds: 1_000_000n - 600n }), breached: true, now });
    expect(screen.getByTestId("sla-countdown")).toHaveTextContent("breached 10 min ago");
    expect(screen.getByTestId("sla-countdown")).toHaveClass("chip-danger");
  });

  it("says paused while the clock is stopped", () => {
    render(SlaCountdown, { due: inTwoHours, paused: true, now });
    expect(screen.getByTestId("sla-countdown")).toHaveTextContent("paused, 2 h left");
  });
});

describe("AttachmentList", () => {
  it("links only the files that have a download url", () => {
    const attachments = [
      create(AttachmentSchema, { id: "a-1", fileName: "boot-log.txt", size: 2048n, scanStatus: ScanStatus.CLEAN }),
      create(AttachmentSchema, { id: "a-2", fileName: "dump.bin", size: 10n, scanStatus: ScanStatus.PENDING }),
    ];
    render(AttachmentList, { attachments, urls: { "a-1": "https://files.example.com/a-1" } });
    expect(screen.getByRole("link", { name: "boot-log.txt" })).toHaveAttribute("href", "https://files.example.com/a-1");
    expect(screen.queryByRole("link", { name: "dump.bin" })).toBeNull();
    expect(screen.getByText("Scanning")).toBeInTheDocument();
  });
});

describe("DataTable", () => {
  interface Person {
    id: string;
    name: string;
  }
  const rows: Person[] = [
    { id: "1", name: "Alex" },
    { id: "2", name: "Blair" },
  ];
  const columns = [{ key: "name", label: "Name", text: (row: Person) => row.name }];
  const rowKey = (row: Person) => row.id;

  it("filters rows by what is typed", async () => {
    render(DataTable<Person>, { columns, rows, rowKey });
    expect(screen.getByText("Blair")).toBeInTheDocument();
    await fireEvent.input(screen.getByRole("searchbox"), { target: { value: "ale" } });
    expect(screen.queryByText("Blair")).toBeNull();
    expect(screen.getByText("Alex")).toBeInTheDocument();
  });

  it("shows the empty text", () => {
    render(DataTable<Person>, { columns, rows: [], rowKey, empty: "No people." });
    expect(screen.getByText("No people.")).toBeInTheDocument();
  });
});

describe("TicketAgeLabel", () => {
  const created_at = create(TimestampSchema, { seconds: 1_000_000n });
  const base = 1_000_000_000;

  it("renders nothing unless the flag is true", () => {
    render(TicketAgeLabel, { created_at, now: new Date(base + 86_400_000) });
    expect(screen.queryByTestId("ticket-age-label")).toBeNull();
  });

  it("reads the flag from the environment", () => {
    vi.stubEnv("VITE_SHOW_TICKET_AGE", "true");
    render(TicketAgeLabel, { created_at, now: new Date(base + 3 * 86_400_000) });
    expect(screen.getByTestId("ticket-age-label")).toHaveTextContent("opened 3 days ago");
  });

  it("uses the singular and smaller units", () => {
    render(TicketAgeLabel, { created_at, enabled: true, now: new Date(base + 3_600_000) });
    expect(screen.getByText("opened 1 hour ago")).toBeInTheDocument();
  });
});

describe("SlaCountdownTimer", () => {
  it("shows the time left as hh:mm:ss and ticks", () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date(1_000_000_000));
    const due_at = create(TimestampSchema, { seconds: 1_000_000n + 3_661n });
    render(SlaCountdownTimer, { due_at, now: new Date(1_000_000_000) });
    expect(screen.getByTestId("sla-countdown-timer")).toHaveTextContent("01:01:01");
    vi.advanceTimersByTime(2000);
    return tick().then(() => {
      expect(screen.getByTestId("sla-countdown-timer")).toHaveTextContent("01:00:59");
      vi.useRealTimers();
    });
  });
});

describe("CommentThread", () => {
  it("lists comments with the author's name", () => {
    const comments = [
      create(CommentSchema, { id: "c-1", authorId: "agent-1", body: "Which dock model?" }),
      create(CommentSchema, { id: "c-2", authorId: "cust-1", body: "A D6000." }),
    ];
    render(CommentThread, {
      comments,
      authorName: (id: string) => (id === "agent-1" ? "Alex Agent" : "Casey Customer"),
      currentUserId: "cust-1",
    });
    expect(screen.getByText("Alex Agent")).toBeInTheDocument();
    expect(screen.getByText("A D6000.")).toBeInTheDocument();
    expect(screen.getAllByRole("listitem")[1]).toHaveClass("comment-own");
  });

  it("shows an empty state", () => {
    render(CommentThread, { comments: [] });
    expect(screen.getByText("No comments yet.")).toBeInTheDocument();
  });
});

describe("form fields", () => {
  it("TextField labels the input and shows an error", () => {
    render(TextField, { label: "Title", error: "Required" });
    expect(screen.getByLabelText("Title")).toHaveAttribute("aria-invalid", "true");
    expect(screen.getByRole("alert")).toHaveTextContent("Required");
  });

  it("SelectField keeps the option type when the choice changes", async () => {
    render(SelectField, {
      label: "Category",
      value: 1,
      options: [
        { value: 1, label: "Hardware" },
        { value: 2, label: "Software" },
      ],
    });
    const select = screen.getByLabelText("Category") as HTMLSelectElement;
    expect(select.selectedOptions[0]).toHaveTextContent("Hardware");
    await fireEvent.change(select, { target: { value: "2" } });
    expect(select.selectedOptions[0]).toHaveTextContent("Software");
  });
});

describe("UploadField", () => {
  it("posts the chosen file and keeps its id for the form", async () => {
    const fetchMock = vi.fn(async () =>
      new Response(JSON.stringify({ id: "att-1", fileName: "shot.png", size: 2048 }), { status: 200 }),
    );
    vi.stubGlobal("fetch", fetchMock);
    render(UploadField, { ownerKind: "draft", ownerId: "u-1" });
    const input = screen.getByLabelText("Attachments");
    await fireEvent.change(input, { target: { files: [new File(["x"], "shot.png", { type: "image/png" })] } });
    expect(await screen.findByText(/shot.png/)).toBeInTheDocument();
    expect(document.querySelector('input[name="attachmentId"]')).toHaveValue("att-1");
    const body = (fetchMock.mock.calls[0] as unknown as [string, RequestInit])[1].body as FormData;
    expect(body.get("ownerKind")).toBe("draft");
    expect(body.get("ownerId")).toBe("u-1");
    vi.unstubAllGlobals();
  });

  it("shows the reason an upload was refused", async () => {
    vi.stubGlobal("fetch", async () => new Response(JSON.stringify({ error: "Files are limited to 10 MB." }), { status: 413 }));
    render(UploadField, { ownerKind: "ticket", ownerId: "t-1" });
    await fireEvent.change(screen.getByLabelText("Attachments"), {
      target: { files: [new File(["x"], "big.bin")] },
    });
    expect(await screen.findByRole("alert")).toHaveTextContent("Files are limited to 10 MB.");
    vi.unstubAllGlobals();
  });
});
