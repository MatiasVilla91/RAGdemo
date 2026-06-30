# Authentication

Harbor uses API keys to authenticate requests. You can create and revoke keys from the dashboard under Settings → API Keys.

## Sending your key

Pass your key in the `Authorization` header as a bearer token on every request:

```
Authorization: Bearer hk_live_xxxxxxxxxxxxxxxx
```

Requests without a valid key return `401 Unauthorized`. Never embed a live key in client-side code — use a signed URL or a server-side proxy instead.

## Key types

There are two key prefixes. `hk_live_` keys act on real data and are billed. `hk_test_` keys run against the sandbox, are free, and are isolated from live buckets. Use test keys in CI.

## Rotating keys

To rotate a key, create a new one, deploy it, and then revoke the old key. Revocation is immediate and cannot be undone. Each project can have up to 25 active keys.
