story: none
date: 2026-11-19
elements: Topic, ListArticles, SearchArticles, SuggestArticles
sources: knowledge/domain/article.go::Tokens, knowledge/domain/article.go::Article.HasTag

Every list, search and suggestion runs over the whole catalogue, which the seed, people and earlier plays keep
filling. So the book tags its articles with a topic and asks by that topic. The run mints each topic as the word, a
dash and eight hex characters, again for every cell, and the book's topics are two letters long. The service drops a
word under three letters, so it searches for the hex part alone, which no article outside the cell carries. A cell's
search and suggestions then hold its own articles first, and its lists hold nothing else, so the model can say what
each answer holds, page tokens included.
