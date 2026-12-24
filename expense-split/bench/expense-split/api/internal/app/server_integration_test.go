package app_test

import (
	"bytes"
	"encoding/json"
	"io"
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

	// Ids are random, so six members come back in join order by chance once in 720 runs.
	t.Run("ShouldListMembersInTheOrderTheyJoined", func(t *testing.T) {
		groupID := createGroup(t)
		joined := []string{"Zoe", "Ana", "Finn", "Ben", "Eve", "Dan"}
		for _, name := range joined {
			resp := addMember(t, groupID, name)
			defer func() { _ = resp.Body.Close() }()
			require.Equal(t, http.StatusCreated, resp.StatusCode)
		}

		listResp := listMembers(t, groupID)
		defer func() { _ = listResp.Body.Close() }()
		require.Equal(t, http.StatusOK, listResp.StatusCode)

		var members []api.Member
		require.NoError(t, json.NewDecoder(listResp.Body).Decode(&members))
		names := make([]string, 0, len(members))
		for _, m := range members {
			names = append(names, m.Name)
		}
		require.Equal(t, joined, names)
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

	post := func(t *testing.T, path string, req, created any) {
		t.Helper()
		body, err := json.Marshal(req)
		require.NoError(t, err)
		resp, err := http.Post(ts.URL+path, "application/json", bytes.NewReader(body)) //nolint:noctx // integration test
		require.NoError(t, err)
		defer func() { _ = resp.Body.Close() }()
		require.Equal(t, http.StatusCreated, resp.StatusCode)
		require.NoError(t, json.NewDecoder(resp.Body).Decode(created))
	}

	get := func(t *testing.T, path string) (int, string) {
		t.Helper()
		resp, err := http.Get(ts.URL + path) //nolint:noctx // integration test
		require.NoError(t, err)
		defer func() { _ = resp.Body.Close() }()
		body, err := io.ReadAll(resp.Body)
		require.NoError(t, err)
		return resp.StatusCode, string(body)
	}

	join := func(t *testing.T, groupID, name string) string {
		t.Helper()
		var m api.Member
		post(t, "/groups/"+groupID+"/members", api.AddMemberRequest{Name: name}, &m)
		return m.Id
	}

	newGroup := func(t *testing.T, names ...string) (string, []string) {
		t.Helper()
		var g api.Group
		post(t, "/groups", api.CreateGroupRequest{Name: "Lake weekend"}, &g)
		ids := make([]string, 0, len(names))
		for _, name := range names {
			ids = append(ids, join(t, g.Id, name))
		}
		return g.Id, ids
	}

	pay := func(t *testing.T, groupID, payerID string, amountCents int64) {
		t.Helper()
		var e api.Expense
		post(t, "/groups/"+groupID+"/expenses", api.CreateExpenseRequest{PayerId: payerID, AmountCents: amountCents, Description: "Dinner"}, &e)
	}

	requireSettlement := func(t *testing.T, groupID string, memberIDs []string, amounts ...int64) {
		t.Helper()
		status, body := get(t, "/groups/"+groupID+"/settlement")
		require.Equal(t, http.StatusOK, status)
		var got []api.Balance
		require.NoError(t, json.Unmarshal([]byte(body), &got))
		want := make([]api.Balance, 0, len(memberIDs))
		for i, id := range memberIDs {
			want = append(want, api.Balance{MemberId: id, AmountCents: amounts[i]})
		}
		require.Equal(t, want, got)
	}

	t.Run("ShouldReturnZeroes_WhenGroupHasNoExpense", func(t *testing.T) {
		groupID, ids := newGroup(t, "Ana", "Ben", "Chloe")

		requireSettlement(t, groupID, ids, 0, 0, 0)
	})

	t.Run("ShouldReturnEmptyArray_WhenGroupHasNoMember", func(t *testing.T) {
		groupID, _ := newGroup(t)

		status, body := get(t, "/groups/"+groupID+"/settlement")

		require.Equal(t, http.StatusOK, status)
		require.JSONEq(t, `[]`, body)
	})

	t.Run("ShouldReturn404_WhenGroupDoesNotExist", func(t *testing.T) {
		status, body := get(t, "/groups/does-not-exist/settlement")

		require.Equal(t, http.StatusNotFound, status)
		require.JSONEq(t, `{"type":"about:blank#not-found","title":"Not Found","status":404,"detail":"group not found"}`, body)
	})

	t.Run("ShouldChargePayerTheLeftoverCent_WhenOneIsLeft", func(t *testing.T) {
		groupID, ids := newGroup(t, "Ana", "Ben", "Chloe")
		pay(t, groupID, ids[0], 100)

		requireSettlement(t, groupID, ids, 66, -33, -33)
	})

	t.Run("ShouldChargeFromTheTopOfTheList_WhenPayerIsNotFirst", func(t *testing.T) {
		groupID, ids := newGroup(t, "Ana", "Ben", "Chloe")
		pay(t, groupID, ids[1], 200)

		requireSettlement(t, groupID, ids, -67, 133, -66)
	})

	t.Run("ShouldShareEarlierExpenses_WhenAMemberJoinsLate", func(t *testing.T) {
		groupID, ids := newGroup(t, "Ana", "Ben", "Chloe")
		pay(t, groupID, ids[0], 9000)
		ids = append(ids, join(t, groupID, "Dan"))

		requireSettlement(t, groupID, ids, 6750, -2250, -2250, -2250)
	})

	t.Run("ShouldIgnoreExpensesOfOtherGroups", func(t *testing.T) {
		otherID, otherIDs := newGroup(t, "Ana", "Ben")
		pay(t, otherID, otherIDs[0], 5000)
		groupID, ids := newGroup(t, "Chloe", "Dan")
		pay(t, groupID, ids[0], 1000)

		requireSettlement(t, groupID, ids, 500, -500)
	})
}
