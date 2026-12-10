story: none
date: 2026-11-19
elements: SuggestArticles, SearchArticles, ArticleRecord
sources: knowledge/domain/article.go::Suggest, knowledge/domain/article.go::Search, knowledge/domain/article.go::Article.Score

A ticket's title says most about what will help, so each of its words scores ten times what a search scores it: four
in an article's title, three in its tags, one in its body. An article in the ticket's category gains five, and an
article people found helpful gains one per net vote, four at most, so a popular article cannot outrank one that
matches the words. Three suggestions at most, best first. Ties go to the lower id, compared as text: the book reads
that as the order the articles were drafted, which holds while the ids of one play have the same number of digits.
