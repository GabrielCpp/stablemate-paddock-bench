package server

import (
	"context"

	"google.golang.org/grpc"
	"google.golang.org/protobuf/types/known/timestamppb"

	knowledgev1 "example.com/zeta/gen/go/knowledge/v1"
	"example.com/zeta/internal/apperr"
	"example.com/zeta/knowledge/domain"
	"example.com/zeta/knowledge/service"
)

type Server struct {
	knowledgev1.UnimplementedKnowledgeServiceServer
	articles *service.Service
}

func New(articles *service.Service) *Server {
	return &Server{articles: articles}
}

func (s *Server) Register(registrar grpc.ServiceRegistrar) {
	knowledgev1.RegisterKnowledgeServiceServer(registrar, s)
}

var statusNames = map[domain.Status]knowledgev1.ArticleStatus{
	domain.StatusDraft:     knowledgev1.ArticleStatus_ARTICLE_STATUS_DRAFT,
	domain.StatusPublished: knowledgev1.ArticleStatus_ARTICLE_STATUS_PUBLISHED,
	domain.StatusArchived:  knowledgev1.ArticleStatus_ARTICLE_STATUS_ARCHIVED,
}

func statusFromProto(status knowledgev1.ArticleStatus) (domain.Status, error) {
	if status == knowledgev1.ArticleStatus_ARTICLE_STATUS_UNSPECIFIED {
		return "", nil
	}
	for name, value := range statusNames {
		if value == status {
			return name, nil
		}
	}
	return "", apperr.Invalid("unknown article status")
}

func toProto(a domain.Article) *knowledgev1.Article {
	return &knowledgev1.Article{
		Id:            a.ID,
		Title:         a.Title,
		Body:          a.Body,
		Category:      a.Category,
		Tags:          a.Tags,
		Status:        statusNames[a.Status],
		AuthorId:      a.AuthorID,
		Helpful:       int32(a.Helpful),
		Unhelpful:     int32(a.Unhelpful),
		LinkedTickets: int32(a.LinkedTickets),
		CreatedAt:     timestamppb.New(a.CreatedAt),
		UpdatedAt:     timestamppb.New(a.UpdatedAt),
	}
}

func result(a domain.Article, err error) (*knowledgev1.Article, error) {
	if err != nil {
		return nil, err
	}
	return toProto(a), nil
}

func pageToProto(page service.Page, err error) (*knowledgev1.ListArticlesResponse, error) {
	if err != nil {
		return nil, err
	}
	resp := &knowledgev1.ListArticlesResponse{NextPageToken: page.NextToken}
	for _, a := range page.Articles {
		resp.Articles = append(resp.Articles, toProto(a))
	}
	return resp, nil
}

func (s *Server) CreateArticle(ctx context.Context, req *knowledgev1.CreateArticleRequest) (*knowledgev1.Article, error) {
	return result(s.articles.Create(ctx, service.CreateInput{Title: req.GetTitle(), Body: req.GetBody(), Category: req.GetCategory(), Tags: req.GetTags()}))
}

func (s *Server) UpdateArticle(ctx context.Context, req *knowledgev1.UpdateArticleRequest) (*knowledgev1.Article, error) {
	return result(s.articles.Update(ctx, service.UpdateInput{ArticleID: req.GetArticleId(), Title: req.GetTitle(), Body: req.GetBody(), Category: req.GetCategory(), Tags: req.GetTags()}))
}

func (s *Server) PublishArticle(ctx context.Context, req *knowledgev1.ArticleIdRequest) (*knowledgev1.Article, error) {
	return result(s.articles.Publish(ctx, req.GetArticleId()))
}

func (s *Server) ArchiveArticle(ctx context.Context, req *knowledgev1.ArticleIdRequest) (*knowledgev1.Article, error) {
	return result(s.articles.Archive(ctx, req.GetArticleId()))
}

func (s *Server) GetArticle(ctx context.Context, req *knowledgev1.ArticleIdRequest) (*knowledgev1.Article, error) {
	return result(s.articles.Get(ctx, req.GetArticleId()))
}

func (s *Server) ListArticles(ctx context.Context, req *knowledgev1.ListArticlesRequest) (*knowledgev1.ListArticlesResponse, error) {
	status, err := statusFromProto(req.GetStatus())
	if err != nil {
		return nil, err
	}
	return pageToProto(s.articles.List(ctx, service.Filter{Category: req.GetCategory(), Status: status, Tag: req.GetTag()}, req.GetPageSize(), req.GetPageToken()))
}

func (s *Server) SearchArticles(ctx context.Context, req *knowledgev1.SearchArticlesRequest) (*knowledgev1.ListArticlesResponse, error) {
	return pageToProto(s.articles.Search(ctx, req.GetQuery(), req.GetPageSize(), req.GetPageToken()))
}

func (s *Server) SuggestArticles(ctx context.Context, req *knowledgev1.SuggestArticlesRequest) (*knowledgev1.SuggestArticlesResponse, error) {
	rows, err := s.articles.Suggest(ctx, req.GetTitle(), req.GetCategory())
	if err != nil {
		return nil, err
	}
	resp := &knowledgev1.SuggestArticlesResponse{}
	for _, a := range rows {
		resp.Articles = append(resp.Articles, toProto(a))
	}
	return resp, nil
}

func (s *Server) RateArticle(ctx context.Context, req *knowledgev1.RateArticleRequest) (*knowledgev1.Article, error) {
	return result(s.articles.Rate(ctx, req.GetArticleId(), req.GetHelpful()))
}

func (s *Server) ListArticleTickets(ctx context.Context, req *knowledgev1.ListArticleTicketsRequest) (*knowledgev1.ListArticleTicketsResponse, error) {
	ids, err := s.articles.Tickets(ctx, req.GetArticleId())
	if err != nil {
		return nil, err
	}
	return &knowledgev1.ListArticleTicketsResponse{TicketIds: ids}, nil
}
