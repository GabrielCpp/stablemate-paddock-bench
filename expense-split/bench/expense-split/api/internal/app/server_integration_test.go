package app_test

import (
	"bytes"
	"encoding/json"
	"io"
	"math"
	"math/big"
	"net/http"
	"net/http/httptest"
	"os"
	"testing"

	"github.com/go-chi/chi/v5"
	"github.com/stretchr/testify/require"

	"example.com/expense-split/api/internal/app"
	"example.com/expense-split/api/pkg/api"
)

// setupTestServer builds the real container (wired against the Firestore emulator, which must
// be reachable via FIRESTORE_EMULATOR_HOST) and exposes it behind an httptest.Server.
func setupTestServer(t *testing.T) *httptest.Server {
	t.Helper()

	if os.Getenv("FIRESTORE_EMULATOR_HOST") == "" {
		t.Skip("FIRESTORE_EMULATOR_HOST is not set; skipping integration test that requires the Firestore emulator")
	}

	settings := app.LoadSettings()
	container, err := app.NewContainer(t.Context(), settings)
	require.NoError(t, err)
	t.Cleanup(func() {
		_ = container.Close()
	})

	router := chi.NewRouter()
	handler := api.HandlerFromMux(container.Server, router)

	ts := httptest.NewServer(handler)
	t.Cleanup(ts.Close)
	return ts
}

func TestIntegration_GroupEndpoints_ShouldHandleCreateAndFetchScenarios(t *testing.T) {
	ts := setupTestServer(t)

	type testData struct {
		name string
	}

	buildData := func() testData {
		return testData{name: "Trip to Japan"}
	}

	createGroup := func(t *testing.T, name string) *http.Response {
		t.Helper()
		body, err := json.Marshal(api.CreateGroupRequest{Name: name})
		require.NoError(t, err)

		resp, err := http.Post(ts.URL+"/groups", "application/json", bytes.NewReader(body)) //nolint:noctx // integration test, timeout enforced via t.Context elsewhere
		require.NoError(t, err)
		return resp
	}

	getGroup := func(t *testing.T, id string) *http.Response {
		t.Helper()
		resp, err := http.Get(ts.URL + "/groups/" + id) //nolint:noctx // integration test
		require.NoError(t, err)
		return resp
	}

	t.Run("ShouldCreateThenFetchTheSameGroup_WhenNameIsValid", func(t *testing.T) {
		data := buildData()

		createResp := createGroup(t, data.name)
		defer func() { _ = createResp.Body.Close() }()
		require.Equal(t, http.StatusCreated, createResp.StatusCode)

		var created api.Group
		require.NoError(t, json.NewDecoder(createResp.Body).Decode(&created))
		require.NotEmpty(t, created.Id)
		require.Equal(t, data.name, created.Name)

		fetchResp := getGroup(t, created.Id)
		defer func() { _ = fetchResp.Body.Close() }()
		require.Equal(t, http.StatusOK, fetchResp.StatusCode)

		var fetched api.Group
		require.NoError(t, json.NewDecoder(fetchResp.Body).Decode(&fetched))
		require.Equal(t, created.Id, fetched.Id)
		require.Equal(t, data.name, fetched.Name)
	})

	t.Run("ShouldReturn400_WhenNameIsEmpty", func(t *testing.T) {
		resp := createGroup(t, "")
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusBadRequest, resp.StatusCode)
	})

	t.Run("ShouldReturn400_WhenNameIsWhitespaceOnly", func(t *testing.T) {
		resp := createGroup(t, "   ")
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusBadRequest, resp.StatusCode)
	})

	t.Run("ShouldReturn404_WhenGroupDoesNotExist", func(t *testing.T) {
		resp := getGroup(t, "does-not-exist")
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusNotFound, resp.StatusCode)
	})

	t.Run("ShouldAssignDistinctIDs_WhenTwoGroupsShareAName", func(t *testing.T) {
		data := buildData()

		resp1 := createGroup(t, data.name)
		defer func() { _ = resp1.Body.Close() }()
		require.Equal(t, http.StatusCreated, resp1.StatusCode)
		var g1 api.Group
		require.NoError(t, json.NewDecoder(resp1.Body).Decode(&g1))

		resp2 := createGroup(t, data.name)
		defer func() { _ = resp2.Body.Close() }()
		require.Equal(t, http.StatusCreated, resp2.StatusCode)
		var g2 api.Group
		require.NoError(t, json.NewDecoder(resp2.Body).Decode(&g2))

		require.NotEqual(t, g1.Id, g2.Id)

		fetch1 := getGroup(t, g1.Id)
		defer func() { _ = fetch1.Body.Close() }()
		require.Equal(t, http.StatusOK, fetch1.StatusCode)

		fetch2 := getGroup(t, g2.Id)
		defer func() { _ = fetch2.Body.Close() }()
		require.Equal(t, http.StatusOK, fetch2.StatusCode)
	})
}

func TestIntegration_MemberEndpoints_ShouldHandleAddAndListScenarios(t *testing.T) {
	ts := setupTestServer(t)

	type testData struct {
		// groupID overrides the seeded group's ID for this scenario; leave empty to seed a
		// fresh group and use its ID.
		groupID    string
		memberName string
	}

	buildData := func() testData {
		return testData{memberName: "Alice"}
	}

	createGroup := func(t *testing.T) string {
		t.Helper()
		body, err := json.Marshal(api.CreateGroupRequest{Name: "Trip to Japan"})
		require.NoError(t, err)
		resp, err := http.Post(ts.URL+"/groups", "application/json", bytes.NewReader(body)) //nolint:noctx // integration test
		require.NoError(t, err)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusCreated, resp.StatusCode)

		var g api.Group
		require.NoError(t, json.NewDecoder(resp.Body).Decode(&g))
		return g.Id
	}

	addMember := func(t *testing.T, groupID, name string) *http.Response {
		t.Helper()
		body, err := json.Marshal(api.AddMemberRequest{Name: name})
		require.NoError(t, err)
		resp, err := http.Post(ts.URL+"/groups/"+groupID+"/members", "application/json", bytes.NewReader(body)) //nolint:noctx // integration test
		require.NoError(t, err)
		return resp
	}

	listMembers := func(t *testing.T, groupID string) *http.Response {
		t.Helper()
		resp, err := http.Get(ts.URL + "/groups/" + groupID + "/members") //nolint:noctx // integration test
		require.NoError(t, err)
		return resp
	}

	callFunction := func(t *testing.T, data testData) *http.Response {
		t.Helper()
		groupID := data.groupID
		if groupID == "" {
			groupID = createGroup(t)
		}
		return addMember(t, groupID, data.memberName)
	}

	t.Run("ShouldReturnCreatedMember_WhenNameIsValid", func(t *testing.T) {
		data := buildData()
		groupID := createGroup(t)
		data.groupID = groupID

		resp := callFunction(t, data)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusCreated, resp.StatusCode)

		var m api.Member
		require.NoError(t, json.NewDecoder(resp.Body).Decode(&m))
		require.NotEmpty(t, m.Id)
		require.Equal(t, groupID, m.GroupId)
		require.Equal(t, data.memberName, m.Name)
	})

	t.Run("ShouldReturnBothMembers_WhenAddedAcrossSeparateRequests", func(t *testing.T) {
		groupID := createGroup(t)

		resp1 := addMember(t, groupID, "Alice")
		defer func() { _ = resp1.Body.Close() }()
		require.Equal(t, http.StatusCreated, resp1.StatusCode)

		resp2 := addMember(t, groupID, "Bob")
		defer func() { _ = resp2.Body.Close() }()
		require.Equal(t, http.StatusCreated, resp2.StatusCode)

		listResp := listMembers(t, groupID)
		defer func() { _ = listResp.Body.Close() }()
		require.Equal(t, http.StatusOK, listResp.StatusCode)

		var members []api.Member
		require.NoError(t, json.NewDecoder(listResp.Body).Decode(&members))
		require.Len(t, members, 2)
		names := []string{members[0].Name, members[1].Name}
		require.ElementsMatch(t, []string{"Alice", "Bob"}, names)
	})

	t.Run("ShouldConsistentlyReturnTwoDistinctEntries_WhenSameNameAddedTwice", func(t *testing.T) {
		groupID := createGroup(t)

		resp1 := addMember(t, groupID, "Alice")
		defer func() { _ = resp1.Body.Close() }()
		require.Equal(t, http.StatusCreated, resp1.StatusCode)

		resp2 := addMember(t, groupID, "Alice")
		defer func() { _ = resp2.Body.Close() }()
		require.Equal(t, http.StatusCreated, resp2.StatusCode)

		var m1, m2 api.Member
		require.NoError(t, json.NewDecoder(resp1.Body).Decode(&m1))
		require.NoError(t, json.NewDecoder(resp2.Body).Decode(&m2))
		require.NotEqual(t, m1.Id, m2.Id)

		for range 2 {
			listResp := listMembers(t, groupID)
			defer func() { _ = listResp.Body.Close() }()
			require.Equal(t, http.StatusOK, listResp.StatusCode)

			var members []api.Member
			require.NoError(t, json.NewDecoder(listResp.Body).Decode(&members))
			require.Len(t, members, 2)
		}
	})

	t.Run("ShouldReturn400_WhenNameIsEmpty", func(t *testing.T) {
		data := buildData()
		data.memberName = ""
		groupID := createGroup(t)
		data.groupID = groupID

		resp := callFunction(t, data)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusBadRequest, resp.StatusCode)

		listResp := listMembers(t, groupID)
		defer func() { _ = listResp.Body.Close() }()
		require.Equal(t, http.StatusOK, listResp.StatusCode)
		var members []api.Member
		require.NoError(t, json.NewDecoder(listResp.Body).Decode(&members))
		require.Empty(t, members)
	})

	t.Run("ShouldReturn400_WhenNameIsWhitespaceOnly", func(t *testing.T) {
		data := buildData()
		data.memberName = "   "
		groupID := createGroup(t)
		data.groupID = groupID

		resp := callFunction(t, data)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusBadRequest, resp.StatusCode)

		listResp := listMembers(t, groupID)
		defer func() { _ = listResp.Body.Close() }()
		require.Equal(t, http.StatusOK, listResp.StatusCode)
		var members []api.Member
		require.NoError(t, json.NewDecoder(listResp.Body).Decode(&members))
		require.Empty(t, members)
	})

	t.Run("ShouldReturn404_WhenGroupDoesNotExist_OnAdd", func(t *testing.T) {
		data := buildData()
		data.groupID = "does-not-exist"

		resp := callFunction(t, data)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusNotFound, resp.StatusCode)
	})

	t.Run("ShouldReturn404_WhenGroupDoesNotExist_OnList", func(t *testing.T) {
		resp := listMembers(t, "does-not-exist")
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusNotFound, resp.StatusCode)
	})

	t.Run("ShouldReturnEmptyArray_WhenGroupHasNoMembers", func(t *testing.T) {
		groupID := createGroup(t)

		resp := listMembers(t, groupID)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusOK, resp.StatusCode)

		rawBody, err := io.ReadAll(resp.Body)
		require.NoError(t, err)
		require.JSONEq(t, "[]", string(rawBody))

		var members []api.Member
		require.NoError(t, json.Unmarshal(rawBody, &members))
		require.Empty(t, members)
	})

	t.Run("ShouldReturnEveryAddedMember_WhenSeveralMembersAdded", func(t *testing.T) {
		groupID := createGroup(t)

		for _, name := range []string{"Alice", "Bob", "Carol"} {
			resp := addMember(t, groupID, name)
			defer func() { _ = resp.Body.Close() }()
			require.Equal(t, http.StatusCreated, resp.StatusCode)
		}

		listResp := listMembers(t, groupID)
		defer func() { _ = listResp.Body.Close() }()
		require.Equal(t, http.StatusOK, listResp.StatusCode)

		var members []api.Member
		require.NoError(t, json.NewDecoder(listResp.Body).Decode(&members))
		require.Len(t, members, 3)
		names := make([]string, 0, len(members))
		for _, m := range members {
			names = append(names, m.Name)
		}
		require.ElementsMatch(t, []string{"Alice", "Bob", "Carol"}, names)
	})
}

func TestIntegration_ExpenseRecording_ShouldHandleEndToEndScenarios(t *testing.T) {
	ts := setupTestServer(t)

	type testData struct {
		groupName string
		// groupID overrides the seeded group's ID for this scenario; leave empty to seed a
		// fresh group and use its ID.
		groupID string
		// payerID overrides the seeded member's ID for this scenario; leave empty to seed a
		// fresh member into the group and use its ID.
		payerID     string
		memberName  string
		amountCents int64
		description string
	}

	buildData := func() testData {
		return testData{
			groupName:   "Trip to Japan",
			memberName:  "Alice",
			amountCents: 2500,
			description: "Sushi dinner",
		}
	}

	callFunction := func(t *testing.T, data testData) *http.Response {
		t.Helper()

		groupID := data.groupID
		if groupID == "" {
			body, err := json.Marshal(api.CreateGroupRequest{Name: data.groupName})
			require.NoError(t, err)
			resp, err := http.Post(ts.URL+"/groups", "application/json", bytes.NewReader(body)) //nolint:noctx // integration test
			require.NoError(t, err)
			defer func() { _ = resp.Body.Close() }()
			require.Equal(t, http.StatusCreated, resp.StatusCode)

			var g api.Group
			require.NoError(t, json.NewDecoder(resp.Body).Decode(&g))
			groupID = g.Id
		}

		payerID := data.payerID
		if payerID == "" {
			body, err := json.Marshal(api.AddMemberRequest{Name: data.memberName})
			require.NoError(t, err)
			resp, err := http.Post(ts.URL+"/groups/"+groupID+"/members", "application/json", bytes.NewReader(body)) //nolint:noctx // integration test
			require.NoError(t, err)
			defer func() { _ = resp.Body.Close() }()
			require.Equal(t, http.StatusCreated, resp.StatusCode)

			var m api.Member
			require.NoError(t, json.NewDecoder(resp.Body).Decode(&m))
			payerID = m.Id
		}

		body, err := json.Marshal(api.CreateExpenseRequest{
			PayerId:     payerID,
			AmountCents: data.amountCents,
			Description: data.description,
		})
		require.NoError(t, err)

		resp, err := http.Post(ts.URL+"/groups/"+groupID+"/expenses", "application/json", bytes.NewReader(body)) //nolint:noctx // integration test
		require.NoError(t, err)
		return resp
	}

	t.Run("ShouldRecordExpense_WhenPayerIsAMemberOfAnExistingGroup", func(t *testing.T) {
		data := buildData()

		resp := callFunction(t, data)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusCreated, resp.StatusCode)

		var e api.Expense
		require.NoError(t, json.NewDecoder(resp.Body).Decode(&e))
		require.NotEmpty(t, e.Id)
		require.NotEmpty(t, e.GroupId)
		require.NotEmpty(t, e.PayerId)
		require.Equal(t, data.amountCents, e.AmountCents)
		require.Equal(t, data.description, e.Description)
	})

	t.Run("ShouldReturn404_WhenGroupDoesNotExist", func(t *testing.T) {
		data := buildData()
		data.groupID = "does-not-exist"
		data.payerID = "someone"

		resp := callFunction(t, data)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusNotFound, resp.StatusCode)
	})

	t.Run("ShouldReturn404_WhenPayerIsNotAMemberOfTheGroup", func(t *testing.T) {
		data := buildData()
		data.payerID = "not-a-member"

		resp := callFunction(t, data)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusNotFound, resp.StatusCode)
	})

	t.Run("ShouldReturn400_WhenAmountIsZero", func(t *testing.T) {
		data := buildData()
		data.amountCents = 0

		resp := callFunction(t, data)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusBadRequest, resp.StatusCode)
	})

	t.Run("ShouldReturn400_WhenAmountIsNegative", func(t *testing.T) {
		data := buildData()
		data.amountCents = -100

		resp := callFunction(t, data)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusBadRequest, resp.StatusCode)
	})

	t.Run("ShouldReturn400_WhenDescriptionIsMissing", func(t *testing.T) {
		data := buildData()
		data.description = ""

		resp := callFunction(t, data)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusBadRequest, resp.StatusCode)
	})
}

func TestIntegration_SettlementEndpoint_ShouldHandleSettleScenarios(t *testing.T) {
	ts := setupTestServer(t)

	// call sends one request and decodes the answer into out.
	call := func(t *testing.T, method, path string, in any, wantStatus int, out any) {
		t.Helper()
		body, err := json.Marshal(in)
		require.NoError(t, err)
		req, err := http.NewRequestWithContext(t.Context(), method, ts.URL+path, bytes.NewReader(body))
		require.NoError(t, err)
		resp, err := http.DefaultClient.Do(req)
		require.NoError(t, err)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, wantStatus, resp.StatusCode)
		require.NoError(t, json.NewDecoder(resp.Body).Decode(out))
	}

	seedGroup := func(t *testing.T, names ...string) (string, []string) {
		t.Helper()
		var g api.Group
		call(t, http.MethodPost, "/groups", api.CreateGroupRequest{Name: "Lake weekend"}, http.StatusCreated, &g)
		ids := make([]string, 0, len(names))
		for _, name := range names {
			var m api.Member
			call(t, http.MethodPost, "/groups/"+g.Id+"/members", api.AddMemberRequest{Name: name}, http.StatusCreated, &m)
			ids = append(ids, m.Id)
		}
		return g.Id, ids
	}

	spend := func(t *testing.T, groupID, payerID string, amountCents int64) {
		t.Helper()
		var e api.Expense
		call(t, http.MethodPost, "/groups/"+groupID+"/expenses",
			api.CreateExpenseRequest{PayerId: payerID, AmountCents: amountCents, Description: "Dinner"}, http.StatusCreated, &e)
	}

	settle := func(t *testing.T, groupID string) []api.Balance {
		t.Helper()
		var balances []api.Balance
		call(t, http.MethodGet, "/groups/"+groupID+"/settlement", nil, http.StatusOK, &balances)
		return balances
	}

	t.Run("ShouldAnswerInTheOrderTheyJoined_WhenOneMemberPaidAnUnevenAmount", func(t *testing.T) {
		groupID, ids := seedGroup(t, "Ana", "Ben", "Chloe")
		otherGroupID, otherIDs := seedGroup(t, "Dan")
		spend(t, groupID, ids[1], 100)
		spend(t, otherGroupID, otherIDs[0], 7000)

		require.Equal(t, []api.Balance{
			{GroupId: groupID, MemberId: ids[0], AmountCents: big.NewInt(-33)},
			{GroupId: groupID, MemberId: ids[1], AmountCents: big.NewInt(66)},
			{GroupId: groupID, MemberId: ids[2], AmountCents: big.NewInt(-33)},
		}, settle(t, groupID))
	})

	t.Run("ShouldChargeTheSecondLeftoverCentToTheFirstOtherListed_WhenTwoAreLeft", func(t *testing.T) {
		groupID, ids := seedGroup(t, "Ana", "Ben", "Chloe")
		spend(t, groupID, ids[1], 200)

		var listed []api.Member
		call(t, http.MethodGet, "/groups/"+groupID+"/members", nil, http.StatusOK, &listed)
		want := map[string]int64{ids[0]: -66, ids[1]: 133, ids[2]: -66}
		for _, m := range listed {
			if m.Id != ids[1] {
				want[m.Id] = -67
				break
			}
		}

		got := map[string]int64{}
		for _, b := range settle(t, groupID) {
			got[b.MemberId] = b.AmountCents.Int64()
		}
		require.Equal(t, want, got)
	})

	// Every one of these names no group. The store itself refuses all but the first two as ids.
	for name, id := range map[string]string{
		"ShouldReturn404_WhenGroupDoesNotExist":        "does-not-exist",
		"ShouldReturn404_WhenGroupIDIsBlank":           "%20",
		"ShouldReturn404_WhenGroupIDHoldsASlash":       "a%2Fb",
		"ShouldReturn404_WhenGroupIDIsReserved":        "__x__",
		"ShouldReturn404_WhenGroupIDIsNotReadableText": "%FF",
	} {
		t.Run(name, func(t *testing.T) {
			var problem api.Error
			call(t, http.MethodGet, "/groups/"+id+"/settlement", nil, http.StatusNotFound, &problem)
			require.Equal(t, "group not found", *problem.Detail)
		})
	}
}

// A few expenses of the largest amount the service takes come to more than one int64 holds.
func TestIntegration_SettlementTotals_ShouldStayExact_WhenExpensesPassTheLargestAmount(t *testing.T) {
	ts := setupTestServer(t)

	// post sends one request, decodes a 201 answer into out and returns the status.
	post := func(t *testing.T, path string, in, out any) int {
		t.Helper()
		body, err := json.Marshal(in)
		require.NoError(t, err)
		resp, err := http.Post(ts.URL+path, "application/json", bytes.NewReader(body)) //nolint:noctx // integration test
		require.NoError(t, err)
		defer func() { _ = resp.Body.Close() }()
		if resp.StatusCode == http.StatusCreated {
			require.NoError(t, json.NewDecoder(resp.Body).Decode(out))
		}
		return resp.StatusCode
	}

	// settle seeds a group in which the first member records times expenses of the largest amount,
	// and returns what the payer reads and what all the amounts add up to.
	settle := func(t *testing.T, times int, names ...string) (payer, total *big.Int) {
		t.Helper()
		var group api.Group
		require.Equal(t, http.StatusCreated, post(t, "/groups", api.CreateGroupRequest{Name: "Lake weekend"}, &group))
		ids := make([]string, 0, len(names))
		for _, name := range names {
			var m api.Member
			require.Equal(t, http.StatusCreated, post(t, "/groups/"+group.Id+"/members", api.AddMemberRequest{Name: name}, &m))
			ids = append(ids, m.Id)
		}
		for range times {
			var e api.Expense
			status := post(t, "/groups/"+group.Id+"/expenses",
				api.CreateExpenseRequest{PayerId: ids[0], AmountCents: math.MaxInt64, Description: "Castle"}, &e)
			// Refusing an expense that a settlement cannot hold also keeps the amounts right.
			require.Contains(t, []int{http.StatusCreated, http.StatusBadRequest, http.StatusConflict, http.StatusUnprocessableEntity}, status)
		}

		resp, err := http.Get(ts.URL + "/groups/" + group.Id + "/settlement") //nolint:noctx // integration test
		require.NoError(t, err)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusOK, resp.StatusCode)
		// Read the amounts as written, so that a sum wider than an int64 is added exactly.
		var balances []struct {
			MemberID    string      `json:"memberId"`
			AmountCents json.Number `json:"amountCents"`
		}
		require.NoError(t, json.NewDecoder(resp.Body).Decode(&balances))
		require.Len(t, balances, len(names))

		payer, total = new(big.Int), new(big.Int)
		for _, b := range balances {
			amount, ok := new(big.Int).SetString(b.AmountCents.String(), 10)
			require.True(t, ok, "amount %q is no whole number", b.AmountCents)
			total.Add(total, amount)
			if b.MemberID == ids[0] {
				payer = amount
			}
		}
		return payer, total
	}

	t.Run("ShouldAddUpToZero_WhenOneOfThreePaidThreeTimes", func(t *testing.T) {
		_, total := settle(t, 3, "Ana", "Ben", "Chloe")
		require.Equal(t, "0", total.String(), "the amounts of a group must add up to zero")
	})

	t.Run("ShouldReadThePayerAsOwed_WhenOneOfTwoPaidFourTimes", func(t *testing.T) {
		payer, _ := settle(t, 4, "Ana", "Ben")
		require.GreaterOrEqual(t, payer.Sign(), 0, "the one who paid everything reads %s", payer)
	})
}
