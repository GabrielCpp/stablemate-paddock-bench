---
type: endpoint
slug: suggest-articles
title: suggest-articles
---
# suggest-articles

While the caller types a new ticket's title, the phone shows up to three help articles that may
solve the problem before anyone opens a ticket.

The knowledge service scores every published article against the words of the title. A word
counts once it has three letters or more and is not a filler word such as `the` or `my`. Each word
found in the article's title adds 40, in its tags 30 and in its body 10. An article of the chosen
category adds 5. Helpful votes minus unhelpful ones add up to 4 more. The three best scores win,
and a tie goes to the lower article id. Draft and archived articles are never suggested.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: GET
- path: /v1/articles:suggest
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"articles": [{"id": "KB-2", "title": "Connect to the VPN from home", "category": "network", "helpful": 20, "updatedAt": "2026-10-19T10:00:00Z"}]}`
  - field: `articles` holds up to three article summaries, each with `id`, `title`, `category`, `helpful` and `updatedAt`
- status: 200 with three suggestions for a title about the VPN
- verify: http_status(code=200, path="/v1/articles:suggest?title=VPN%20keeps%20dropping&category=network")
- verify: count(subject="$.articles", equals=3)
- auth: a signed-in caller of any role
- verify: http_status(code=401, path="/v1/articles:suggest?title=printer")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.SuggestArticles` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/service.go::Service.SuggestArticles` @95099c714128
- code: `repo://zeta/mobile-gateway/service/service.go::articleSummary` @95099c714128

## Invocations

### matching-words

- on: [suggest-articles](suggest-articles.md)
- trigger: Casey types "VPN keeps dropping" under the category network
- does: answers 200 and puts first the article whose title, tags and body hold the title's words
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/articles:suggest?title=VPN%20keeps%20dropping&category=network")
- verify: json_path(path="$.articles[0].id", equals="KB-2")
- verify: json_path(path="$.articles[0].title", equals="Connect to the VPN from home")

### category-only

- on: [suggest-articles](suggest-articles.md)
- trigger: Casey types "printer" under the category hardware
- does: answers 200 and ranks the articles of the chosen category above the others when no word matches
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/articles:suggest?title=printer&category=hardware")
- verify: json_path(path="$.articles[0].id", equals="KB-3")
- verify: json_path(path="$.articles[1].id", equals="KB-4")
- verify: json_path(path="$.articles[2].id", equals="KB-1")

### nothing-matches

- on: [suggest-articles](suggest-articles.md)
- trigger: Casey types "printer" and picks no category
- does: answers 200 and falls back to the best rated articles, lowest id first
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/articles:suggest?title=printer")
- verify: json_path(path="$.articles[0].id", equals="KB-1")
- verify: json_path(path="$.articles[1].id", equals="KB-2")
- verify: json_path(path="$.articles[2].id", equals="KB-3")

### draft-never-suggested

- on: [suggest-articles](suggest-articles.md)
- trigger: Casey types the exact title of the draft article KB-7 under its category
- does: answers 200 and never suggests the draft
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/articles:suggest?title=Wi-Fi%20keeps%20disconnecting&category=network")
- verify: omits(subject="$.articles", text="KB-7")
- verify: json_path(path="$.articles[0].id", equals="KB-2")
