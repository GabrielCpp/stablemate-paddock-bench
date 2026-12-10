---
type: fixture
slug: published-article
title: Published article
---
# Published article

A help article an agent wrote and published a moment ago, so it is the newest article and nobody
has voted on it. The phone has no route for writing articles, so the steps call the knowledge
service with the desk's service token, the way the agents' app does.

- lifetime: scenario
- provides:
  - article_id — the id of the new article
    - from: [write](#write)
    - read: article_id

## Steps

### write

- kind: seed
- run: "$HOME/.cache/zeta-mobile-gateway-book/bin/grpcurl" -plaintext -H 'authorization: Bearer mobile-gateway-book-service-token' -d '{"title":"Clean the keyboard tray","body":"Lift the tray, wipe it with a dry cloth and let it dry before you plug the keyboard back in.","category":"other","tags":["keyboard","cleaning"]}' 127.0.0.1:47056 knowledge.v1.KnowledgeService/CreateArticle | python3 -c 'import json,sys; print(json.dumps({"article_id": json.load(sys.stdin)["id"]}))'

### publish

- kind: seed
- run: "$HOME/.cache/zeta-mobile-gateway-book/bin/grpcurl" -plaintext -H 'authorization: Bearer mobile-gateway-book-service-token' -d "{\"article_id\":\"$article_id\"}" 127.0.0.1:47056 knowledge.v1.KnowledgeService/PublishArticle >&2

### confirm

- kind: verify
- run: t=$(curl -fsS http://127.0.0.1:47900/tokens/casey) && curl -fsS -o /dev/null -H "Authorization: Bearer $t" "http://127.0.0.1:47080/v1/articles/$article_id"
