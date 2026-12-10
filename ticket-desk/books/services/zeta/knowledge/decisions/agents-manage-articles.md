story: none
date: 2026-11-19
elements: CreateArticle, UpdateArticle, PublishArticle, ArchiveArticle, ListArticleTickets, Account
sources: knowledge/service/service.go::Service.staff

Articles are the help desk's own answers. Agents and admins draft, edit, publish and archive them, and only they see
which tickets cite an article. Any agent may edit any article: the author stays the account that drafted it, and the
service keeps no other owner. The check runs before anything else, so a customer is turned away before the service
looks the article up or reads the fields sent.
