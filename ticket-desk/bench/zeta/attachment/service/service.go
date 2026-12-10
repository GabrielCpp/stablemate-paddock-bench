package service

import (
	"context"
	"sort"
	"strings"

	"example.com/zeta/attachment/domain"
	"example.com/zeta/attachment/store"
	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/clock"
	"example.com/zeta/internal/userdir"
)

const peekBytes = 512

type Directory interface {
	Caller(ctx context.Context) (userdir.Caller, error)
}

type Tickets interface {
	Access(ctx context.Context, ticketID string) error
}

type Service struct {
	repo      *store.Store
	objects   *store.Objects
	directory Directory
	tickets   Tickets
	bus       bus.Publisher
	bucket    string
	clock     clock.Clock
}

func New(repo *store.Store, objects *store.Objects, directory Directory, tickets Tickets, publisher bus.Publisher, bucket string, clk clock.Clock) *Service {
	return &Service{repo: repo, objects: objects, directory: directory, tickets: tickets, bus: publisher, bucket: bucket, clock: clk}
}

func (s *Service) canSee(ctx context.Context, caller userdir.Caller, a domain.Attachment) bool {
	if caller.IsStaff() || a.UploaderID == caller.Sub {
		return true
	}
	return a.OwnerKind == domain.OwnerTicket && s.tickets.Access(ctx, a.OwnerID) == nil
}

func (s *Service) load(ctx context.Context, id string) (userdir.Caller, domain.Attachment, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return userdir.Caller{}, domain.Attachment{}, err
	}
	a, err := s.repo.Get(ctx, id)
	if err != nil {
		return userdir.Caller{}, domain.Attachment{}, err
	}
	if !s.canSee(ctx, caller, a) {
		return userdir.Caller{}, domain.Attachment{}, apperr.NotFound("attachment %s not found", id)
	}
	return caller, a, nil
}

type StartInput struct {
	OwnerKind   string
	OwnerID     string
	FileName    string
	ContentType string
	Size        int64
}

type Started struct {
	Attachment domain.Attachment
	UploadURL  string
}

func (s *Service) StartUpload(ctx context.Context, in StartInput) (Started, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return Started{}, err
	}
	if !domain.ValidOwnerKind(in.OwnerKind) {
		return Started{}, apperr.Invalid("owner_kind must be %q or %q", domain.OwnerTicket, domain.OwnerDraft)
	}
	name := domain.CleanFileName(in.FileName)
	if name == "" {
		return Started{}, apperr.Invalid("file_name is required")
	}
	if in.Size <= 0 || in.Size > domain.MaxSize {
		return Started{}, apperr.Invalid("size must be between 1 byte and %d MB", domain.MaxSize>>20)
	}
	contentType := strings.TrimSpace(in.ContentType)
	if contentType == "" {
		contentType = "application/octet-stream"
	}
	ownerID := in.OwnerID
	switch in.OwnerKind {
	case domain.OwnerDraft:
		if ownerID == "" {
			ownerID = caller.Sub
		}
		if ownerID != caller.Sub && !caller.IsStaff() {
			return Started{}, apperr.Forbidden("a draft belongs to the person writing it")
		}
	case domain.OwnerTicket:
		if ownerID == "" {
			return Started{}, apperr.Invalid("owner_id is required")
		}
		if !caller.IsStaff() {
			if err := s.tickets.Access(ctx, ownerID); err != nil {
				return Started{}, err
			}
		}
	}
	id, err := s.repo.NextID(ctx)
	if err != nil {
		return Started{}, err
	}
	now := s.clock.Now()
	a := domain.Attachment{
		ID:          id,
		OwnerKind:   in.OwnerKind,
		OwnerID:     ownerID,
		FileName:    name,
		ContentType: contentType,
		Size:        in.Size,
		S3Key:       domain.ObjectKey(in.OwnerKind, ownerID, id, name),
		ScanStatus:  domain.ScanPending,
		UploaderID:  caller.Sub,
		Version:     1,
		LastActor:   caller.Sub,
		CreatedAt:   now,
		UpdatedAt:   now,
	}
	if err := s.repo.Create(ctx, a); err != nil {
		return Started{}, err
	}
	url, err := s.objects.PresignPut(ctx, a.S3Key)
	if err != nil {
		return Started{}, err
	}
	stored, err := s.repo.Get(ctx, id)
	return Started{Attachment: stored, UploadURL: url}, err
}

func (s *Service) CompleteUpload(ctx context.Context, id string) (domain.Attachment, error) {
	caller, a, err := s.load(ctx, id)
	if err != nil {
		return domain.Attachment{}, err
	}
	if a.UploaderID != caller.Sub && !caller.IsStaff() {
		return domain.Attachment{}, apperr.Forbidden("only the uploader completes an upload")
	}
	size, found, err := s.objects.Size(ctx, a.S3Key)
	if err != nil {
		return domain.Attachment{}, err
	}
	if !found {
		return domain.Attachment{}, apperr.Conflict("no file has been uploaded to the URL yet")
	}
	if err := s.repo.MarkUploaded(ctx, id, size, caller.Sub, s.clock.Now()); err != nil {
		return domain.Attachment{}, err
	}
	var detail bus.S3ObjectCreated
	detail.Bucket.Name = s.bucket
	detail.Object.Key = a.S3Key
	detail.Object.Size = size
	if _, err := s.bus.Publish(ctx, bus.SourceAttachment, bus.DetailObjectCreated, detail); err != nil {
		return domain.Attachment{}, err
	}
	return s.repo.Get(ctx, id)
}

type Download struct {
	URL        string
	Attachment domain.Attachment
}

func (s *Service) GetDownloadUrl(ctx context.Context, id string) (Download, error) {
	_, a, err := s.load(ctx, id)
	if err != nil {
		return Download{}, err
	}
	switch {
	case !a.Uploaded:
		return Download{}, apperr.Conflict("the upload of %s is not complete", id)
	case a.ScanStatus == domain.ScanPending:
		return Download{}, apperr.Conflict("%s is still being scanned", a.FileName)
	case a.ScanStatus == domain.ScanBlocked:
		return Download{}, apperr.Forbidden("%s was blocked by the scan", a.FileName)
	}
	url, err := s.objects.PresignGet(ctx, a.S3Key, a.FileName, a.ContentType)
	if err != nil {
		return Download{}, err
	}
	return Download{URL: url, Attachment: a}, nil
}

func (s *Service) List(ctx context.Context, ownerKind, ownerID string, ids []string) ([]domain.Attachment, error) {
	caller, err := s.directory.Caller(ctx)
	if err != nil {
		return nil, err
	}
	var rows []domain.Attachment
	switch {
	case len(ids) > 0:
		for _, id := range ids {
			a, err := s.repo.Get(ctx, id)
			if apperr.Is(err, apperr.KindNotFound) {
				continue
			}
			if err != nil {
				return nil, err
			}
			if s.canSee(ctx, caller, a) {
				rows = append(rows, a)
			}
		}
	case ownerKind != "" && ownerID != "":
		if !domain.ValidOwnerKind(ownerKind) {
			return nil, apperr.Invalid("unknown owner_kind %q", ownerKind)
		}
		if err := s.ownerAccess(ctx, caller, ownerKind, ownerID); err != nil {
			return nil, err
		}
		rows, err = s.repo.ByOwner(ctx, ownerKind, ownerID)
		if err != nil {
			return nil, err
		}
	default:
		return nil, apperr.Invalid("give an owner or a list of ids")
	}
	sort.Slice(rows, func(i, j int) bool { return rows[i].CreatedAt.Before(rows[j].CreatedAt) })
	return rows, nil
}

func (s *Service) ownerAccess(ctx context.Context, caller userdir.Caller, kind, id string) error {
	if caller.IsStaff() {
		return nil
	}
	if kind == domain.OwnerDraft {
		if id != caller.Sub {
			return apperr.Forbidden("a draft belongs to the person writing it")
		}
		return nil
	}
	return s.tickets.Access(ctx, id)
}

func (s *Service) Delete(ctx context.Context, id string) error {
	caller, a, err := s.load(ctx, id)
	if err != nil {
		return err
	}
	if a.UploaderID != caller.Sub && !caller.IsStaff() {
		return apperr.Forbidden("only the uploader or an agent deletes an attachment")
	}
	if err := s.objects.Delete(ctx, a.S3Key); err != nil {
		return err
	}
	return s.repo.Delete(ctx, id)
}

func (s *Service) Scan(ctx context.Context, actor string, detail bus.S3ObjectCreated) error {
	a, found, err := s.repo.ByKey(ctx, detail.Object.Key)
	if err != nil || !found {
		return err
	}
	if a.ScanStatus != domain.ScanPending {
		return nil
	}
	if _, err := s.objects.Peek(ctx, a.S3Key, peekBytes); err != nil {
		if store.IsMissing(err) {
			return nil
		}
		return err
	}
	_, err = s.repo.MarkScanned(ctx, a.ID, domain.Verdict(a.FileName, a.ContentType), actor, s.clock.Now())
	return err
}
