package app

import (
	"context"
	"time"

	"example.com/zeta/internal/auth"
	"example.com/zeta/internal/seeddata"
	"example.com/zeta/user/domain"
)

const seedActor = "seed"

func (c *Container) Seed(ctx context.Context) (users, teams int, err error) {
	now := time.Now().UTC()
	for _, s := range seeddata.Users() {
		_, found, err := c.Store.User(ctx, s.Sub)
		if err != nil {
			return users, teams, err
		}
		if found {
			continue
		}
		user := domain.NewUser(s.Sub, s.Email, s.Name, s.Phone, auth.Role(s.Role), now)
		user.TeamID = s.TeamID
		user.LastActor = seedActor
		for _, team := range seeddata.Teams() {
			if team.LeadSub == s.Sub {
				user.IsTeamLead = true
			}
		}
		if err := c.Store.SaveUser(ctx, user); err != nil {
			return users, teams, err
		}
		users++
	}
	for _, s := range seeddata.Teams() {
		if _, err := c.Store.Team(ctx, s.ID); err == nil {
			continue
		}
		team := domain.NewTeam(s.ID, s.Name, s.LeadSub, s.Members, seedActor, now)
		if err := c.Store.SaveTeam(ctx, team); err != nil {
			return users, teams, err
		}
		teams++
	}
	return users, teams, nil
}
