---
type: fixture
slug: fresh-article
title: Fresh article
---
# Fresh article

The agent Alex has written and published a new help article in the `other` category that nobody
has rated yet. Its body reads "Restart the printer, then clear the queue." One such article is
published per run and every claim that only reads it shares it, because the help centre lists the
fifty newest published articles and more new ones would push the seeded articles off it. A claim
that rates an article uses [an article to rate](dana-article-to-rate.md) instead.

- provides:
  - id — the article's id, such as `KB-7`
    - from: [publish](#publish)
    - read: id
  - title — the article's title, unique to this run
    - from: [publish](#publish)
    - read: title
- lifetime: lap
- code: `docs/services/customer-ui/ops/zeta.py::main` @a66094f1415e

## Steps

### publish

- kind: seed
- run: python3 -I docs/services/customer-ui/ops/zeta.py article "Printer queue is stuck"
