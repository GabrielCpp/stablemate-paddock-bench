---
type: concept
slug: saved-views
title: Saved views
---
# Saved views

A saved view is a name for one [queue filter](queue-filter.md): the query string of the
[queue](../gui/screens/queue.md) the agent was looking at when they saved it. Views live in the
browser only, in `localStorage` under the key `portal_views`, so they follow the browser and not
the account.

- code: `repo://gamma/apps/it-portal/src/lib/views.ts` @668ca4892a75

## The stored value

A JSON array of objects, oldest first, each with exactly two string fields:

```json
[{"name":"Critical only","query":"priority=4"}]
```

- `name` — the trimmed name the agent typed. A blank name saves nothing.
- `query` — the page's query string without the leading `?`, empty for the bare queue.

## Rules

- Saving under a name already used replaces that view and moves it to the end.
- The list keeps at most 20 views. Saving a 21st drops the oldest.
- A stored value that is not a JSON array reads as no views. Entries without a string `name` and
  a string `query` are skipped, and only the first 20 valid entries are read.
- Removing a view drops every view of that name and writes the list back.
