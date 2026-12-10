story: none
date: 2026-11-19
elements: ListUsers
sources: internal/pagination/pagination.go::Page, internal/pagination/pagination.go::Offset, user/service/service.go::sortByName

`ListUsers` sorts the profiles by name, ignoring case, and gives 25 to a page unless the caller asks for up to 100. Each
page but the last carries the token of the next, and a token is the offset of the page it opens. A token the service
did not make is refused. A token past the end opens an empty page with no token. The six seeded people fill three
pages of two, and the journey follows the tokens to the empty page after them.
