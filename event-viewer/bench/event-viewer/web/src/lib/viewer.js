const PASSED = ["content-type", "www-authenticate"];

export async function readEvents(viewerUrl, authorization, send = fetch) {
  let answer;
  try {
    answer = await send(new URL("/api/events", viewerUrl), { headers: authorization ? { Authorization: authorization } : {} });
  } catch {
    return new Response("viewer unavailable\n", { status: 502, headers: { "Content-Type": "text/plain; charset=utf-8" } });
  }
  const headers = new Headers();
  for (const name of PASSED) if (answer.headers.has(name)) headers.set(name, answer.headers.get(name));
  return new Response(answer.body, { status: answer.status, headers });
}
