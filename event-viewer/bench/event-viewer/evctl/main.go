package main

import (
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"net/http"
	"os"
	"strings"
	"time"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/service/eventbridge"
	"github.com/aws/aws-sdk-go-v2/service/eventbridge/types"
)

const (
	source     = "com.example.orders"
	detailType = "OrderPlaced"
	defaultBus = "company-bus"
)

type event struct {
	ID     string          `json:"id"`
	Type   string          `json:"type"`
	Source string          `json:"source"`
	Detail json.RawMessage `json:"detail,omitempty"`
}

func main() {
	if len(os.Args) < 2 {
		fail(2, "usage: evctl list [--type TYPE] | evctl send --order ID | evctl new-key")
	}
	switch os.Args[1] {
	case "list":
		list(os.Args[2:])
	case "send":
		send(os.Args[2:])
	case "new-key":
		newKey(os.Args[2:])
	default:
		fail(2, "unknown command "+os.Args[1]+": evctl knows list, send and new-key")
	}
}

func list(args []string) {
	flags := flag.NewFlagSet("list", flag.ContinueOnError)
	flags.SetOutput(io.Discard)
	only := flags.String("type", "", "print only the events of this type")
	if err := flags.Parse(args); err != nil {
		fail(2, "usage: evctl list [--type TYPE]")
	}
	base := strings.TrimRight(os.Getenv("EVCTL_API_URL"), "/")
	if base == "" {
		fail(2, "EVCTL_API_URL is not set: give it the events API address")
	}
	request, err := http.NewRequest(http.MethodGet, base+"/api/events", nil)
	if err != nil {
		fail(1, err.Error())
	}
	request.Header.Set("Authorization", "Bearer "+os.Getenv("EVCTL_TOKEN"))
	client := http.Client{Timeout: 10 * time.Second}
	reply, err := client.Do(request)
	if err != nil {
		fail(1, "the events API did not answer: "+err.Error())
	}
	defer reply.Body.Close()
	body, _ := io.ReadAll(reply.Body)
	if reply.StatusCode != http.StatusOK {
		fail(1, fmt.Sprintf("the events API answered %d: %s", reply.StatusCode, strings.TrimSpace(string(body))))
	}
	var listing struct {
		Events []event `json:"events"`
	}
	if err := json.Unmarshal(body, &listing); err != nil {
		fail(1, "the events API answered something that is not a list of events: "+err.Error())
	}
	for _, e := range listing.Events {
		if *only != "" && e.Type != *only {
			continue
		}
		fmt.Printf("%s %s %s\n", e.ID, e.Type, e.Source)
	}
}

func send(args []string) {
	flags := flag.NewFlagSet("send", flag.ContinueOnError)
	flags.SetOutput(io.Discard)
	order := flags.String("order", "", "the id of the order placed")
	given := false
	err := flags.Parse(args)
	flags.Visit(func(f *flag.Flag) { given = given || f.Name == "order" })
	if err != nil || !given {
		fail(2, "usage: evctl send --order ID")
	}
	bus := os.Getenv("EVCTL_BUS")
	if bus == "" {
		bus = defaultBus
	}
	ctx := context.Background()
	cfg, err := config.LoadDefaultConfig(ctx)
	if err != nil {
		fail(1, err.Error())
	}
	detail, _ := json.Marshal(map[string]string{"orderId": *order})
	put, err := eventbridge.NewFromConfig(cfg).PutEvents(ctx, &eventbridge.PutEventsInput{Entries: []types.PutEventsRequestEntry{{
		EventBusName: aws.String(bus), Source: aws.String(source), DetailType: aws.String(detailType), Detail: aws.String(string(detail)),
	}}})
	if err != nil {
		fail(1, "the bus refused the event: "+err.Error())
	}
	if put.FailedEntryCount > 0 || len(put.Entries) == 0 || put.Entries[0].EventId == nil {
		fail(1, "the bus refused the event")
	}
	fmt.Printf("sent %s on %s: %s\n", detailType, bus, *put.Entries[0].EventId)
}

func fail(code int, message string) {
	fmt.Fprintln(os.Stderr, message)
	os.Exit(code)
}
