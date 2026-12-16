import { describe, expect, it } from "vitest";
import { answered, detailText, failed, first } from "./list.js";

describe("the list", () => {
  it("keeps the events it has when the server fails", () => {
    const shown = answered(first, { events: [{ id: "a" }] });
    const after = failed(shown);
    expect(after.events).toEqual([{ id: "a" }]);
    expect(after.serverDown).toBe(true);
  });

  it("clears the server message at the next good answer", () => {
    expect(answered(failed(first), { events: [] }).serverDown).toBe(false);
  });

  it("shows an ellipsis for an event the server sent without its detail", () => {
    expect(detailText({ id: "a" })).toBe("…");
    expect(detailText({ id: "a", detail: { orderId: "o1" } })).toBe('{"orderId":"o1"}');
  });
});
