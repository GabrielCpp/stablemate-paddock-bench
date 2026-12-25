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

func TestIntegration_Settlement_ShouldHandleEndToEndScenarios(t *testing.T) {
	ts := setupTestServer(t)

	create := func(t *testing.T, path string, body, into any) {
		t.Helper()
		raw, err := json.Marshal(body)
		require.NoError(t, err)
		resp, err := http.Post(ts.URL+path, "application/json", bytes.NewReader(raw)) //nolint:noctx // integration test
		require.NoError(t, err)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusCreated, resp.StatusCode)
		require.NoError(t, json.NewDecoder(resp.Body).Decode(into))
	}
	get := func(t *testing.T, path string) (int, string) {
		t.Helper()
		resp, err := http.Get(ts.URL + path) //nolint:noctx // integration test
		require.NoError(t, err)
		defer func() { _ = resp.Body.Close() }()
		raw, err := io.ReadAll(resp.Body)
		require.NoError(t, err)
		return resp.StatusCode, string(raw)
	}

	t.Run("ShouldSplitBetweenMembersInTheOrderTheyJoined_WhenTheyShareAnExpense", func(t *testing.T) {
		var group, otherGroup api.Group
		create(t, "/groups", api.CreateGroupRequest{Name: "Lake weekend"}, &group)
		create(t, "/groups", api.CreateGroupRequest{Name: "Another trip"}, &otherGroup)
		var stranger api.Member
		create(t, "/groups/"+otherGroup.Id+"/members", api.AddMemberRequest{Name: "Zoe"}, &stranger)
		create(t, "/groups/"+otherGroup.Id+"/expenses",
			api.CreateExpenseRequest{PayerId: stranger.Id, AmountCents: 5000, Description: "Taxi"}, &api.Expense{})

		// Ids are random, so ten members in the order of their ids by chance is one in 3.6 million.
		want := make([]api.Balance, 0, 10)
		for range 10 {
			var m api.Member
			create(t, "/groups/"+group.Id+"/members", api.AddMemberRequest{Name: "Friend"}, &m)
			want = append(want, api.Balance{MemberId: m.Id, GroupId: group.Id, AmountCents: big.NewInt(-10)})
		}
		create(t, "/groups/"+group.Id+"/expenses",
			api.CreateExpenseRequest{PayerId: want[4].MemberId, AmountCents: 103, Description: "Coffee"}, &api.Expense{})
		want[4].AmountCents = big.NewInt(92)
		want[0].AmountCents = big.NewInt(-11)
		want[1].AmountCents = big.NewInt(-11)

		status, body := get(t, "/groups/"+group.Id+"/settlement")
		require.Equal(t, http.StatusOK, status)
		var got []api.Balance
		require.NoError(t, json.Unmarshal([]byte(body), &got))
		require.Equal(t, want, got)

		_, listBody := get(t, "/groups/"+group.Id+"/members")
		var listed []api.Member
		require.NoError(t, json.Unmarshal([]byte(listBody), &listed))
		require.Len(t, listed, len(want))
		for i, m := range listed {
			require.Equal(t, want[i].MemberId, m.Id)
		}
	})

	// A slash, a dot, a reserved name and a byte that is no text are ids the store itself refuses.
	for _, id := range []string{"00000000-0000-0000-0000-000000000000", "does-not-exist", "%20", "a%2Fb", "%2E%2E", "__x__", "%FF"} {
		t.Run("ShouldReturn404_WhenNoGroupHasTheID_"+id, func(t *testing.T) {
			status, body := get(t, "/groups/"+id+"/settlement")
			require.Equal(t, http.StatusNotFound, status)
			require.JSONEq(t, `{"type":"about:blank#not-found","title":"Not Found","status":404,"detail":"group not found"}`, body)
		})
	}
}

// settleAfterHugeExpenses has one of three members pay the largest amount the contract takes,
// twice. The service may refuse such an expense as the caller's mistake, so only the ones it
// records count. It returns the balances of the payer and of the two others, read without a bound
// on their size.
func settleAfterHugeExpenses(t *testing.T) (recorded int, payer *big.Int, others []*big.Int) {
	t.Helper()
	ts := setupTestServer(t)

	post := func(path string, body, into any) int {
		raw, err := json.Marshal(body)
		require.NoError(t, err)
		resp, err := http.Post(ts.URL+path, "application/json", bytes.NewReader(raw)) //nolint:noctx // integration test
		require.NoError(t, err)
		defer func() { _ = resp.Body.Close() }()
		if resp.StatusCode == http.StatusCreated {
			require.NoError(t, json.NewDecoder(resp.Body).Decode(into))
		}
		return resp.StatusCode
	}

	var group api.Group
	require.Equal(t, http.StatusCreated, post("/groups", api.CreateGroupRequest{Name: "Very large trip"}, &group))
	members := make([]api.Member, 3)
	for i := range members {
		require.Equal(t, http.StatusCreated,
			post("/groups/"+group.Id+"/members", api.AddMemberRequest{Name: "Friend"}, &members[i]))
	}

	for range 2 {
		status := post("/groups/"+group.Id+"/expenses",
			api.CreateExpenseRequest{PayerId: members[0].Id, AmountCents: math.MaxInt64, Description: "Island"}, &api.Expense{})
		if status == http.StatusCreated {
			recorded++
			continue
		}
		require.GreaterOrEqual(t, status, http.StatusBadRequest)
		require.Less(t, status, http.StatusInternalServerError)
	}

	resp, err := http.Get(ts.URL + "/groups/" + group.Id + "/settlement") //nolint:noctx // integration test
	require.NoError(t, err)
	defer func() { _ = resp.Body.Close() }()
	require.Equal(t, http.StatusOK, resp.StatusCode)
	var got []struct {
		MemberID    string      `json:"memberId"`
		AmountCents json.Number `json:"amountCents"`
	}
	require.NoError(t, json.NewDecoder(resp.Body).Decode(&got))
	require.Len(t, got, len(members))
	for i, b := range got {
		require.Equal(t, members[i].Id, b.MemberID)
		amount, ok := new(big.Int).SetString(b.AmountCents.String(), 10)
		require.True(t, ok, "amountCents %q is no whole number", b.AmountCents)
		if i == 0 {
			payer = amount
		} else {
			others = append(others, amount)
		}
	}
	return recorded, payer, others
}

func TestIntegration_Settlement_ShouldAddUpToZero_WhenTheExpensesAreVeryLarge(t *testing.T) {
	_, payer, others := settleAfterHugeExpenses(t)

	sum := new(big.Int).Set(payer)
	for _, amount := range others {
		sum.Add(sum, amount)
	}

	require.Equal(t, "0", sum.String(), "the amounts of the group must add up to zero")
}

func TestIntegration_Settlement_ShouldShowThePayerAsOwed_WhenTheExpensesAreVeryLarge(t *testing.T) {
	recorded, payer, others := settleAfterHugeExpenses(t)

	// The payer paid for everything, so they are owed and the others owe, unless nothing was recorded.
	want := min(recorded, 1)
	require.Equal(t, want, payer.Sign(), "sign of the payer's balance %s", payer)
	for _, amount := range others {
		require.Equal(t, -want, amount.Sign(), "sign of another member's balance %s", amount)
	}
}
