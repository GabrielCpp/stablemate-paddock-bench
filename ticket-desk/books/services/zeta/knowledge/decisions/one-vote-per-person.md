story: none
date: 2026-11-19
elements: RateArticle, RatingRecord, ArticleRecord
sources: knowledge/store/store.go::Store.Rate, knowledge/service/service.go::Service.Rate

Each person counts once per article, so the helpful and unhelpful counts are people and not clicks. A second vote
from the same account is refused, whatever it says. Only a published article takes votes, from staff as from
customers: a vote is a reader's verdict on what customers can read. A vote changes the counts without saving the
article, so it does not move the article in the newest-first list.
