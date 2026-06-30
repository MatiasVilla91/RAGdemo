# Rate limits

Harbor enforces rate limits per API key to keep the service stable for everyone.

## Default limits

- Free plan: 60 requests per minute.
- Pro plan: 600 requests per minute.
- Scale plan: 6,000 requests per minute.

Uploads larger than 100 MB count as 5 requests against your limit, because they are more expensive to process.

## Reading the headers

Every response includes the current limit state:

```
X-RateLimit-Limit: 600
X-RateLimit-Remaining: substituted per request
X-RateLimit-Reset: unix timestamp
```

## When you exceed the limit

If you go over, the API returns `429 Too Many Requests` and a `Retry-After` header telling you how many seconds to wait. The recommended client behavior is exponential backoff with jitter. Sustained abuse after repeated 429s can lead to a temporary key suspension.
