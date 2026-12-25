package settlement

import (
	"fmt"
	"math"

	"example.com/expense-split/api/internal/core/domain"
)

// split shares every expense evenly across members and returns one balance per member, in the
// order given: what they paid less their shares. Of the cents an amount leaves over, the payer
// bears the first and then the others one each, from the top of members.
//
// An expense whose payer is not in members is an error, because its shares could not add up to
// zero. So are expenses that add up to more than an int64 holds: no balance can be further from
// zero than that total, so while it fits no balance can wrap, in whatever order they are read.
func split(members []domain.Member, expenses []domain.Expense) ([]domain.Balance, error) {
	balances := make([]domain.Balance, len(members))
	indexByID := make(map[string]int, len(members))
	for i, m := range members {
		balances[i].MemberID = m.ID
		indexByID[m.ID] = i
	}

	count := int64(len(members))
	var total int64
	for _, e := range expenses {
		payer, ok := indexByID[e.PayerID]
		if !ok {
			return nil, fmt.Errorf("settlement: payer of expense %s is not a member of the group", e.ID)
		}

		if e.AmountCents > math.MaxInt64-total {
			return nil, fmt.Errorf("settlement: expense %s takes the total of the group past what a balance can hold", e.ID)
		}
		total += e.AmountCents

		share, leftover := e.AmountCents/count, e.AmountCents%count
		for i := range balances {
			balances[i].AmountCents -= share
		}
		balances[payer].AmountCents += e.AmountCents

		if leftover > 0 {
			balances[payer].AmountCents--
			leftover--
		}
		for i := 0; leftover > 0; i++ {
			if i == payer {
				continue
			}
			balances[i].AmountCents--
			leftover--
		}
	}

	return balances, nil
}
