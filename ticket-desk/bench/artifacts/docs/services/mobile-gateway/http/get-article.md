---
type: endpoint
slug: get-article
title: get-article
---
# get-article

One help article, as the phone shows it in full: its title, body, category, tags and how many
readers found it helpful or not.

A customer reads published articles only. A draft or an archived article answers 404 to a
customer, as if it did not exist. Staff read every article.

The cases sign in as Casey.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: GET
- path: /v1/articles/{article_id}
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Published article](../fixtures/published-article.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"id": "KB-1", "title": "Reset your password", "body": "Open the sign-in page, choose Forgot password and follow the link sent to your email. The link expires after an hour.", "category": "access", "tags": ["password", "sign-in", "account"], "helpful": 12, "unhelpful": 1, "updatedAt": "2026-10-18T10:00:00Z"}`
- status: 200 with the article
- verify: http_status(code=200, path="/v1/articles/@published-article.article_id")
- verify: json_path(path="$.id", matches="^KB-[0-9]+$")
- errors: 404 when the article is a draft and the caller is a customer
- verify: http_status(code=404, path="/v1/articles/KB-7")
- verify: json_path(path="$.message", equals="article KB-7 not found")
- errors: 404 when no article has that id
- verify: http_status(code=404, path="/v1/articles/KB-404")
- verify: json_path(path="$.message", equals="article KB-404 not found")
- auth: a signed-in caller of any role
- verify: http_status(code=401, path="/v1/articles/KB-1")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.GetArticle` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/more.go::Service.GetArticle` @04e3f5cec4c4
- code: `repo://zeta/mobile-gateway/service/more.go::article` @04e3f5cec4c4

## Invocations

### whole-article

- on: [get-article](get-article.md)
- trigger: Casey opens "Reset your password"
- does: answers 200 with the whole body and the tags
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/articles/KB-1")
- verify: json_path(path="$.body", equals="Open the sign-in page, choose Forgot password and follow the link sent to your email. The link expires after an hour.")
- verify: count(subject="$.tags", equals=3)
- verify: json_path(path="$.tags[0]", equals="password")

### vote-counts

- on: [get-article](get-article.md)
- trigger: Casey opens "Connect to the VPN from home"
- does: answers 200 with the helpful and unhelpful vote counts
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- verify: http_status(code=200, path="/v1/articles/KB-2")
- verify: json_path(path="$.helpful", equals=20)
- verify: json_path(path="$.unhelpful", equals=2)
