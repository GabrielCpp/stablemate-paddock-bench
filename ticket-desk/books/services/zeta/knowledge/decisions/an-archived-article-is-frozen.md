story: none
date: 2026-11-19
elements: UpdateArticle, PublishArticle, ArchiveArticle
sources: knowledge/service/service.go::Service.Update, knowledge/service/service.go::Service.Publish

An archived article is kept as it was retired, so an edit is refused. It is not gone: publishing it again brings it
back to customers, and from there it can be edited. Archiving takes a draft as well as a published article, and
publishing or archiving an article already in that status is refused, so a second click never moves the article to
the top of the list again.
