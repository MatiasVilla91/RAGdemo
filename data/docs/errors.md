# Error codes

Harbor uses standard HTTP status codes. The response body always includes a machine-readable `code` and a human-readable `message`.

## Common codes

- `400 Bad Request` — the request was malformed, e.g. a missing required field.
- `401 Unauthorized` — the API key is missing or invalid.
- `403 Forbidden` — the key is valid but not allowed to perform this action.
- `404 Not Found` — the bucket or object does not exist.
- `409 Conflict` — a bucket with that name already exists.
- `413 Payload Too Large` — the file exceeds the 5 GB single-upload limit; use multipart upload.
- `429 Too Many Requests` — you hit the rate limit; back off and retry after the `Retry-After` delay.
- `500 Internal Server Error` — something went wrong on our side; safe to retry with backoff.

## Idempotency

Write requests accept an `Idempotency-Key` header. If you retry a request with the same key within 24 hours, Harbor returns the original result instead of performing the action twice. This makes retries safe after a `500` or a network timeout.
