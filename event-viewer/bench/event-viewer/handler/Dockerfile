FROM golang:1.27-alpine AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -trimpath -o /out/handler .

FROM alpine:3.21
RUN apk add --no-cache ca-certificates
COPY --from=build /out/handler /usr/local/bin/handler
ENTRYPOINT ["handler"]
