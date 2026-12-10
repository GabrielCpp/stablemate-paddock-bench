---
type: fixture
slug: dana-article-to-rate
title: Dana's article to rate
---
# Dana's article to rate

Dana is signed in, and the agent Alex has just published a new article in the `other` category
that nobody has rated yet, made for this scenario alone, because the scenario rates it.

- provides:
  - id — the article's id
    - from: [publish](#publish)
    - read: id
  - title — the article's title, unique to this scenario
    - from: [publish](#publish)
    - read: title
- needs:
  - [Signed-in Dana](signed-in-dana.md)
- lifetime: scenario
- code: `docs/services/customer-ui/ops/zeta.py::main` @a66094f1415e

## Steps

### publish

- kind: seed
- run: python3 -I docs/services/customer-ui/ops/zeta.py article "Scanner skips pages"
