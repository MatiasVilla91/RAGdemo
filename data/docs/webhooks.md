# Webhooks

Webhooks let Harbor notify your server when something happens, instead of you polling the API. Webhooks are available on the Pro and Scale plans.

## Configuring an endpoint

Register an endpoint with:

```
POST /v1/webhooks
{ "url": "https://your-app.com/harbor", "events": ["object.created", "object.deleted"] }
```

Supported events are `object.created`, `object.deleted`, and `bucket.deleted`.

## Verifying the signature

Every webhook request includes an `X-Harbor-Signature` header — an HMAC-SHA256 of the raw request body, signed with your webhook secret. Always verify this signature before trusting the payload, and reject requests where it doesn't match.

## Retries

If your endpoint doesn't return a `2xx` within 5 seconds, Harbor retries with exponential backoff for up to 24 hours. After that the event is dropped. You can replay dropped events from the dashboard for 7 days.
