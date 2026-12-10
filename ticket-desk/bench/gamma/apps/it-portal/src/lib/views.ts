export interface SavedView {
  name: string;
  query: string;
}

export const viewsStorageKey = "portal_views";

export function parseViews(raw: string | undefined): SavedView[] {
  if (!raw) {
    return [];
  }
  try {
    const parsed: unknown = JSON.parse(raw);
    if (!Array.isArray(parsed)) {
      return [];
    }
    return parsed
      .filter(
        (item): item is SavedView =>
          typeof item === "object" &&
          item !== null &&
          typeof item.name === "string" &&
          typeof item.query === "string",
      )
      .slice(0, 20);
  } catch {
    return [];
  }
}

export function addView(views: readonly SavedView[], view: SavedView): SavedView[] {
  return [...views.filter((item) => item.name !== view.name), view].slice(-20);
}

export function removeView(views: readonly SavedView[], name: string): SavedView[] {
  return views.filter((item) => item.name !== name);
}

export function readViews(storage: Pick<Storage, "getItem">): SavedView[] {
  return parseViews(storage.getItem(viewsStorageKey) ?? undefined);
}

export function writeViews(storage: Pick<Storage, "setItem">, views: readonly SavedView[]): void {
  storage.setItem(viewsStorageKey, JSON.stringify(views));
}
