package settlement

import (
	"fmt"
	"math"

	"example.com/expense-split/api/internal/core/domain"
)

// split shares every expense evenly between all the members and returns one balance per member, in
// the order of members. The balances add up to zero.
//
// Each expense is rounded on its own, in whole cents. The cents that do not divide are charged one
// each to the payer first, then to the other members from the top of the list.
//
// No balance is ever further from zero than the total paid, so a total that fits an int64 keeps
// every balance from overflowing. A larger total is refused.
func split(members []domain.Member, expenses []domain.Expense) ([]domain.Balance, error) {
	balances := make([]domain.Balance, len(members))
	position := make(map[string]int, len(members))
	for i := range members {
		balances[i].MemberID = members[i].ID
		position[members[i].ID] = i
	}

	var total int64
	count := int64(len(members))
	for i := range expenses {
		// Refusing an unknown payer first also keeps a group with no member from dividing by zero.
		payer, ok := position[expenses[i].PayerID]
		if !ok {
			return nil, fmt.Errorf("%w: expense %s", ErrPayerNotMember, expenses[i].ID)
		}

		if expenses[i].AmountCents > math.MaxInt64-total {
			return nil, ErrTotalTooLarge
		}
		total += expenses[i].AmountCents

		share, leftover := expenses[i].AmountCents/count, expenses[i].AmountCents%count
		for j := range balances {
			balances[j].AmountCents -= share
		}
		balances[payer].AmountCents += expenses[i].AmountCents

		if leftover > 0 {
			balances[payer].AmountCents--
			leftover--
		}
		for j := 0; leftover > 0; j++ {
			if j != payer {
				balances[j].AmountCents--
				leftover--
			}
		}
	}

	return balances, nil
}
