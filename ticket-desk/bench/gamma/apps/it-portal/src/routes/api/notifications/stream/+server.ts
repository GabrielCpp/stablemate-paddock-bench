import { relayNotifications } from "@gamma/common/server";
import type { RequestHandler } from "./$types";

export const GET: RequestHandler = (event) => relayNotifications(event);
