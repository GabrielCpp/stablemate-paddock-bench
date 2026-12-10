package app

import (
	"context"

	userv1 "example.com/zeta/gen/go/user/v1"
	"example.com/zeta/internal/userdir"
)

type userDirectory struct {
	client userv1.UserServiceClient
	people *userdir.Directory
}

func (u *userDirectory) Person(ctx context.Context, sub string) (userdir.Person, error) {
	return u.people.User(ctx, sub)
}

func (u *userDirectory) Preference(ctx context.Context, sub, kind string) (bool, bool, error) {
	prefs, err := u.client.GetPreferences(ctx, &userv1.GetPreferencesRequest{Sub: sub})
	if err != nil {
		return false, false, err
	}
	for _, p := range prefs.GetKinds() {
		if p.GetKind() == kind {
			return p.GetPush(), p.GetSms(), nil
		}
	}
	return false, false, nil
}

func (u *userDirectory) TeamLead(ctx context.Context, team string) (string, error) {
	if team == "" {
		return "", nil
	}
	t, err := u.client.GetTeam(ctx, &userv1.GetTeamRequest{TeamId: team})
	if err != nil {
		return "", err
	}
	return t.GetLeadId(), nil
}
