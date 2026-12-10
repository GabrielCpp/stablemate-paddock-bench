import type { Clients } from "./clients";

export async function resolveNames(
  clients: Clients,
  subs: Iterable<string>,
): Promise<Record<string, string>> {
  const unique = [...new Set([...subs].filter((sub) => sub !== ""))];
  const entries = await Promise.all(
    unique.map(async (sub): Promise<[string, string]> => {
      try {
        const user = await clients.user.getUser({ sub });
        return [sub, user.name || user.email || sub];
      } catch {
        return [sub, sub];
      }
    }),
  );
  return Object.fromEntries(entries);
}
