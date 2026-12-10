export const REFRESH_MS = 5000;
export const SERVER_DOWN = "Can't reach the server. Retrying every 5 seconds.";
export const FLAGS_DOWN = "Details unavailable: the flag service can't be reached.";

export const first = { events: [], loaded: false, serverDown: false, detailUnavailable: false };

export function answered(state, body) {
  return { events: body.events ?? [], loaded: true, serverDown: false, detailUnavailable: Boolean(body.detailUnavailable) };
}

export function failed(state) {
  return { ...state, serverDown: true };
}

export function detailText(event) {
  return event.detail == null ? "…" : JSON.stringify(event.detail);
}
