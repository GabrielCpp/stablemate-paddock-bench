package domain

import (
	"sort"
	"strings"
	"time"
	"unicode"

	"example.com/zeta/internal/store"
)

type Status string

const (
	StatusDraft     Status = "draft"
	StatusPublished Status = "published"
	StatusArchived  Status = "archived"
)

const (
	MetaSK       = "META"
	RatingPrefix = "RATING#"
	TicketPrefix = "TICKET#"
	maxSuggested = 3
)

var categories = []string{"hardware", "software", "access", "network", "other"}

func ValidCategory(category string) bool {
	for _, c := range categories {
		if c == category {
			return true
		}
	}
	return false
}

func ValidStatus(status Status) bool {
	return status == StatusDraft || status == StatusPublished || status == StatusArchived
}

func ArticlePK(id string) string {
	return "ARTICLE#" + id
}

type Article struct {
	PK         string `dynamodbav:"pk"`
	SK         string `dynamodbav:"sk"`
	StatusPK   string `dynamodbav:"status_pk"`
	StatusSK   string `dynamodbav:"status_sk"`
	CategoryPK string `dynamodbav:"category_pk"`
	CategorySK string `dynamodbav:"category_sk"`

	ID            string    `dynamodbav:"id"`
	Title         string    `dynamodbav:"title"`
	Body          string    `dynamodbav:"body"`
	Category      string    `dynamodbav:"category"`
	Tags          []string  `dynamodbav:"tags,omitempty"`
	Status        Status    `dynamodbav:"status"`
	AuthorID      string    `dynamodbav:"author_id"`
	Helpful       int       `dynamodbav:"helpful"`
	Unhelpful     int       `dynamodbav:"unhelpful"`
	LinkedTickets int       `dynamodbav:"linked_tickets"`
	Version       int64     `dynamodbav:"version"`
	LastActor     string    `dynamodbav:"last_actor"`
	CreatedAt     time.Time `dynamodbav:"created_at"`
	UpdatedAt     time.Time `dynamodbav:"updated_at"`
}

func (a *Article) Reindex() {
	a.PK = ArticlePK(a.ID)
	a.SK = MetaSK
	updated := store.TimeKey(a.UpdatedAt)
	a.StatusPK, a.StatusSK = "STATUS#"+string(a.Status), updated
	a.CategoryPK, a.CategorySK = "CATEGORY#"+a.Category, updated
}

func (a Article) HasTag(tag string) bool {
	for _, t := range a.Tags {
		if strings.EqualFold(t, tag) {
			return true
		}
	}
	return false
}

type Rating struct {
	PK        string    `dynamodbav:"pk"`
	SK        string    `dynamodbav:"sk"`
	ArticleID string    `dynamodbav:"article_id"`
	Sub       string    `dynamodbav:"sub"`
	Helpful   bool      `dynamodbav:"helpful"`
	LastActor string    `dynamodbav:"last_actor"`
	CreatedAt time.Time `dynamodbav:"created_at"`
}

func NewRating(articleID, sub string, helpful bool, at time.Time) Rating {
	return Rating{PK: ArticlePK(articleID), SK: RatingPrefix + sub, ArticleID: articleID, Sub: sub, Helpful: helpful, LastActor: sub, CreatedAt: at}
}

type TicketLink struct {
	PK        string    `dynamodbav:"pk"`
	SK        string    `dynamodbav:"sk"`
	ArticleID string    `dynamodbav:"article_id"`
	TicketID  string    `dynamodbav:"ticket_id"`
	LastActor string    `dynamodbav:"last_actor"`
	CreatedAt time.Time `dynamodbav:"created_at"`
}

func NewTicketLink(articleID, ticketID string, at time.Time) TicketLink {
	return TicketLink{PK: ArticlePK(articleID), SK: TicketPrefix + ticketID, ArticleID: articleID, TicketID: ticketID, LastActor: "svc:knowledge", CreatedAt: at}
}

var stopWords = map[string]bool{
	"the": true, "and": true, "for": true, "with": true, "not": true, "can": true, "cannot": true,
	"my": true, "is": true, "to": true, "of": true, "in": true, "on": true, "a": true, "an": true,
	"it": true, "does": true, "doesn": true, "all": true, "has": true, "have": true, "are": true,
}

func Tokens(text string) []string {
	fields := strings.FieldsFunc(strings.ToLower(text), func(r rune) bool {
		return !unicode.IsLetter(r) && !unicode.IsDigit(r)
	})
	seen := map[string]bool{}
	var out []string
	for _, f := range fields {
		if len(f) < 3 || stopWords[f] || seen[f] {
			continue
		}
		seen[f] = true
		out = append(out, f)
	}
	return out
}

func (a Article) Score(tokens []string) int {
	title := strings.ToLower(a.Title)
	body := strings.ToLower(a.Body)
	tags := strings.ToLower(strings.Join(a.Tags, " "))
	score := 0
	for _, t := range tokens {
		if strings.Contains(title, t) {
			score += 4
		}
		if strings.Contains(tags, t) {
			score += 3
		}
		if strings.Contains(body, t) {
			score++
		}
	}
	return score
}

func Search(articles []Article, query string) []Article {
	tokens := Tokens(query)
	if len(tokens) == 0 {
		return nil
	}
	type ranked struct {
		article Article
		score   int
	}
	var hits []ranked
	for _, a := range articles {
		if s := a.Score(tokens); s > 0 {
			hits = append(hits, ranked{a, s})
		}
	}
	sort.SliceStable(hits, func(i, j int) bool {
		if hits[i].score != hits[j].score {
			return hits[i].score > hits[j].score
		}
		return hits[i].article.ID < hits[j].article.ID
	})
	out := make([]Article, len(hits))
	for i, h := range hits {
		out[i] = h.article
	}
	return out
}

func Suggest(articles []Article, title, category string) []Article {
	tokens := Tokens(title)
	type ranked struct {
		article Article
		score   int
	}
	hits := make([]ranked, 0, len(articles))
	for _, a := range articles {
		if a.Status != StatusPublished {
			continue
		}
		score := a.Score(tokens) * 10
		if category != "" && a.Category == category {
			score += 5
		}
		score += min(a.Helpful-a.Unhelpful, 4)
		hits = append(hits, ranked{a, score})
	}
	sort.SliceStable(hits, func(i, j int) bool {
		if hits[i].score != hits[j].score {
			return hits[i].score > hits[j].score
		}
		return hits[i].article.ID < hits[j].article.ID
	})
	var out []Article
	for i := 0; i < len(hits) && i < maxSuggested; i++ {
		out = append(out, hits[i].article)
	}
	return out
}
