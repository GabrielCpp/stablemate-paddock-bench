---
type: endpoint
slug: rate-article
title: rate-article
---
# rate-article

The "Was this helpful?" buttons under an article. The caller votes once per article, yes or no, and
the answer is the article with its new vote counts.

The knowledge service keeps one vote per person and article, and refuses a second vote with 400.
Only a published article takes votes. A draft or an archived article answers 404, as if it did not
exist.

The cases sign in as Casey and vote on articles an agent published for the purpose, so no seeded
article's counts change.

- server: [Mobile gateway REST API](mobile-gateway.md)
- method: POST
- path: /v1/articles/{article_id}:rate
- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Published article](../fixtures/published-article.md)
- fixture: [Article Casey already rated](../fixtures/rated-article.md)
- arrange: header(name="Authorization", value="Bearer @signed-in.token")
- response:
  - media: `application/json`
  - body: `{"id": "KB-9", "title": "Clean the keyboard tray", "body": "Lift the tray, wipe it with a dry cloth and let it dry before you plug the keyboard back in.", "category": "other", "tags": ["keyboard", "cleaning"], "helpful": 1, "unhelpful": 0, "updatedAt": "2026-10-26T10:00:00.123456789Z"}`
  - field: the body is the article, as [get-article](get-article.md) describes it
- status: 200 with the article, counting the caller's helpful vote
- arrange: body(field="helpful", value=true)
- verify: http_status(code=200, path="/v1/articles/@published-article.article_id:rate")
- verify: json_path(path="$.helpful", equals=1)
- verify: json_path(path="$.unhelpful", equals=0)
- errors: 400 when the caller already voted on the article
- arrange: body(field="helpful", value=false)
- verify: http_status(code=400, path="/v1/articles/@rated-article.rated_article_id:rate")
- verify: json_path(path="$.message", equals="you already rated this article")
- errors: 404 when the article is a draft
- arrange: body(field="helpful", value=true)
- verify: http_status(code=404, path="/v1/articles/KB-7:rate")
- verify: json_path(path="$.message", equals="article KB-7 not found")
- auth: a signed-in caller of any role
- arrange: body(field="helpful", value=true)
- verify: http_status(code=401, path="/v1/articles/KB-7:rate")
- verify: json_path(path="$.code", equals=16)
- code: `repo://zeta/mobile-gateway/server/server.go::Server.RateArticle` @e2be0648d23f
- code: `repo://zeta/mobile-gateway/service/more.go::Service.RateArticle` @04e3f5cec4c4
- moves: [Article without votes](mobile-gateway.md#article-without-votes) to [Article with a helpful vote](mobile-gateway.md#article-with-a-helpful-vote)
