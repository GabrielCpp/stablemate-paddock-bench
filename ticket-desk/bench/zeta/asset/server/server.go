package server

import (
	"context"
	"time"

	"google.golang.org/grpc"
	"google.golang.org/protobuf/types/known/timestamppb"

	"example.com/zeta/asset/domain"
	"example.com/zeta/asset/service"
	assetv1 "example.com/zeta/gen/go/asset/v1"
	"example.com/zeta/internal/apperr"
)

type Server struct {
	assetv1.UnimplementedAssetServiceServer
	assets *service.Service
}

func New(assets *service.Service) *Server {
	return &Server{assets: assets}
}

func (s *Server) Register(registrar grpc.ServiceRegistrar) {
	assetv1.RegisterAssetServiceServer(registrar, s)
}

var kindNames = map[domain.Kind]assetv1.AssetKind{
	domain.KindLaptop:     assetv1.AssetKind_ASSET_KIND_LAPTOP,
	domain.KindMonitor:    assetv1.AssetKind_ASSET_KIND_MONITOR,
	domain.KindPhone:      assetv1.AssetKind_ASSET_KIND_PHONE,
	domain.KindPeripheral: assetv1.AssetKind_ASSET_KIND_PERIPHERAL,
	domain.KindLicense:    assetv1.AssetKind_ASSET_KIND_LICENSE,
}

var statusNames = map[domain.Status]assetv1.AssetStatus{
	domain.StatusInStock:  assetv1.AssetStatus_ASSET_STATUS_IN_STOCK,
	domain.StatusAssigned: assetv1.AssetStatus_ASSET_STATUS_ASSIGNED,
	domain.StatusInRepair: assetv1.AssetStatus_ASSET_STATUS_IN_REPAIR,
	domain.StatusRetired:  assetv1.AssetStatus_ASSET_STATUS_RETIRED,
}

func kindFromProto(kind assetv1.AssetKind) (domain.Kind, error) {
	if kind == assetv1.AssetKind_ASSET_KIND_UNSPECIFIED {
		return "", nil
	}
	for name, value := range kindNames {
		if value == kind {
			return name, nil
		}
	}
	return "", apperr.Invalid("unknown asset kind")
}

func statusFromProto(status assetv1.AssetStatus) (domain.Status, error) {
	if status == assetv1.AssetStatus_ASSET_STATUS_UNSPECIFIED {
		return "", nil
	}
	for name, value := range statusNames {
		if value == status {
			return name, nil
		}
	}
	return "", apperr.Invalid("unknown asset status")
}

func timePtr(ts *timestamppb.Timestamp) *time.Time {
	if ts == nil {
		return nil
	}
	t := ts.AsTime()
	return &t
}

func stamp(t *time.Time) *timestamppb.Timestamp {
	if t == nil {
		return nil
	}
	return timestamppb.New(*t)
}

func toProto(a domain.Asset) *assetv1.Asset {
	return &assetv1.Asset{
		Id:           a.ID,
		Tag:          a.Tag,
		Kind:         kindNames[a.Kind],
		Model:        a.Model,
		Serial:       a.Serial,
		Status:       statusNames[a.Status],
		HolderId:     a.HolderID,
		Location:     a.Location,
		PurchaseDate: stamp(a.PurchaseDate),
		WarrantyEnd:  stamp(a.WarrantyEnd),
		Notes:        a.Notes,
		CreatedAt:    timestamppb.New(a.CreatedAt),
		UpdatedAt:    timestamppb.New(a.UpdatedAt),
	}
}

func result(a domain.Asset, err error) (*assetv1.Asset, error) {
	if err != nil {
		return nil, err
	}
	return toProto(a), nil
}

func pageToProto(page service.Page, err error) (*assetv1.ListAssetsResponse, error) {
	if err != nil {
		return nil, err
	}
	resp := &assetv1.ListAssetsResponse{NextPageToken: page.NextToken}
	for _, a := range page.Assets {
		resp.Assets = append(resp.Assets, toProto(a))
	}
	return resp, nil
}

func (s *Server) CreateAsset(ctx context.Context, req *assetv1.CreateAssetRequest) (*assetv1.Asset, error) {
	kind, err := kindFromProto(req.GetKind())
	if err != nil {
		return nil, err
	}
	return result(s.assets.Create(ctx, service.CreateInput{
		Tag:          req.GetTag(),
		Kind:         kind,
		Model:        req.GetModel(),
		Serial:       req.GetSerial(),
		Location:     req.GetLocation(),
		PurchaseDate: timePtr(req.GetPurchaseDate()),
		WarrantyEnd:  timePtr(req.GetWarrantyEnd()),
		Notes:        req.GetNotes(),
	}))
}

func (s *Server) UpdateAsset(ctx context.Context, req *assetv1.UpdateAssetRequest) (*assetv1.Asset, error) {
	return result(s.assets.Update(ctx, service.UpdateInput{
		AssetID:     req.GetAssetId(),
		Model:       req.GetModel(),
		Serial:      req.GetSerial(),
		Location:    req.GetLocation(),
		WarrantyEnd: timePtr(req.GetWarrantyEnd()),
		Notes:       req.GetNotes(),
	}))
}

func (s *Server) RetireAsset(ctx context.Context, req *assetv1.RetireAssetRequest) (*assetv1.Asset, error) {
	return result(s.assets.Retire(ctx, req.GetAssetId(), req.GetReason()))
}

func (s *Server) GetAsset(ctx context.Context, req *assetv1.GetAssetRequest) (*assetv1.Asset, error) {
	return result(s.assets.Get(ctx, req.GetAssetId()))
}

func (s *Server) ListAssets(ctx context.Context, req *assetv1.ListAssetsRequest) (*assetv1.ListAssetsResponse, error) {
	kind, err := kindFromProto(req.GetKind())
	if err != nil {
		return nil, err
	}
	status, err := statusFromProto(req.GetStatus())
	if err != nil {
		return nil, err
	}
	return pageToProto(s.assets.List(ctx, service.Filter{Kind: kind, Status: status, HolderID: req.GetHolderId(), Location: req.GetLocation()}, req.GetPageSize(), req.GetPageToken()))
}

func (s *Server) ListMyAssets(ctx context.Context, _ *assetv1.ListMyAssetsRequest) (*assetv1.ListAssetsResponse, error) {
	rows, err := s.assets.Mine(ctx)
	return pageToProto(service.Page{Assets: rows}, err)
}

func (s *Server) SearchAssets(ctx context.Context, req *assetv1.SearchAssetsRequest) (*assetv1.ListAssetsResponse, error) {
	return pageToProto(s.assets.Search(ctx, req.GetQuery(), req.GetPageSize(), req.GetPageToken()))
}

func (s *Server) AssignAsset(ctx context.Context, req *assetv1.AssignAssetRequest) (*assetv1.Asset, error) {
	return result(s.assets.Assign(ctx, req.GetAssetId(), req.GetHolderId()))
}

func (s *Server) UnassignAsset(ctx context.Context, req *assetv1.UnassignAssetRequest) (*assetv1.Asset, error) {
	return result(s.assets.Unassign(ctx, req.GetAssetId()))
}

func (s *Server) MarkInRepair(ctx context.Context, req *assetv1.RepairRequest) (*assetv1.Asset, error) {
	return result(s.assets.MarkInRepair(ctx, req.GetAssetId(), req.GetTicketId()))
}

func (s *Server) MarkRepaired(ctx context.Context, req *assetv1.RepairRequest) (*assetv1.Asset, error) {
	return result(s.assets.MarkRepaired(ctx, req.GetAssetId(), req.GetTicketId()))
}

func (s *Server) ListAssetHistory(ctx context.Context, req *assetv1.ListAssetHistoryRequest) (*assetv1.ListAssetHistoryResponse, error) {
	page, err := s.assets.History(ctx, req.GetAssetId(), req.GetPageSize(), req.GetPageToken())
	if err != nil {
		return nil, err
	}
	resp := &assetv1.ListAssetHistoryResponse{NextPageToken: page.NextToken}
	for _, h := range page.Entries {
		resp.Entries = append(resp.Entries, &assetv1.HistoryEntry{
			Id: h.ID, AssetId: h.AssetID, Field: h.Field, From: h.From, To: h.To,
			ActorId: h.ActorID, TicketId: h.TicketID, At: timestamppb.New(h.At),
		})
	}
	return resp, nil
}
