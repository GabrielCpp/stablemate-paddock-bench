story: none
date: 2026-11-19
elements: GetArticle, ListArticles, SearchArticles, SuggestArticles, ArticleRecord
sources: knowledge/service/service.go::Service.visible, knowledge/service/service.go::Service.Get, knowledge/domain/article.go::Suggest

A customer reads published articles only. A draft is unfinished and an archived article no longer holds, so for a
customer neither exists: opening one answers that the article is not found, in the same words as an id nobody
issued, and lists, searches and suggestions leave them out. Staff read every article in every status, because they
are the ones who finish drafts and retire articles. Suggestions are made for a ticket being written, by a customer
or an agent alike, so they hold published articles whoever asks.
