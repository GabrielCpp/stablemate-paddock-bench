"""The rules every entry of an article list holds, whoever wrote the article."""

from ostler.book.entries import has, no_repeat

HAS_ID = has("id")
ONCE = no_repeat("id")
ARTICLES = (HAS_ID, ONCE)
