package app

import "os"

// Settings holds env-driven configuration for the service.
type Settings struct {
	Stage             string
	HTTPPort          string
	FirebaseProjectID string
}

// LoadSettings reads Settings from the process environment.
func LoadSettings() *Settings {
	return &Settings{
		Stage:             getEnv("STAGE", "local"),
		HTTPPort:          getEnv("PORT", "18080"),
		FirebaseProjectID: os.Getenv("FIREBASE_PROJECT_ID"),
	}
}

func getEnv(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}
