package server

import (
	"context"

	"google.golang.org/grpc"
	"google.golang.org/protobuf/types/known/timestamppb"

	"example.com/zeta/attachment/domain"
	"example.com/zeta/attachment/service"
	attachmentv1 "example.com/zeta/gen/go/attachment/v1"
)

type Server struct {
	attachmentv1.UnimplementedAttachmentServiceServer
	attachments *service.Service
}

func New(attachments *service.Service) *Server {
	return &Server{attachments: attachments}
}

func (s *Server) Register(registrar grpc.ServiceRegistrar) {
	attachmentv1.RegisterAttachmentServiceServer(registrar, s)
}

var scanNames = map[domain.ScanStatus]attachmentv1.ScanStatus{
	domain.ScanPending: attachmentv1.ScanStatus_SCAN_STATUS_PENDING,
	domain.ScanClean:   attachmentv1.ScanStatus_SCAN_STATUS_CLEAN,
	domain.ScanBlocked: attachmentv1.ScanStatus_SCAN_STATUS_BLOCKED,
}

func toProto(a domain.Attachment) *attachmentv1.Attachment {
	return &attachmentv1.Attachment{
		Id:          a.ID,
		OwnerKind:   a.OwnerKind,
		OwnerId:     a.OwnerID,
		FileName:    a.FileName,
		ContentType: a.ContentType,
		Size:        a.Size,
		S3Key:       a.S3Key,
		ScanStatus:  scanNames[a.ScanStatus],
		UploaderId:  a.UploaderID,
		Uploaded:    a.Uploaded,
		CreatedAt:   timestamppb.New(a.CreatedAt),
	}
}

func (s *Server) StartUpload(ctx context.Context, req *attachmentv1.StartUploadRequest) (*attachmentv1.StartUploadResponse, error) {
	started, err := s.attachments.StartUpload(ctx, service.StartInput{
		OwnerKind:   req.GetOwnerKind(),
		OwnerID:     req.GetOwnerId(),
		FileName:    req.GetFileName(),
		ContentType: req.GetContentType(),
		Size:        req.GetSize(),
	})
	if err != nil {
		return nil, err
	}
	return &attachmentv1.StartUploadResponse{Attachment: toProto(started.Attachment), UploadUrl: started.UploadURL}, nil
}

func (s *Server) CompleteUpload(ctx context.Context, req *attachmentv1.CompleteUploadRequest) (*attachmentv1.Attachment, error) {
	a, err := s.attachments.CompleteUpload(ctx, req.GetAttachmentId())
	if err != nil {
		return nil, err
	}
	return toProto(a), nil
}

func (s *Server) GetDownloadUrl(ctx context.Context, req *attachmentv1.GetDownloadUrlRequest) (*attachmentv1.GetDownloadUrlResponse, error) {
	d, err := s.attachments.GetDownloadUrl(ctx, req.GetAttachmentId())
	if err != nil {
		return nil, err
	}
	return &attachmentv1.GetDownloadUrlResponse{Url: d.URL, Attachment: toProto(d.Attachment)}, nil
}

func (s *Server) ListAttachments(ctx context.Context, req *attachmentv1.ListAttachmentsRequest) (*attachmentv1.ListAttachmentsResponse, error) {
	rows, err := s.attachments.List(ctx, req.GetOwnerKind(), req.GetOwnerId(), req.GetIds())
	if err != nil {
		return nil, err
	}
	resp := &attachmentv1.ListAttachmentsResponse{}
	for _, a := range rows {
		resp.Attachments = append(resp.Attachments, toProto(a))
	}
	return resp, nil
}

func (s *Server) DeleteAttachment(ctx context.Context, req *attachmentv1.DeleteAttachmentRequest) (*attachmentv1.DeleteAttachmentResponse, error) {
	if err := s.attachments.Delete(ctx, req.GetAttachmentId()); err != nil {
		return nil, err
	}
	return &attachmentv1.DeleteAttachmentResponse{}, nil
}
