package config

import (
	"fmt"
	"os"
	"strings"
	"time"

	_ "time/tzdata"
)

type Settings struct {
	AWSEndpointURL string
	AWSRegion      string

	S3BucketAttachments string
	S3PublicEndpoint    string
	EventBusName        string

	OIDCIssuer   string
	OIDCAudience string
	OIDCJWKSURL  string
	ServiceToken Secret

	MessagingAPIURL   string
	MessagingAPIToken Secret
	PushAPIURL        string
	PushAPIKey        Secret

	GRPCAddr   string
	HTTPAddr   string
	HealthAddr string

	CompanyTZ        string
	SLABusinessHours string

	AutocloseAfter     time.Duration
	AutocloseInterval  time.Duration
	ReopenWindow       time.Duration
	StreamPollInterval time.Duration
	ClockInterval      time.Duration

	LogLevel string
}

var servicePorts = map[string]string{
	"ticket":         "50051",
	"user":           "50052",
	"notifications":  "50053",
	"asset":          "50054",
	"sla":            "50055",
	"knowledge":      "50056",
	"attachment":     "50057",
	"audit":          "50058",
	"reporting":      "50059",
	"mobile-gateway": "50060",
}

func Load() (Settings, error) {
	s := Settings{
		AWSEndpointURL: os.Getenv("AWS_ENDPOINT_URL"),
		AWSRegion:      getenv("AWS_REGION", "us-east-1"),

		S3BucketAttachments: getenv("S3_BUCKET_ATTACHMENTS", "attachments"),
		S3PublicEndpoint:    os.Getenv("S3_PUBLIC_ENDPOINT"),
		EventBusName:        getenv("EVENT_BUS_NAME", "ticket-desk"),

		OIDCIssuer:   os.Getenv("OIDC_ISSUER"),
		OIDCAudience: os.Getenv("OIDC_AUDIENCE"),
		OIDCJWKSURL:  os.Getenv("OIDC_JWKS_URL"),
		ServiceToken: Secret(os.Getenv("SERVICE_TOKEN")),

		MessagingAPIURL:   os.Getenv("MESSAGING_API_URL"),
		MessagingAPIToken: Secret(os.Getenv("MESSAGING_API_TOKEN")),
		PushAPIURL:        os.Getenv("PUSH_API_URL"),
		PushAPIKey:        Secret(os.Getenv("PUSH_API_KEY")),

		GRPCAddr:   os.Getenv("GRPC_ADDR"),
		HTTPAddr:   os.Getenv("HTTP_ADDR"),
		HealthAddr: getenv("HEALTH_ADDR", ":8081"),

		CompanyTZ:        getenv("COMPANY_TZ", "Europe/Paris"),
		SLABusinessHours: getenv("SLA_BUSINESS_HOURS", "08:00-18:00"),

		LogLevel: getenv("LOG_LEVEL", "info"),
	}
	var err error
	if s.AutocloseAfter, err = getDuration("TICKET_AUTOCLOSE_AFTER", 72*time.Hour); err != nil {
		return Settings{}, err
	}
	if s.AutocloseInterval, err = getDuration("TICKET_AUTOCLOSE_INTERVAL", time.Minute); err != nil {
		return Settings{}, err
	}
	if s.ReopenWindow, err = getDuration("TICKET_REOPEN_WINDOW", 7*24*time.Hour); err != nil {
		return Settings{}, err
	}
	if s.StreamPollInterval, err = getDuration("STREAM_POLL_INTERVAL", time.Second); err != nil {
		return Settings{}, err
	}
	if s.ClockInterval, err = getDuration("CLOCK_INTERVAL", time.Minute); err != nil {
		return Settings{}, err
	}
	return s, nil
}

func (s Settings) Table(name string) string {
	return getenv("DYNAMO_TABLE_"+envName(name), name)
}

func (s Settings) QueueURL(consumer string) string {
	return os.Getenv("QUEUE_URL_" + envName(consumer))
}

func (s Settings) ServiceAddr(name string) string {
	return getenv(envName(name)+"_API_ADDR", "localhost:"+servicePorts[name])
}

func (s Settings) Location() (*time.Location, error) {
	loc, err := time.LoadLocation(s.CompanyTZ)
	if err != nil {
		return nil, fmt.Errorf("COMPANY_TZ: %w", err)
	}
	return loc, nil
}

func (s Settings) Require(names ...string) error {
	values := map[string]string{
		"OIDC_ISSUER":         s.OIDCIssuer,
		"SERVICE_TOKEN":       s.ServiceToken.Reveal(),
		"MESSAGING_API_URL":   s.MessagingAPIURL,
		"MESSAGING_API_TOKEN": s.MessagingAPIToken.Reveal(),
		"PUSH_API_URL":        s.PushAPIURL,
		"PUSH_API_KEY":        s.PushAPIKey.Reveal(),
		"EVENT_BUS_NAME":      s.EventBusName,
	}
	var missing []string
	for _, name := range names {
		value, known := values[name]
		if !known {
			value = os.Getenv(name)
		}
		if value == "" {
			missing = append(missing, name)
		}
	}
	if len(missing) > 0 {
		return fmt.Errorf("missing required environment: %s", strings.Join(missing, ", "))
	}
	return nil
}

func envName(name string) string {
	return strings.ToUpper(strings.NewReplacer("-", "_", ".", "_").Replace(name))
}

func getenv(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}

func getDuration(key string, fallback time.Duration) (time.Duration, error) {
	raw := os.Getenv(key)
	if raw == "" {
		return fallback, nil
	}
	d, err := time.ParseDuration(raw)
	if err != nil {
		return 0, fmt.Errorf("%s: %w", key, err)
	}
	return d, nil
}
