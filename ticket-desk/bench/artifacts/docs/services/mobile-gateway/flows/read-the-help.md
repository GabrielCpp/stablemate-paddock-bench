---
type: flow
slug: read-the-help
title: Read the help articles
---
# Read the help articles

Casey's VPN drops again. Casey searches the help, opens an article an agent just published, and
votes it helpful.

- fixture: [Signed in](../fixtures/signed-in.md) login=casey
- fixture: [Published article](../fixtures/published-article.md)
- start: the new article has no vote yet
- steps:
  - [search-knowledge](../http/search-knowledge.md)
  - [get-article](../http/get-article.md)
  - [rate-article](../http/rate-article.md)
- end: the article counts Casey's helpful vote
- verify: json_path(path="$.helpful", equals=1)
- verify: json_path(path="$.unhelpful", equals=0)
