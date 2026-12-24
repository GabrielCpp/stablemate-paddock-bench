package app_test

import (
	"encoding/json"
	"math"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/stretchr/testify/require"

	"example.com/expense-split/api/pkg/api"
)

func listMemberIDs(t *testing.T, ts *httptest.Server, groupID string) []string {
	t.Helper()
	var members []api.Member
	require.NoError(t, json.Unmarshal(getBody(t, ts.URL+"/groups/"+groupID+"/members", http.StatusOK), &members))
	ids := make([]string, 0, len(members))
	for _, m := range members {
		ids = append(ids, m.Id)
	}
	return ids
}

type balanceBody struct {
	MemberID    string      `json:"memberId"`
	AmountCents json.Number `json:"amountCents"`
}

func requireSettlement(t *testing.T, ts *httptest.Server, groupID string, joined []string, amounts map[string]json.Number) {
	t.Helper()
	want := make([]balanceBody, 0, len(joined))
	for _, id := range joined {
		want = append(want, balanceBody{MemberID: id, AmountCents: amounts[id]})
	}
	var got []balanceBody
	require.NoError(t, json.Unmarshal(getBody(t, ts.URL+"/groups/"+groupID+"/settlement", http.StatusOK), &got))
	require.Equal(t, want, got)
}

func TestIntegration_Settlement_ShouldHandleEndToEndScenarios(t *testing.T) {
	ts := setupTestServer(t)

	seedMembers := func(t *testing.T, names ...string) (groupID string, joined []string) {
		t.Helper()
		groupID = seedGroup(t, ts, "Trip to Japan")
		for _, name := range names {
			joined = append(joined, seedMember(t, ts, groupID, name))
		}
		return groupID, joined
	}

	t.Run("ShouldDealSpareCentsDownTheMemberList_WhenExpensesAreRecorded", func(t *testing.T) {
		groupID, joined := seedMembers(t, "Alice", "Bob", "Carol")
		listed := listMemberIDs(t, ts, groupID)

		seedExpense(t, ts, groupID, listed[2], 100)
		requireSettlement(t, ts, groupID, joined, map[string]json.Number{listed[0]: "-33", listed[1]: "-33", listed[2]: "66"})

		seedExpense(t, ts, groupID, listed[1], 200)
		requireSettlement(t, ts, groupID, joined, map[string]json.Number{listed[0]: "-100", listed[1]: "100", listed[2]: "0"})
	})

	t.Run("ShouldShareEarlierExpenses_WhenAMemberJoinsLater", func(t *testing.T) {
		groupID, joined := seedMembers(t, "Alice", "Bob", "Carol")
		seedExpense(t, ts, groupID, joined[0], 9000)

		joined = append(joined, seedMember(t, ts, groupID, "Dave"))

		requireSettlement(t, ts, groupID, joined, map[string]json.Number{joined[0]: "6750", joined[1]: "-2250", joined[2]: "-2250", joined[3]: "-2250"})
	})

	t.Run("ShouldAnswerInTheOrderTheMembersJoined_WhenTheListOrderDiffers", func(t *testing.T) {
		groupID, joined := seedMembers(t, "Alice", "Bob", "Carol", "Dave", "Erin", "Frank")

		amounts := map[string]json.Number{}
		for _, id := range joined {
			amounts[id] = "0"
		}
		requireSettlement(t, ts, groupID, joined, amounts)
	})

	t.Run("ShouldStillAddUpToZero_WhenWhatOneMemberPaidPassesInt64", func(t *testing.T) {
		groupID, joined := seedMembers(t, "Alice", "Bob", "Carol")

		seedExpense(t, ts, groupID, joined[0], math.MaxInt64)
		seedExpense(t, ts, groupID, joined[0], math.MaxInt64)

		requireSettlement(t, ts, groupID, joined, map[string]json.Number{joined[0]: "12297829382473034408", joined[1]: "-6148914691236517204", joined[2]: "-6148914691236517204"})
	})

	t.Run("ShouldReturnEmptyArray_WhenTheGroupIsNew", func(t *testing.T) {
		groupID := seedGroup(t, ts, "Trip to Japan")

		require.JSONEq(t, "[]", string(getBody(t, ts.URL+"/groups/"+groupID+"/settlement", http.StatusOK)))
	})

	t.Run("ShouldReturnZeros_WhenOnlyAnotherGroupHasExpenses", func(t *testing.T) {
		otherGroupID, otherIDs := seedMembers(t, "Alice")
		seedExpense(t, ts, otherGroupID, otherIDs[0], 4200)

		groupID, joined := seedMembers(t, "Bob", "Carol")

		requireSettlement(t, ts, groupID, joined, map[string]json.Number{joined[0]: "0", joined[1]: "0"})
	})

	t.Run("ShouldReturn404_WhenNoGroupHasTheID", func(t *testing.T) {
		for _, groupID := range []string{"does-not-exist", "%20%20%20", "__x__", "a%2Fb", "%2E%2E", "%2E", "%FF"} {
			var problem api.Error
			require.NoError(t, json.Unmarshal(getBody(t, ts.URL+"/groups/"+groupID+"/settlement", http.StatusNotFound), &problem))
			require.NotNil(t, problem.Detail)
			require.Equal(t, "group not found", *problem.Detail)
		}
	})
}

func TestIntegration_AnIdThatCanNameNoDocument_ShouldBeToldAsMissing(t *testing.T) {
	ts := setupTestServer(t)

	for _, id := range []string{"__x__", "a%2Fb", "%2E%2E", "%2E", "%FF"} {
		getBody(t, ts.URL+"/groups/"+id, http.StatusNotFound)
		getBody(t, ts.URL+"/groups/"+id+"/members", http.StatusNotFound)
	}
}
