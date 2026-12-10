package smoke

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"strings"
	"time"

	"google.golang.org/grpc"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"
	"google.golang.org/protobuf/encoding/protojson"
	"google.golang.org/protobuf/proto"

	"github.com/aws/aws-sdk-go-v2/service/sqs"

	attachmentv1 "example.com/zeta/gen/go/attachment/v1"
	auditv1 "example.com/zeta/gen/go/audit/v1"
	knowledgev1 "example.com/zeta/gen/go/knowledge/v1"
	mobilev1 "example.com/zeta/gen/go/mobilegateway/v1"
	notificationsv1 "example.com/zeta/gen/go/notifications/v1"
	slav1 "example.com/zeta/gen/go/sla/v1"
	ticketv1 "example.com/zeta/gen/go/ticket/v1"
	"example.com/zeta/internal/auth"
	"example.com/zeta/internal/awsx"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/grpcx"
	"example.com/zeta/internal/queue"
	"example.com/zeta/internal/seeddata"
)

const (
	waitFor      = 90 * time.Second
	pollInterval = time.Second
	smokeTitle   = "Laptop will not start after the dock update"
	smokeAsset   = "LT-1001"
)

type Runner struct {
	settings config.Settings
	out      io.Writer
	http     *http.Client
	tokens   map[string]string
	conns    []*grpc.ClientConn

	tickets       ticketv1.TicketServiceClient
	attachments   attachmentv1.AttachmentServiceClient
	knowledge     knowledgev1.KnowledgeServiceClient
	sla           slav1.SlaServiceClient
	audit         auditv1.AuditServiceClient
	notifications notificationsv1.NotificationsServiceClient
}

func Run(ctx context.Context, settings config.Settings, out io.Writer) error {
	r := &Runner{settings: settings, out: out, http: &http.Client{Timeout: 15 * time.Second}, tokens: map[string]string{}}
	defer r.close()
	if err := r.connect(); err != nil {
		return err
	}
	return r.run(ctx)
}

func (r *Runner) close() {
	for _, conn := range r.conns {
		_ = conn.Close()
	}
}

func (r *Runner) dial(name string) (*grpc.ClientConn, error) {
	conn, err := grpcx.DialService(r.settings, name)
	if err != nil {
		return nil, fmt.Errorf("dial %s: %w", name, err)
	}
	r.conns = append(r.conns, conn)
	return conn, nil
}

func (r *Runner) connect() error {
	conns := map[string]*grpc.ClientConn{}
	for _, name := range []string{"ticket", "attachment", "knowledge", "sla", "audit", "notifications"} {
		conn, err := r.dial(name)
		if err != nil {
			return err
		}
		conns[name] = conn
	}
	r.tickets = ticketv1.NewTicketServiceClient(conns["ticket"])
	r.attachments = attachmentv1.NewAttachmentServiceClient(conns["attachment"])
	r.knowledge = knowledgev1.NewKnowledgeServiceClient(conns["knowledge"])
	r.sla = slav1.NewSlaServiceClient(conns["sla"])
	r.audit = auditv1.NewAuditServiceClient(conns["audit"])
	r.notifications = notificationsv1.NewNotificationsServiceClient(conns["notifications"])
	return nil
}

func (r *Runner) as(ctx context.Context, login string) context.Context {
	return auth.WithToken(ctx, auth.Token{Raw: r.tokens[login]})
}

func (r *Runner) say(format string, args ...any) {
	fmt.Fprintf(r.out, format+"\n", args...)
}

func (r *Runner) step(name string, fn func() (string, error)) error {
	detail, err := fn()
	if status.Code(err) == codes.FailedPrecondition {
		r.say("retry %s: %v", name, err)
		time.Sleep(time.Second)
		detail, err = fn()
	}
	if err != nil {
		r.say("FAIL %s: %v", name, err)
		return fmt.Errorf("%s: %w", name, err)
	}
	if detail == "" {
		r.say("ok   %s", name)
	} else {
		r.say("ok   %s: %s", name, detail)
	}
	return nil
}

func (r *Runner) eventually(ctx context.Context, what string, check func() (bool, error)) error {
	deadline := time.Now().Add(waitFor)
	for {
		done, err := check()
		if err != nil {
			return err
		}
		if done {
			return nil
		}
		if time.Now().After(deadline) {
			return fmt.Errorf("timed out after %s waiting for %s", waitFor, what)
		}
		select {
		case <-ctx.Done():
			return ctx.Err()
		case <-time.After(pollInterval):
		}
	}
}

func (r *Runner) fetchToken(ctx context.Context, login string) error {
	base := os.Getenv("OIDC_MOCK_URL")
	if base == "" {
		base = "http://localhost:9000"
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, strings.TrimRight(base, "/")+"/tokens/"+login, nil)
	if err != nil {
		return err
	}
	resp, err := r.http.Do(req)
	if err != nil {
		return fmt.Errorf("oidc-mock unreachable")
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("oidc-mock answered %s for %s", resp.Status, login)
	}
	raw, err := io.ReadAll(io.LimitReader(resp.Body, 1<<16))
	if err != nil {
		return err
	}
	token := strings.TrimSpace(string(raw))
	if token == "" {
		return fmt.Errorf("oidc-mock gave an empty token for %s", login)
	}
	r.tokens[login] = token
	return nil
}

func (r *Runner) getJSON(ctx context.Context, url string, headers map[string]string, into any) error {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
	if err != nil {
		return err
	}
	for k, v := range headers {
		req.Header.Set(k, v)
	}
	resp, err := r.http.Do(req)
	if err != nil {
		return errors.New("stub unreachable")
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("stub answered %s", resp.Status)
	}
	return json.NewDecoder(resp.Body).Decode(into)
}

func (r *Runner) upload(ctx context.Context, url string, body []byte) error {
	req, err := http.NewRequestWithContext(ctx, http.MethodPut, url, bytes.NewReader(body))
	if err != nil {
		return err
	}
	resp, err := r.http.Do(req)
	if err != nil {
		return errors.New("object store unreachable")
	}
	defer resp.Body.Close()
	if resp.StatusCode/100 != 2 {
		return fmt.Errorf("object store answered %s", resp.Status)
	}
	return nil
}

type state struct {
	attachmentID string
	ticketID     string
	assetID      string
}

func (r *Runner) run(ctx context.Context) error {
	st := &state{assetID: seeddata.AssetID(smokeAsset)}
	steps := []struct {
		name string
		fn   func(context.Context, *state) (string, error)
	}{
		{"sign in as casey, alex and admin", r.signIn},
		{"casey stores an attachment", r.storeAttachment},
		{"casey sees three suggested articles", r.suggest},
		{"casey creates a ticket with the attachment", r.create},
		{"attachment scan finishes clean", r.scan},
		{"both sla timers run", r.timersRunning},
		{"alex assigns, links an asset, asks the customer", r.agentWorks},
		{"casey comments and the ticket is in progress", r.customerReplies},
		{"mobile-gateway home and detail agree", r.mobileAgrees},
		{"alex resolves", r.resolve},
		{"sla response timer stopped at the first agent action", r.timersStopped},
		{"notifications tap shows the events", r.tap},
		{"messaging stub has texts to casey and none to alex", r.messages},
		{"push stub has pushes for casey's device", r.pushes},
		{"casey's inbox has the entries", r.inbox},
		{"audit shows the chain", r.auditChain},
	}
	for _, s := range steps {
		if err := r.step(s.name, func() (string, error) { return s.fn(ctx, st) }); err != nil {
			return err
		}
	}
	r.say("smoke passed for %s", st.ticketID)
	return nil
}

func (r *Runner) signIn(ctx context.Context, _ *state) (string, error) {
	for _, login := range []string{seeddata.Casey, seeddata.Alex, seeddata.Admin} {
		if err := r.fetchToken(ctx, login); err != nil {
			return "", err
		}
	}
	return "3 tokens fetched", nil
}

func (r *Runner) storeAttachment(ctx context.Context, st *state) (string, error) {
	casey := r.as(ctx, seeddata.Casey)
	body := []byte("dock firmware 1.4 installed, laptop stays black on power\n")
	started, err := r.attachments.StartUpload(casey, &attachmentv1.StartUploadRequest{
		OwnerKind:   "draft",
		FileName:    "boot-log.txt",
		ContentType: "text/plain",
		Size:        int64(len(body)),
	})
	if err != nil {
		return "", err
	}
	if err := r.upload(ctx, started.GetUploadUrl(), body); err != nil {
		return "", err
	}
	done, err := r.attachments.CompleteUpload(casey, &attachmentv1.CompleteUploadRequest{AttachmentId: started.GetAttachment().GetId()})
	if err != nil {
		return "", err
	}
	st.attachmentID = done.GetId()
	return fmt.Sprintf("%s uploaded=%t", done.GetId(), done.GetUploaded()), nil
}

func (r *Runner) suggest(ctx context.Context, _ *state) (string, error) {
	res, err := r.knowledge.SuggestArticles(r.as(ctx, seeddata.Casey), &knowledgev1.SuggestArticlesRequest{Title: smokeTitle, Category: "hardware"})
	if err != nil {
		return "", err
	}
	titles := make([]string, 0, len(res.GetArticles()))
	for _, a := range res.GetArticles() {
		titles = append(titles, a.GetTitle())
	}
	if len(titles) != 3 {
		return "", fmt.Errorf("expected 3 suggestions, saw %d", len(titles))
	}
	return strings.Join(titles, " | "), nil
}

func (r *Runner) create(ctx context.Context, st *state) (string, error) {
	t, err := r.tickets.CreateTicket(r.as(ctx, seeddata.Casey), &ticketv1.CreateTicketRequest{
		Title:         smokeTitle,
		Description:   "The laptop stays black after the dock firmware update. The log is attached.",
		Category:      ticketv1.TicketCategory_TICKET_CATEGORY_HARDWARE,
		Priority:      ticketv1.TicketPriority_TICKET_PRIORITY_NORMAL,
		AttachmentIds: []string{st.attachmentID},
	})
	if err != nil {
		return "", err
	}
	st.ticketID = t.GetId()
	return fmt.Sprintf("%s status=%s attachments=%d", t.GetId(), statusName(t.GetStatus()), len(t.GetAttachmentIds())), nil
}

func (r *Runner) scan(ctx context.Context, st *state) (string, error) {
	var status string
	err := r.eventually(ctx, "the scan verdict", func() (bool, error) {
		res, err := r.attachments.ListAttachments(r.as(ctx, seeddata.Casey), &attachmentv1.ListAttachmentsRequest{Ids: []string{st.attachmentID}})
		if err != nil {
			return false, err
		}
		if len(res.GetAttachments()) != 1 {
			return false, fmt.Errorf("attachment %s not found", st.attachmentID)
		}
		status = res.GetAttachments()[0].GetScanStatus().String()
		return res.GetAttachments()[0].GetScanStatus() != attachmentv1.ScanStatus_SCAN_STATUS_PENDING, nil
	})
	if err != nil {
		return "", err
	}
	if status != attachmentv1.ScanStatus_SCAN_STATUS_CLEAN.String() {
		return "", fmt.Errorf("scan verdict is %s", status)
	}
	return st.attachmentID + " " + status, nil
}

func (r *Runner) timers(ctx context.Context, st *state) (*slav1.TicketSla, error) {
	return r.sla.GetTicketSla(r.as(ctx, seeddata.Alex), &slav1.GetTicketSlaRequest{TicketId: st.ticketID})
}

func (r *Runner) timersRunning(ctx context.Context, st *state) (string, error) {
	var got *slav1.TicketSla
	err := r.eventually(ctx, "the sla timers", func() (bool, error) {
		res, err := r.timers(ctx, st)
		if err != nil {
			return false, nil
		}
		got = res
		return res.GetResponse().GetRunning() && res.GetResolution().GetRunning(), nil
	})
	if err != nil {
		return "", err
	}
	return fmt.Sprintf("response target %dm, resolution target %dm", got.GetResponse().GetTargetMinutes(), got.GetResolution().GetTargetMinutes()), nil
}

func (r *Runner) agentWorks(ctx context.Context, st *state) (string, error) {
	alex := r.as(ctx, seeddata.Alex)
	if _, err := r.tickets.AssignTicket(alex, &ticketv1.AssignTicketRequest{TicketId: st.ticketID, AssigneeId: seeddata.Alex}); err != nil {
		return "", err
	}
	if _, err := r.tickets.LinkAsset(alex, &ticketv1.LinkAssetRequest{TicketId: st.ticketID, AssetId: st.assetID}); err != nil {
		return "", err
	}
	if _, err := r.tickets.TransitionTicket(alex, &ticketv1.TransitionTicketRequest{TicketId: st.ticketID, ToStatus: ticketv1.TicketStatus_TICKET_STATUS_IN_PROGRESS}); err != nil {
		return "", err
	}
	t, err := r.tickets.TransitionTicket(alex, &ticketv1.TransitionTicketRequest{
		TicketId: st.ticketID,
		ToStatus: ticketv1.TicketStatus_TICKET_STATUS_PENDING_CUSTOMER,
		Comment:  "Which dock model is it, and does the screen show anything on boot?",
	})
	if err != nil {
		return "", err
	}
	if t.GetStatus() != ticketv1.TicketStatus_TICKET_STATUS_PENDING_CUSTOMER {
		return "", fmt.Errorf("status is %s", statusName(t.GetStatus()))
	}
	return fmt.Sprintf("assignee=%s assets=%v status=%s", t.GetAssigneeId(), t.GetAssetIds(), statusName(t.GetStatus())), nil
}

func (r *Runner) customerReplies(ctx context.Context, st *state) (string, error) {
	casey := r.as(ctx, seeddata.Casey)
	if _, err := r.tickets.AddComment(casey, &ticketv1.AddCommentRequest{TicketId: st.ticketID, Body: "It is the thin dock, and the screen stays fully black."}); err != nil {
		return "", err
	}
	got, err := r.tickets.GetTicket(casey, &ticketv1.GetTicketRequest{TicketId: st.ticketID})
	if err != nil {
		return "", err
	}
	if got.GetTicket().GetStatus() != ticketv1.TicketStatus_TICKET_STATUS_IN_PROGRESS {
		return "", fmt.Errorf("status is %s", statusName(got.GetTicket().GetStatus()))
	}
	return "status=" + statusName(got.GetTicket().GetStatus()), nil
}

func (r *Runner) gatewayGet(ctx context.Context, login, path string, into proto.Message) error {
	base := os.Getenv("MOBILE_GATEWAY_URL")
	if base == "" {
		base = "http://localhost:8060"
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, strings.TrimRight(base, "/")+path, nil)
	if err != nil {
		return err
	}
	req.Header.Set("Authorization", "Bearer "+r.tokens[login])
	resp, err := r.http.Do(req)
	if err != nil {
		return errors.New("mobile-gateway unreachable")
	}
	defer resp.Body.Close()
	raw, err := io.ReadAll(io.LimitReader(resp.Body, 1<<20))
	if err != nil {
		return err
	}
	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("GET %s answered %s", path, resp.Status)
	}
	return protojson.UnmarshalOptions{DiscardUnknown: true}.Unmarshal(raw, into)
}

func (r *Runner) mobileAgrees(ctx context.Context, st *state) (string, error) {
	home := &mobilev1.GetHomeResponse{}
	if err := r.gatewayGet(ctx, seeddata.Casey, "/v1/home", home); err != nil {
		return "", err
	}
	var listed *mobilev1.TicketSummary
	for _, t := range home.GetOpenTickets() {
		if t.GetId() == st.ticketID {
			listed = t
		}
	}
	if listed == nil {
		return "", fmt.Errorf("home does not list %s", st.ticketID)
	}
	detail := &mobilev1.GetTicketDetailResponse{}
	if err := r.gatewayGet(ctx, seeddata.Casey, "/v1/tickets/"+st.ticketID, detail); err != nil {
		return "", err
	}
	d := detail.GetTicket()
	if d.GetId() != listed.GetId() || d.GetTitle() != listed.GetTitle() || d.GetStatus() != listed.GetStatus() {
		return "", fmt.Errorf("home and detail disagree on %s", st.ticketID)
	}
	return fmt.Sprintf("%s %q status=%s comments=%d attachments=%d", d.GetId(), d.GetTitle(), d.GetStatus(), len(detail.GetComments()), len(detail.GetAttachments())), nil
}

func (r *Runner) resolve(ctx context.Context, st *state) (string, error) {
	t, err := r.tickets.TransitionTicket(r.as(ctx, seeddata.Alex), &ticketv1.TransitionTicketRequest{
		TicketId: st.ticketID,
		ToStatus: ticketv1.TicketStatus_TICKET_STATUS_RESOLVED,
		Comment:  "Dock firmware rolled back, the laptop boots.",
	})
	if err != nil {
		return "", err
	}
	return "status=" + statusName(t.GetStatus()), nil
}

func (r *Runner) timersStopped(ctx context.Context, st *state) (string, error) {
	var got *slav1.TicketSla
	err := r.eventually(ctx, "the timers to stop", func() (bool, error) {
		res, err := r.timers(ctx, st)
		if err != nil {
			return false, err
		}
		got = res
		return res.GetResponse().GetStopped() && res.GetResolution().GetStopped(), nil
	})
	if err != nil {
		return "", err
	}
	if got.GetResponse().GetBreached() || got.GetResolution().GetBreached() {
		return "", errors.New("a timer breached")
	}
	return fmt.Sprintf("response stopped at %s, resolution stopped at %s",
		got.GetResponse().GetStoppedAt().AsTime().Format(time.RFC3339), got.GetResolution().GetStoppedAt().AsTime().Format(time.RFC3339)), nil
}

func (r *Runner) tap(ctx context.Context, st *state) (string, error) {
	url := r.settings.QueueURL("notifications-tap")
	if url == "" {
		return "", errors.New("QUEUE_URL_NOTIFICATIONS_TAP is not set")
	}
	awsCfg, err := awsx.Load(ctx, r.settings)
	if err != nil {
		return "", err
	}
	client := sqs.NewFromConfig(awsCfg)
	seen := map[string]int{}
	err = r.eventually(ctx, "the tap events", func() (bool, error) {
		var buf bytes.Buffer
		if err := queue.Tail(ctx, client, url, &buf, false); err != nil {
			return false, err
		}
		for _, line := range strings.Split(buf.String(), "\n") {
			var env bus.Envelope
			if json.Unmarshal([]byte(line), &env) != nil || !strings.Contains(string(env.Detail), st.ticketID+`"`) {
				continue
			}
			seen[env.DetailType]++
		}
		return seen[bus.DetailTicketChanged] >= 5, nil
	})
	if err != nil {
		return "", err
	}
	return fmt.Sprintf("%s: %d ticket.changed", st.ticketID, seen[bus.DetailTicketChanged]), nil
}

type textMessage struct {
	To   string `json:"to"`
	Body string `json:"body"`
}

func (r *Runner) messages(ctx context.Context, _ *state) (string, error) {
	url := strings.TrimRight(r.settings.MessagingAPIURL, "/") + "/messages"
	casey, alex := seeddata.Phone(seeddata.Casey), seeddata.Phone(seeddata.Alex)
	var toCasey, toAlex int
	err := r.eventually(ctx, "texts to casey", func() (bool, error) {
		var all []textMessage
		if err := r.getJSON(ctx, url, nil, &all); err != nil {
			return false, err
		}
		toCasey, toAlex = 0, 0
		for _, m := range all {
			switch m.To {
			case casey:
				toCasey++
			case alex:
				toAlex++
			}
		}
		return toCasey > 0, nil
	})
	if err != nil {
		return "", err
	}
	if toAlex != 0 {
		return "", fmt.Errorf("alex received %d texts", toAlex)
	}
	return fmt.Sprintf("%d to casey, 0 to alex", toCasey), nil
}

type sentPush struct {
	Token string `json:"token"`
	Title string `json:"title"`
}

func (r *Runner) pushes(ctx context.Context, _ *state) (string, error) {
	url := strings.TrimRight(r.settings.PushAPIURL, "/") + "/sent"
	var count int
	err := r.eventually(ctx, "pushes to casey's device", func() (bool, error) {
		var all []sentPush
		if err := r.getJSON(ctx, url, nil, &all); err != nil {
			return false, err
		}
		count = 0
		for _, p := range all {
			if p.Token == seeddata.CaseyPushToken {
				count++
			}
		}
		return count > 0, nil
	})
	if err != nil {
		return "", err
	}
	return fmt.Sprintf("%d pushes to casey's registered device", count), nil
}

func (r *Runner) inbox(ctx context.Context, st *state) (string, error) {
	var count int
	err := r.eventually(ctx, "casey's inbox entries", func() (bool, error) {
		res, err := r.notifications.ListNotifications(r.as(ctx, seeddata.Casey), &notificationsv1.ListNotificationsRequest{PageSize: 100})
		if err != nil {
			return false, err
		}
		count = 0
		for _, n := range res.GetNotifications() {
			if n.GetTicketId() == st.ticketID {
				count++
			}
		}
		return count > 0, nil
	})
	if err != nil {
		return "", err
	}
	return fmt.Sprintf("%d entries about %s", count, st.ticketID), nil
}

func (r *Runner) auditChain(ctx context.Context, st *state) (string, error) {
	var actions []string
	err := r.eventually(ctx, "the audit chain", func() (bool, error) {
		res, err := r.audit.ListAuditEvents(r.as(ctx, seeddata.Admin), &auditv1.ListAuditEventsRequest{
			ObjectKind: "ticket",
			ObjectId:   st.ticketID,
			PageSize:   100,
		})
		if err != nil {
			return false, err
		}
		actions = actions[:0]
		for _, e := range res.GetEvents() {
			actions = append(actions, e.GetActor()+":"+e.GetAction())
		}
		return len(actions) >= 5, nil
	})
	if err != nil {
		return "", err
	}
	return fmt.Sprintf("%d events, %s", len(actions), strings.Join(actions, " ")), nil
}

func statusName(s ticketv1.TicketStatus) string {
	return strings.ToLower(strings.TrimPrefix(s.String(), "TICKET_STATUS_"))
}
