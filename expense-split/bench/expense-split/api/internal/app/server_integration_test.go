package app_test

import (
	"bytes"
	"encoding/json"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"testing"
	"time"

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
		defer createResp.Body.Close()
		require.Equal(t, http.StatusCreated, createResp.StatusCode)

		var created api.Group
		require.NoError(t, json.NewDecoder(createResp.Body).Decode(&created))
		require.NotEmpty(t, created.Id)
		require.Equal(t, data.name, created.Name)

		fetchResp := getGroup(t, created.Id)
		defer fetchResp.Body.Close()
		require.Equal(t, http.StatusOK, fetchResp.StatusCode)

		var fetched api.Group
		require.NoError(t, json.NewDecoder(fetchResp.Body).Decode(&fetched))
		require.Equal(t, created.Id, fetched.Id)
		require.Equal(t, data.name, fetched.Name)
	})

	t.Run("ShouldReturn400_WhenNameIsEmpty", func(t *testing.T) {
		resp := createGroup(t, "")
		defer resp.Body.Close()
		require.Equal(t, http.StatusBadRequest, resp.StatusCode)
	})

	t.Run("ShouldReturn400_WhenNameIsWhitespaceOnly", func(t *testing.T) {
		resp := createGroup(t, "   ")
		defer resp.Body.Close()
		require.Equal(t, http.StatusBadRequest, resp.StatusCode)
	})

	t.Run("ShouldReturn404_WhenGroupDoesNotExist", func(t *testing.T) {
		resp := getGroup(t, "does-not-exist")
		defer resp.Body.Close()
		require.Equal(t, http.StatusNotFound, resp.StatusCode)
	})

	t.Run("ShouldAssignDistinctIDs_WhenTwoGroupsShareAName", func(t *testing.T) {
		data := buildData()

		resp1 := createGroup(t, data.name)
		defer resp1.Body.Close()
		require.Equal(t, http.StatusCreated, resp1.StatusCode)
		var g1 api.Group
		require.NoError(t, json.NewDecoder(resp1.Body).Decode(&g1))

		resp2 := createGroup(t, data.name)
		defer resp2.Body.Close()
		require.Equal(t, http.StatusCreated, resp2.StatusCode)
		var g2 api.Group
		require.NoError(t, json.NewDecoder(resp2.Body).Decode(&g2))

		require.NotEqual(t, g1.Id, g2.Id)

		fetch1 := getGroup(t, g1.Id)
		defer fetch1.Body.Close()
		require.Equal(t, http.StatusOK, fetch1.StatusCode)

		fetch2 := getGroup(t, g2.Id)
		defer fetch2.Body.Close()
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
		defer resp.Body.Close()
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
		defer resp.Body.Close()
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
		defer resp1.Body.Close()
		require.Equal(t, http.StatusCreated, resp1.StatusCode)

		resp2 := addMember(t, groupID, "Bob")
		defer resp2.Body.Close()
		require.Equal(t, http.StatusCreated, resp2.StatusCode)

		listResp := listMembers(t, groupID)
		defer listResp.Body.Close()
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
		defer resp1.Body.Close()
		require.Equal(t, http.StatusCreated, resp1.StatusCode)

		resp2 := addMember(t, groupID, "Alice")
		defer resp2.Body.Close()
		require.Equal(t, http.StatusCreated, resp2.StatusCode)

		var m1, m2 api.Member
		require.NoError(t, json.NewDecoder(resp1.Body).Decode(&m1))
		require.NoError(t, json.NewDecoder(resp2.Body).Decode(&m2))
		require.NotEqual(t, m1.Id, m2.Id)

		for range 2 {
			listResp := listMembers(t, groupID)
			defer listResp.Body.Close()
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
		defer resp.Body.Close()
		require.Equal(t, http.StatusBadRequest, resp.StatusCode)

		listResp := listMembers(t, groupID)
		defer listResp.Body.Close()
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
		defer resp.Body.Close()
		require.Equal(t, http.StatusBadRequest, resp.StatusCode)

		listResp := listMembers(t, groupID)
		defer listResp.Body.Close()
		require.Equal(t, http.StatusOK, listResp.StatusCode)
		var members []api.Member
		require.NoError(t, json.NewDecoder(listResp.Body).Decode(&members))
		require.Empty(t, members)
	})

	t.Run("ShouldReturn404_WhenGroupDoesNotExist_OnAdd", func(t *testing.T) {
		data := buildData()
		data.groupID = "does-not-exist"

		resp := callFunction(t, data)
		defer resp.Body.Close()
		require.Equal(t, http.StatusNotFound, resp.StatusCode)
	})

	t.Run("ShouldReturn404_WhenGroupDoesNotExist_OnList", func(t *testing.T) {
		resp := listMembers(t, "does-not-exist")
		defer resp.Body.Close()
		require.Equal(t, http.StatusNotFound, resp.StatusCode)
	})

	t.Run("ShouldReturnEmptyArray_WhenGroupHasNoMembers", func(t *testing.T) {
		groupID := createGroup(t)

		resp := listMembers(t, groupID)
		defer resp.Body.Close()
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
			defer resp.Body.Close()
			require.Equal(t, http.StatusCreated, resp.StatusCode)
		}

		listResp := listMembers(t, groupID)
		defer listResp.Body.Close()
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
			defer resp.Body.Close()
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
			defer resp.Body.Close()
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
		defer resp.Body.Close()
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
		defer resp.Body.Close()
		require.Equal(t, http.StatusNotFound, resp.StatusCode)
	})

	t.Run("ShouldReturn404_WhenPayerIsNotAMemberOfTheGroup", func(t *testing.T) {
		data := buildData()
		data.payerID = "not-a-member"

		resp := callFunction(t, data)
		defer resp.Body.Close()
		require.Equal(t, http.StatusNotFound, resp.StatusCode)
	})

	t.Run("ShouldReturn400_WhenAmountIsZero", func(t *testing.T) {
		data := buildData()
		data.amountCents = 0

		resp := callFunction(t, data)
		defer resp.Body.Close()
		require.Equal(t, http.StatusBadRequest, resp.StatusCode)
	})

	t.Run("ShouldReturn400_WhenAmountIsNegative", func(t *testing.T) {
		data := buildData()
		data.amountCents = -100

		resp := callFunction(t, data)
		defer resp.Body.Close()
		require.Equal(t, http.StatusBadRequest, resp.StatusCode)
	})

	t.Run("ShouldReturn400_WhenDescriptionIsMissing", func(t *testing.T) {
		data := buildData()
		data.description = ""

		resp := callFunction(t, data)
		defer resp.Body.Close()
		require.Equal(t, http.StatusBadRequest, resp.StatusCode)
	})
}

func TestIntegration_ExpenseListing_ShouldHandleEndToEndScenarios(t *testing.T) {
	ts := setupTestServer(t)

	createGroup := func(t *testing.T) string {
		t.Helper()
		body, err := json.Marshal(api.CreateGroupRequest{Name: "Trip to Japan"})
		require.NoError(t, err)
		resp, err := http.Post(ts.URL+"/groups", "application/json", bytes.NewReader(body)) //nolint:noctx // integration test
		require.NoError(t, err)
		defer resp.Body.Close()
		require.Equal(t, http.StatusCreated, resp.StatusCode)

		var g api.Group
		require.NoError(t, json.NewDecoder(resp.Body).Decode(&g))
		return g.Id
	}

	addMember := func(t *testing.T, groupID, name string) string {
		t.Helper()
		body, err := json.Marshal(api.AddMemberRequest{Name: name})
		require.NoError(t, err)
		resp, err := http.Post(ts.URL+"/groups/"+groupID+"/members", "application/json", bytes.NewReader(body)) //nolint:noctx // integration test
		require.NoError(t, err)
		defer resp.Body.Close()
		require.Equal(t, http.StatusCreated, resp.StatusCode)

		var m api.Member
		require.NoError(t, json.NewDecoder(resp.Body).Decode(&m))
		return m.Id
	}

	recordExpense := func(t *testing.T, groupID, payerID string, amountCents int64, description string) api.Expense {
		t.Helper()
		body, err := json.Marshal(api.CreateExpenseRequest{
			PayerId:     payerID,
			AmountCents: amountCents,
			Description: description,
		})
		require.NoError(t, err)
		resp, err := http.Post(ts.URL+"/groups/"+groupID+"/expenses", "application/json", bytes.NewReader(body)) //nolint:noctx // integration test
		require.NoError(t, err)
		defer resp.Body.Close()
		require.Equal(t, http.StatusCreated, resp.StatusCode)

		var e api.Expense
		require.NoError(t, json.NewDecoder(resp.Body).Decode(&e))
		return e
	}

	listExpenses := func(t *testing.T, groupID string) *http.Response {
		t.Helper()
		resp, err := http.Get(ts.URL + "/groups/" + groupID + "/expenses") //nolint:noctx // integration test
		require.NoError(t, err)
		return resp
	}

	t.Run("ShouldReturnBothExpensesNewestFirst_WhenTwoExpensesAreRecorded", func(t *testing.T) {
		groupID := createGroup(t)
		payerID := addMember(t, groupID, "Alice")

		first := recordExpense(t, groupID, payerID, 1500, "Dinner")
		time.Sleep(2 * time.Millisecond)
		second := recordExpense(t, groupID, payerID, 2500, "Taxi")

		listResp := listExpenses(t, groupID)
		defer listResp.Body.Close()
		require.Equal(t, http.StatusOK, listResp.StatusCode)

		var expenses []api.Expense
		require.NoError(t, json.NewDecoder(listResp.Body).Decode(&expenses))
		require.Len(t, expenses, 2)
		require.Equal(t, second.Id, expenses[0].Id)
		require.Equal(t, payerID, expenses[0].PayerId)
		require.Equal(t, int64(2500), expenses[0].AmountCents)
		require.Equal(t, first.Id, expenses[1].Id)
		require.Equal(t, payerID, expenses[1].PayerId)
		require.Equal(t, int64(1500), expenses[1].AmountCents)
	})

	t.Run("ShouldReturnEmptyArray_WhenGroupHasNoExpenses", func(t *testing.T) {
		groupID := createGroup(t)

		resp := listExpenses(t, groupID)
		defer resp.Body.Close()
		require.Equal(t, http.StatusOK, resp.StatusCode)

		rawBody, err := io.ReadAll(resp.Body)
		require.NoError(t, err)
		require.JSONEq(t, "[]", string(rawBody))
	})

	t.Run("ShouldReturn404_WhenGroupDoesNotExist", func(t *testing.T) {
		resp := listExpenses(t, "does-not-exist")
		defer resp.Body.Close()
		require.Equal(t, http.StatusNotFound, resp.StatusCode)
	})

	t.Run("ShouldIncludeNewlyRecordedExpense_WithNoStaleGap", func(t *testing.T) {
		groupID := createGroup(t)
		payerID := addMember(t, groupID, "Alice")
		recordExpense(t, groupID, payerID, 1500, "Dinner")

		firstList := listExpenses(t, groupID)
		defer firstList.Body.Close()
		require.Equal(t, http.StatusOK, firstList.StatusCode)
		var before []api.Expense
		require.NoError(t, json.NewDecoder(firstList.Body).Decode(&before))
		require.Len(t, before, 1)

		newest := recordExpense(t, groupID, payerID, 3000, "Museum tickets")

		secondList := listExpenses(t, groupID)
		defer secondList.Body.Close()
		require.Equal(t, http.StatusOK, secondList.StatusCode)
		var after []api.Expense
		require.NoError(t, json.NewDecoder(secondList.Body).Decode(&after))
		require.Len(t, after, 2)
		require.Equal(t, newest.Id, after[0].Id)
	})
}
