import { describe, expect, it } from "vitest";
import { readEvents } from "./viewer.js";

describe("the events the server reads for the browser", () => {
  it("carries the reader's token and passes the answer through", async () => {
    let asked;
    const send = async (url, options) => {
      asked = { url: url.href, ...options.headers };
      return new Response("unauthorized\n", { status: 401, headers: { "WWW-Authenticate": "Bearer", "X-Inner": "1" } });
    };
    const answer = await readEvents("http://viewer:8080", "Bearer t", send);
    expect(asked).toEqual({ url: "http://viewer:8080/api/events", Authorization: "Bearer t" });
    expect(answer.status).toBe(401);
    expect(answer.headers.get("www-authenticate")).toBe("Bearer");
    expect(answer.headers.has("x-inner")).toBe(false);
    expect(await answer.text()).toBe("unauthorized\n");
  });

  it("answers 502 when the viewer can't be reached", async () => {
    const answer = await readEvents("http://viewer:8080", "Bearer t", async () => { throw new TypeError("fetch failed"); });
    expect(answer.status).toBe(502);
  });
});
