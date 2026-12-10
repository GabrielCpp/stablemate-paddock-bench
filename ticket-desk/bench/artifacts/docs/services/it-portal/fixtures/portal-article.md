---
type: fixture
slug: portal-article
title: Fresh article
---
# Fresh article

A draft help article nobody has touched, written for this scenario alone, with the browser
signed in as Alex. [The record script](../ops/open-ticket.mjs) signs Alex in at the identity
provider the way a browser does and calls `knowledge.v1.KnowledgeService/CreateArticle` with
the title `QA article <stamp>`, the body `Restart the client.`, the category `network` and the
tag `vpn`, the way New article's Create draft does. It then opens a fresh ticket as Casey and
links the article to it, the way the ticket page's Link does. That ticket is the newest in the
queue, so a walk reaches the article from the queue through the ticket.

- provides:
  - id — the new article's id
    - from: [open-article](#open-article)
    - read: id
  - title — the new article's title, `QA article <stamp>`
    - from: [open-article](#open-article)
    - read: title
- needs:
  - [Signed-in agent](portal-agent.md)
- lifetime: scenario

## Steps

### open-article

- kind: seed
- run: PATH="$HOME/.cache/it-portal-book/node/bin:$PATH" node docs/services/it-portal/ops/open-ticket.mjs article
