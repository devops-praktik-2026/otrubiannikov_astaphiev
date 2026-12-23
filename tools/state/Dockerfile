FROM golang:1.24-bookworm AS builder

# MinIO RELEASE.2025-10-15T17-29-55Z.
RUN CGO_ENABLED=0 go install github.com/minio/minio@v0.0.0-20251015172955-9e49d5e7a648

FROM debian:12-slim

COPY --from=builder /go/bin/minio /usr/local/bin/minio
ENTRYPOINT ["minio"]
