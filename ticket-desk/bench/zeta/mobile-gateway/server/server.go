package server

import (
	"context"

	"google.golang.org/grpc"

	mobilev1 "example.com/zeta/gen/go/mobilegateway/v1"
	"example.com/zeta/mobile-gateway/service"
)

type Server struct {
	mobilev1.UnimplementedMobileGatewayServiceServer
	gateway *service.Service
}

func New(gateway *service.Service) *Server {
	return &Server{gateway: gateway}
}

func (s *Server) Register(registrar grpc.ServiceRegistrar) {
	mobilev1.RegisterMobileGatewayServiceServer(registrar, s)
}

func (s *Server) GetHome(ctx context.Context, r *mobilev1.GetHomeRequest) (*mobilev1.GetHomeResponse, error) {
	return s.gateway.GetHome(ctx, r)
}

func (s *Server) ListMyTickets(ctx context.Context, r *mobilev1.ListMyTicketsRequest) (*mobilev1.ListMyTicketsResponse, error) {
	return s.gateway.ListMyTickets(ctx, r)
}

func (s *Server) GetTicketDetail(ctx context.Context, r *mobilev1.GetTicketDetailRequest) (*mobilev1.GetTicketDetailResponse, error) {
	return s.gateway.GetTicketDetail(ctx, r)
}

func (s *Server) CreateTicket(ctx context.Context, r *mobilev1.CreateTicketRequest) (*mobilev1.CreateTicketResponse, error) {
	return s.gateway.CreateTicket(ctx, r)
}

func (s *Server) SuggestArticles(ctx context.Context, r *mobilev1.SuggestArticlesRequest) (*mobilev1.SuggestArticlesResponse, error) {
	return s.gateway.SuggestArticles(ctx, r)
}

func (s *Server) AddComment(ctx context.Context, r *mobilev1.AddCommentRequest) (*mobilev1.TicketComment, error) {
	return s.gateway.AddComment(ctx, r)
}

func (s *Server) ReopenTicket(ctx context.Context, r *mobilev1.ReopenTicketRequest) (*mobilev1.TicketSummary, error) {
	return s.gateway.ReopenTicket(ctx, r)
}

func (s *Server) StartAttachmentUpload(ctx context.Context, r *mobilev1.StartAttachmentUploadRequest) (*mobilev1.StartAttachmentUploadResponse, error) {
	return s.gateway.StartAttachmentUpload(ctx, r)
}

func (s *Server) CompleteAttachmentUpload(ctx context.Context, r *mobilev1.CompleteAttachmentUploadRequest) (*mobilev1.AttachmentInfo, error) {
	return s.gateway.CompleteAttachmentUpload(ctx, r)
}

func (s *Server) GetAttachmentUrl(ctx context.Context, r *mobilev1.GetAttachmentUrlRequest) (*mobilev1.GetAttachmentUrlResponse, error) {
	return s.gateway.GetAttachmentUrl(ctx, r)
}

func (s *Server) SearchKnowledge(ctx context.Context, r *mobilev1.SearchKnowledgeRequest) (*mobilev1.SearchKnowledgeResponse, error) {
	return s.gateway.SearchKnowledge(ctx, r)
}

func (s *Server) GetArticle(ctx context.Context, r *mobilev1.GetArticleRequest) (*mobilev1.Article, error) {
	return s.gateway.GetArticle(ctx, r)
}

func (s *Server) RateArticle(ctx context.Context, r *mobilev1.RateArticleRequest) (*mobilev1.Article, error) {
	return s.gateway.RateArticle(ctx, r)
}

func (s *Server) ListMyAssets(ctx context.Context, r *mobilev1.ListMyAssetsRequest) (*mobilev1.ListMyAssetsResponse, error) {
	return s.gateway.ListMyAssets(ctx, r)
}

func (s *Server) GetAsset(ctx context.Context, r *mobilev1.GetAssetRequest) (*mobilev1.AssetCard, error) {
	return s.gateway.GetAsset(ctx, r)
}

func (s *Server) ReportAssetProblem(ctx context.Context, r *mobilev1.ReportAssetProblemRequest) (*mobilev1.TicketSummary, error) {
	return s.gateway.ReportAssetProblem(ctx, r)
}

func (s *Server) ListNotifications(ctx context.Context, r *mobilev1.ListNotificationsRequest) (*mobilev1.ListNotificationsResponse, error) {
	return s.gateway.ListNotifications(ctx, r)
}

func (s *Server) MarkRead(ctx context.Context, r *mobilev1.MarkReadRequest) (*mobilev1.MarkReadResponse, error) {
	return s.gateway.MarkRead(ctx, r)
}

func (s *Server) MarkAllRead(ctx context.Context, r *mobilev1.MarkAllReadRequest) (*mobilev1.MarkReadResponse, error) {
	return s.gateway.MarkAllRead(ctx, r)
}

func (s *Server) RegisterDevice(ctx context.Context, r *mobilev1.RegisterDeviceRequest) (*mobilev1.RegisterDeviceResponse, error) {
	return s.gateway.RegisterDevice(ctx, r)
}

func (s *Server) GetPreferences(ctx context.Context, r *mobilev1.GetPreferencesRequest) (*mobilev1.Settings, error) {
	return s.gateway.GetPreferences(ctx, r)
}

func (s *Server) SetPreferences(ctx context.Context, r *mobilev1.SetPreferencesRequest) (*mobilev1.Settings, error) {
	return s.gateway.SetPreferences(ctx, r)
}
