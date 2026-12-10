package exceptions

import (
	"encoding/json"
	"errors"
	"net/http"

	"go.uber.org/zap"
)

// Problem type URI constants (RFC 9457 "type" member).
const (
	ProblemTypeBadRequest   = "about:blank#bad-request"
	ProblemTypeValidation   = "about:blank#validation-error"
	ProblemTypeUnauthorized = "about:blank#unauthorized"
	ProblemTypeForbidden    = "about:blank#forbidden"
	ProblemTypeNotFound     = "about:blank#not-found"
	ProblemTypeConflict     = "about:blank#conflict"
	ProblemTypeInternal     = "about:blank#internal-error"
)

var pkgLogger *zap.Logger

// SetLogger installs the package-level logger used to record the cause of 5xx responses. Call
// once during container wiring.
func SetLogger(l *zap.Logger) { pkgLogger = l }

// HTTPError is an RFC 9457 Problem Details error returned by controllers.
type HTTPError struct {
	Type   string `json:"type"`
	Title  string `json:"title"`
	Status int    `json:"status"`
	Detail string `json:"detail,omitempty"`

	cause error
}

// Error implements the error interface.
func (e *HTTPError) Error() string {
	if e.Detail != "" {
		return e.Title + ": " + e.Detail
	}
	return e.Title
}

// Unwrap allows errors.Is/errors.As to reach the wrapped cause.
func (e *HTTPError) Unwrap() error { return e.cause }

// WithDetail returns a copy of e with a client-facing detail message set.
func (e *HTTPError) WithDetail(detail string) *HTTPError {
	clone := *e
	clone.Detail = detail
	return &clone
}

// Wrap returns a copy of e that preserves cause for errors.Is/errors.As without leaking it to
// the client.
func (e *HTTPError) Wrap(cause error) *HTTPError {
	clone := *e
	clone.cause = cause
	return &clone
}

// Sentinels for common HTTP error classes.
var (
	ErrBadRequest         = &HTTPError{Type: ProblemTypeBadRequest, Title: "Bad Request", Status: http.StatusBadRequest}
	ErrValidation         = &HTTPError{Type: ProblemTypeValidation, Title: "Validation Error", Status: http.StatusBadRequest}
	ErrUnauthorized       = &HTTPError{Type: ProblemTypeUnauthorized, Title: "Unauthorized", Status: http.StatusUnauthorized}
	ErrForbidden          = &HTTPError{Type: ProblemTypeForbidden, Title: "Forbidden", Status: http.StatusForbidden}
	ErrNotFound           = &HTTPError{Type: ProblemTypeNotFound, Title: "Not Found", Status: http.StatusNotFound}
	ErrConflict           = &HTTPError{Type: ProblemTypeConflict, Title: "Conflict", Status: http.StatusConflict}
	ErrInternal           = &HTTPError{Type: ProblemTypeInternal, Title: "Internal Server Error", Status: http.StatusInternalServerError, Detail: "An unexpected error occurred"}
	ErrServiceUnavailable = &HTTPError{Type: "about:blank#service-unavailable", Title: "Service Unavailable", Status: http.StatusServiceUnavailable}
)

// NotFound builds a 404 HTTPError for the named resource.
func NotFound(resource string) *HTTPError {
	return ErrNotFound.WithDetail(resource + " not found")
}

// BadRequest builds a 400 HTTPError with the given detail message.
func BadRequest(detail string) *HTTPError {
	return ErrBadRequest.WithDetail(detail)
}

// Conflict builds a 409 HTTPError for the named resource.
func Conflict(detail string) *HTTPError {
	return ErrConflict.WithDetail(detail)
}

// ValidationError builds a 400 HTTPError carrying field-level validation errors.
func ValidationError(detail string, fields map[string]string) *HTTPError {
	httpErr := ErrValidation.WithDetail(detail)
	if len(fields) == 0 {
		return httpErr
	}
	// Encode field errors into the detail message so no extra response shape is introduced.
	b, err := json.Marshal(fields)
	if err != nil {
		return httpErr
	}
	return httpErr.WithDetail(detail + ": " + string(b))
}

// asHTTPError normalizes any error into an *HTTPError, wrapping unknown errors as 500s.
func asHTTPError(err error) *HTTPError {
	var httpErr *HTTPError
	if errors.As(err, &httpErr) {
		return httpErr
	}
	return ErrInternal.Wrap(err)
}

// WriteError writes err to w as an RFC 9457 problem+json response, logging the cause of any
// 5xx response.
func WriteError(w http.ResponseWriter, err error) {
	httpErr := asHTTPError(err)

	if pkgLogger != nil && httpErr.Status >= http.StatusInternalServerError {
		pkgLogger.Error("request failed with server error",
			zap.Int("status", httpErr.Status),
			zap.Error(httpErr.cause),
		)
	}

	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(httpErr.Status)
	_ = json.NewEncoder(w).Encode(httpErr)
}
