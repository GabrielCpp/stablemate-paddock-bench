package awsx

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/aws"
	awsconfig "github.com/aws/aws-sdk-go-v2/config"

	"example.com/zeta/internal/config"
)

func Load(ctx context.Context, settings config.Settings) (aws.Config, error) {
	cfg, err := awsconfig.LoadDefaultConfig(ctx, awsconfig.WithRegion(settings.AWSRegion))
	if err != nil {
		return aws.Config{}, err
	}
	if settings.AWSEndpointURL != "" {
		cfg.BaseEndpoint = aws.String(settings.AWSEndpointURL)
	}
	return cfg, nil
}
