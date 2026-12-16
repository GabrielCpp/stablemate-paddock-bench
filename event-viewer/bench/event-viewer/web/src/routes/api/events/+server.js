import { VIEWER_URL } from "$app/env/private";
import { readEvents } from "#lib/viewer.js";

export function GET({ request }) {
  return readEvents(VIEWER_URL, request.headers.get("authorization"));
}
