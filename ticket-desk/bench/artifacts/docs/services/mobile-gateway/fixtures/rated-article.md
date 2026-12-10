---
type: fixture
slug: rated-article
title: Article Casey already rated
---
# Article Casey already rated

A help article an agent published a moment ago, on which Casey has already voted helpful from the
phone. The first two steps write and publish it through the knowledge service with the desk's
service token. The last step votes as Casey through the gateway.

- lifetime: scenario
- provides:
  - rated_article_id — the id of the article Casey rated
    - from: [write](#write)
    - read: rated_article_id

## Steps

### write

- kind: seed
- run: "$HOME/.cache/zeta-mobile-gateway-book/bin/grpcurl" -plaintext -H 'authorization: Bearer mobile-gateway-book-service-token' -d '{"title":"Label your charger","body":"Write your name on a sticker and put it on the charger brick.","category":"other","tags":["charger"]}' 127.0.0.1:47056 knowledge.v1.KnowledgeService/CreateArticle | python3 -c 'import json,sys; print(json.dumps({"rated_article_id": json.load(sys.stdin)["id"]}))'

### publish

- kind: seed
- run: "$HOME/.cache/zeta-mobile-gateway-book/bin/grpcurl" -plaintext -H 'authorization: Bearer mobile-gateway-book-service-token' -d "{\"article_id\":\"$rated_article_id\"}" 127.0.0.1:47056 knowledge.v1.KnowledgeService/PublishArticle >&2

### vote

- kind: seed
- run: t=$(curl -fsS http://127.0.0.1:47900/tokens/casey) && curl -fsS -o /dev/null -H "Authorization: Bearer $t" -H 'Content-Type: application/json' -d '{"helpful":true}' "http://127.0.0.1:47080/v1/articles/$rated_article_id:rate"
