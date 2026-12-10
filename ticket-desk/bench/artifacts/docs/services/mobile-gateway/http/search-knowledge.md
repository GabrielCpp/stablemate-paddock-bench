---
type: endpoint
slug: search-knowledge
title: search-knowledge
---
# search-knowledge

The help search. The caller types words and gets the matching help articles, best match first, one
page at a time.

The knowledge service splits the query into words, drops a word of fewer than three letters and the
filler words such as `the` or `my`, and scores each article the caller may read. Each word found in
the article's title adds 4, in its tags 3 and in its body 1. An article that scores nothing is left
out, and a tie goes to the lower article id. A customer reads published articles only. Staff also
read drafts and archived articles. A query with no word left answers an empty list. Paging follows
[Phone JSON](../concepts/phone-json.md#lists).

The cases sign in as Casey.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: GET
- path: /v1/articles
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"articles": [{"id": "KB-1", "title": "Reset your password", "category": "access", "helpful": 12, "updatedAt": "2026-10-18T10:00:00Z"}], "nextPageToken": ""}`
  - field: `articles` holds article summaries, each with `id`, `title`, `category`, `helpful` and `updatedAt`
- status: 200 with the articles matching "vpn"
- verify: http_status(code=200, path="/v1/articles?query=vpn")
- verify: json_path(path="$.articles[0].title", equals="Connect to the VPN from home")
- errors: 400 when the page token is not one the search handed out
- verify: http_status(code=400, path="/v1/articles?query=vpn&page_token=zzz")
- verify: json_path(path="$.message", equals="invalid page token")
- auth: a signed-in caller of any role
- verify: http_status(code=401, path="/v1/articles?query=vpn")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.SearchKnowledge` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/more.go::Service.SearchKnowledge` @04e3f5cec4c4

## Invocations

### ranking

- on: [search-knowledge](search-knowledge.md)
- trigger: Casey searches for "password sign"
- does: answers 200 and ranks the article holding the words in its title and tags above the one holding them only in its body
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/articles?query=password%20sign")
- verify: count(subject="$.articles", equals=2)
- verify: json_path(path="$.articles[0].id", equals="KB-1")
- verify: json_path(path="$.articles[1].id", equals="KB-2")

### archived-left-out

- on: [search-knowledge](search-knowledge.md)
- trigger: Casey searches for "vpn", which the archived article KB-8 also matches
- does: answers 200 and leaves out the archived article a customer may not read
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/articles?query=vpn")
- verify: count(subject="$.articles", equals=1)
- verify: omits(subject="$.articles", text="KB-8")

### short-words

- on: [search-knowledge](search-knowledge.md)
- trigger: Casey searches for "vp"
- does: answers 200 with no article, as a word of two letters is ignored
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/articles?query=vp")
- verify: count(subject="$.articles", equals=0)

### one-per-page

- on: [search-knowledge](search-knowledge.md)
- trigger: Casey's phone asks for one result per page
- does: answers 200 with one article and the token of the next page
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/articles?query=password%20sign&page_size=1")
- verify: count(subject="$.articles", equals=1)
- verify: json_path(path="$.nextPageToken", equals="bzox")
