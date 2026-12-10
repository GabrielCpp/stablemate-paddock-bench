package seeddata

import (
	"strconv"
	"time"
)

type User struct {
	Sub    string
	Email  string
	Name   string
	Phone  string
	Role   string
	TeamID string
}

type Team struct {
	ID      string
	Name    string
	LeadSub string
	Members []string
}

type Policy struct {
	Category          string
	Priority          string
	FirstResponseMins int
	ResolutionMins    int
}

type Asset struct {
	Tag      string
	Kind     string
	Model    string
	Serial   string
	Status   string
	Holder   string
	Location string
	Notes    string
	Bought   time.Duration
	Warranty time.Duration
}

type Article struct {
	Title    string
	Body     string
	Category string
	Tags     []string
	Status   string
	Author   string
	Helpful  int
	Unhelp   int
}

type Ticket struct {
	Title       string
	Description string
	Category    string
	Priority    string
	Status      string
	Customer    string
	Assignee    string
	Team        string
	Tags        []string
	Assets      []string
	Age         time.Duration
	Comments    []Comment
	Attachments []string
	Watchers    []string
}

type Comment struct {
	Author   string
	Body     string
	Internal bool
	Age      time.Duration
}

type StoredAttachment struct {
	Ticket      int
	FileName    string
	ContentType string
	Content     string
	Uploader    string
	Scan        string
}

const (
	Casey  = "casey"
	Dana   = "dana"
	Alex   = "alex"
	Blair  = "blair"
	Morgan = "morgan"
	Admin  = "admin"

	CaseyPushToken = "device-token-casey-1"

	TeamWorkplace = "workplace"
	TeamNetwork   = "network"
)

func Users() []User {
	return []User{
		{Casey, "casey@example.com", "Casey Customer", "+15550100001", "customer", ""},
		{Dana, "dana@example.com", "Dana Customer", "+15550100002", "customer", ""},
		{Alex, "alex@example.com", "Alex Agent", "+15550100003", "agent", TeamWorkplace},
		{Blair, "blair@example.com", "Blair Agent", "+15550100004", "agent", TeamNetwork},
		{Morgan, "morgan@example.com", "Morgan Lead", "+15550100005", "agent", TeamWorkplace},
		{Admin, "admin@example.com", "Ada Admin", "+15550100006", "admin", ""},
	}
}

func Phone(sub string) string {
	for _, u := range Users() {
		if u.Sub == sub {
			return u.Phone
		}
	}
	return ""
}

func Teams() []Team {
	return []Team{
		{TeamWorkplace, "Workplace", Morgan, []string{Alex, Morgan}},
		{TeamNetwork, "Network", Blair, []string{Blair}},
	}
}

func Policies() []Policy {
	return []Policy{
		{"hardware", "normal", 120, 960},
		{"software", "normal", 120, 960},
		{"access", "high", 30, 240},
		{"network", "critical", 15, 120},
		{"other", "low", 480, 2400},
	}
}

func Assets() []Asset {
	h := 24 * time.Hour
	return []Asset{
		{"LT-1001", "laptop", "ThinkBook 14", "SN-LT-1001", "assigned", Casey, "Paris HQ, desk 4B", "", 400 * h, -700 * h},
		{"LT-1002", "laptop", "ThinkBook 14", "SN-LT-1002", "assigned", Dana, "Paris HQ, desk 7A", "", 380 * h, -720 * h},
		{"LT-1003", "laptop", "ThinkPad X1", "SN-LT-1003", "assigned", Alex, "Paris HQ, IT room", "", 300 * h, -800 * h},
		{"LT-1004", "laptop", "ThinkPad X1", "SN-LT-1004", "in_stock", "", "Paris HQ, storage", "", 90 * h, -1000 * h},
		{"LT-1005", "laptop", "ThinkBook 14", "SN-LT-1005", "in_repair", Casey, "Paris HQ, repair bench", "Battery swap", 500 * h, -600 * h},
		{"MN-2001", "monitor", "UltraSharp 27", "SN-MN-2001", "assigned", Casey, "Paris HQ, desk 4B", "", 400 * h, -700 * h},
		{"MN-2002", "monitor", "UltraSharp 27", "SN-MN-2002", "in_stock", "", "Paris HQ, storage", "", 120 * h, -900 * h},
		{"PH-3001", "phone", "Pixel 9", "SN-PH-3001", "assigned", Dana, "Mobile", "", 200 * h, -850 * h},
		{"PH-3002", "phone", "Pixel 9", "SN-PH-3002", "retired", "", "Paris HQ, storage", "Cracked screen", 900 * h, -100 * h},
		{"PR-4001", "peripheral", "Dock USB-C", "SN-PR-4001", "assigned", Casey, "Paris HQ, desk 4B", "", 400 * h, -700 * h},
		{"PR-4002", "peripheral", "Keyboard K400", "SN-PR-4002", "in_stock", "", "Paris HQ, storage", "", 60 * h, -1100 * h},
		{"LC-5001", "license", "Office suite seat", "SN-LC-5001", "assigned", Dana, "Cloud", "Renews yearly", 100 * h, -265 * h},
	}
}

func Articles() []Article {
	return []Article{
		{"Reset your password", "Open the sign-in page, choose Forgot password and follow the link sent to your email. The link expires after an hour.", "access", []string{"password", "sign-in", "account"}, "published", Alex, 12, 1},
		{"Connect to the VPN from home", "Install the VPN client, sign in with your company account and pick the nearest gateway. If the client drops every hour, update it to the latest release.", "network", []string{"vpn", "remote", "network"}, "published", Blair, 20, 2},
		{"My laptop will not start", "Hold the power button for ten seconds, unplug the dock and try again. If the screen stays black, open a hardware ticket with the asset tag from the sticker.", "hardware", []string{"laptop", "boot", "power"}, "published", Alex, 9, 3},
		{"Second monitor is not detected", "Check the dock cable, press the source button on the monitor and reseat the USB-C connector. Update the dock firmware if the problem remains.", "hardware", []string{"monitor", "dock", "display"}, "published", Alex, 7, 0},
		{"Email client crashes on attachments", "Clear the cache folder, disable add-ins and reopen the client. Large attachments open better from the web mail.", "software", []string{"email", "crash", "attachment"}, "published", Morgan, 5, 1},
		{"Request access to a shared folder", "Ask the folder owner to approve the request in the portal, then open a ticket in the access category with the folder path.", "access", []string{"access", "share", "folder"}, "published", Morgan, 4, 0},
		{"Wi-Fi keeps disconnecting", "Forget the network, restart the adapter and reconnect with your company account. Report the room and the time if it happens again.", "network", []string{"wifi", "network", "disconnect"}, "draft", Blair, 0, 0},
		{"Old VPN client setup", "The previous VPN client is retired. Use the current client described in the VPN article.", "network", []string{"vpn", "legacy"}, "archived", Blair, 2, 6},
	}
}

func Tickets() []Ticket {
	h := time.Hour
	d := 24 * time.Hour
	return []Ticket{
		{Title: "Laptop will not boot", Description: "Black screen after the latest update.", Category: "hardware", Priority: "high", Status: "open", Customer: Casey, Age: 30 * h, Assets: []string{"LT-1001"}},
		{Title: "Request access to the finance share", Description: "Needed for quarter close.", Category: "access", Priority: "normal", Status: "open", Customer: Dana, Age: 20 * h},
		{Title: "VPN drops every hour", Description: "The client disconnects and I must sign in again.", Category: "network", Priority: "critical", Status: "triaged", Customer: Casey, Assignee: Blair, Team: TeamNetwork, Age: 26 * h, Tags: []string{"vpn"},
			Comments: []Comment{{Alex, "Checking the gateway logs.", true, 20 * h}}},
		{Title: "Email client keeps crashing", Description: "Crashes when opening attachments.", Category: "software", Priority: "normal", Status: "in_progress", Customer: Dana, Assignee: Alex, Team: TeamWorkplace, Age: 18 * h, Tags: []string{"email"},
			Comments: []Comment{{Alex, "I am reproducing this on a test profile.", false, 15 * h}, {Alex, "Customer uses an older add-in.", true, 14 * h}}, Watchers: []string{Morgan}},
		{Title: "Second monitor not detected", Description: "The second screen stays dark after the dock update.", Category: "hardware", Priority: "normal", Status: "pending_customer", Customer: Casey, Assignee: Alex, Team: TeamWorkplace, Age: 12 * h, Assets: []string{"MN-2001", "PR-4001"},
			Comments: []Comment{{Alex, "Which dock model do you have?", false, 10 * h}}},
		{Title: "Battery drains in two hours", Description: "The laptop battery no longer holds a charge.", Category: "hardware", Priority: "normal", Status: "in_progress", Customer: Casey, Assignee: Alex, Team: TeamWorkplace, Age: 3 * d, Assets: []string{"LT-1005"},
			Comments: []Comment{{Alex, "Sending the laptop to the repair bench.", false, 2 * d}}},
		{Title: "Cannot print to the floor printer", Description: "The queue shows an error for every job.", Category: "software", Priority: "low", Status: "resolved", Customer: Dana, Assignee: Morgan, Team: TeamWorkplace, Age: 2 * d,
			Comments: []Comment{{Morgan, "Reinstalled the driver. Please confirm it prints.", false, 40 * h}}},
		{Title: "Replace worn keyboard", Description: "Several keys no longer register.", Category: "hardware", Priority: "low", Status: "closed", Customer: Dana, Assignee: Alex, Team: TeamWorkplace, Age: 6 * d, Assets: []string{"PR-4002"},
			Comments: []Comment{{Alex, "Delivered to desk 7A.", false, 5 * d}}},
		{Title: "Order a second monitor", Description: "I would like a second monitor for my desk.", Category: "other", Priority: "low", Status: "cancelled", Customer: Dana, Assignee: Alex, Team: TeamWorkplace, Age: 8 * d,
			Comments: []Comment{{Alex, "Cancelled: the request went through procurement.", true, 7 * d}}},
		{Title: "Wi-Fi unstable in meeting room 3", Description: "Calls drop several times a day.", Category: "network", Priority: "high", Status: "in_progress", Customer: Casey, Assignee: Blair, Team: TeamNetwork, Age: 2 * d, Tags: []string{"wifi"},
			Comments: []Comment{{Blair, "Access point firmware is outdated.", false, d}}},
		{Title: "Locked out of the HR portal", Description: "My account is locked after a password change.", Category: "access", Priority: "high", Status: "triaged", Customer: Dana, Assignee: Morgan, Team: TeamWorkplace, Age: 5 * h},
		{Title: "Install a PDF editor", Description: "I need a PDF editor for contracts.", Category: "software", Priority: "normal", Status: "pending_customer", Customer: Casey, Assignee: Morgan, Team: TeamWorkplace, Age: 4 * d,
			Comments: []Comment{{Morgan, "Please confirm your manager approved the licence.", false, 3 * d}}},
		{Title: "Phone cannot join the guest network", Description: "The guest network rejects my phone.", Category: "network", Priority: "normal", Status: "resolved", Customer: Casey, Assignee: Blair, Team: TeamNetwork, Age: 3 * d, Assets: []string{"PH-3001"},
			Comments: []Comment{{Blair, "Re-registered the device on the guest network.", false, 2 * d}}},
		{Title: "Webcam is blurry", Description: "Video calls look out of focus.", Category: "hardware", Priority: "low", Status: "open", Customer: Dana, Age: 2 * h},
	}
}

func BreachedTicketIndex() int {
	return 2
}

func StoredAttachments() []StoredAttachment {
	return []StoredAttachment{
		{Ticket: 1, FileName: "screen.png", ContentType: "image/png", Content: "png bytes", Uploader: Casey, Scan: "clean"},
		{Ticket: 4, FileName: "crash.log", ContentType: "text/plain", Content: "crash log", Uploader: Dana, Scan: "clean"},
		{Ticket: 5, FileName: "setup.exe", ContentType: "application/x-msdownload", Content: "MZ", Uploader: Casey, Scan: "blocked"},
	}
}

func AttachmentID(index int) string {
	return "AT-" + strconv.Itoa(index+1)
}

func AttachmentIDsFor(ticket int) []string {
	var ids []string
	for i, a := range StoredAttachments() {
		if a.Ticket == ticket {
			ids = append(ids, AttachmentID(i))
		}
	}
	return ids
}

func AssetID(tag string) string {
	for i, a := range Assets() {
		if a.Tag == tag {
			return "AS-" + strconv.Itoa(i+1)
		}
	}
	return ""
}

func TicketID(index int) string {
	return "TD-" + strconv.Itoa(index+1)
}

func TeamOf(sub string) string {
	for _, u := range Users() {
		if u.Sub == sub {
			return u.TeamID
		}
	}
	return ""
}
