# Daily Money Flow — Cloud Backend API Reference

REST API specification that a cloud backend must implement so the Daily Money Flow app can sign in, sync and send data to it. The AWS sample in [`aws/`](aws/README.md) implements it.

This backend is optional. The app also works on its own, or with the three self-hosted routes (`/v1/sync`, `/v1/receipts/parse`, `/v1/assistant/chat`) described in the app's settings.

## Base URL

Endpoint URL generated after deployment.  
Example: `https://your-api-endpoint.example.com/v1`

All paths below are relative to this URL. Requests and responses are UTF-8 JSON unless noted.

## Authentication

Token-based authentication. Use the `accessToken` from the signin response:
```
Authorization: Bearer <accessToken>
```

`GET /info` and `POST /auth/*` need no token. Everything else does.

---

## Server Info

### GET /info

Returns server configuration. No authentication required.

**Response 200:**
```json
{
  "name": "DailyMoneyFlow",
  "version": "0.1.0",
  "signupFields": ["username", "password", "email"],
  "features": ["sync", "ingest", "notification", "review", "mail"],
  "adminCanReadData": true
}
```

- `name`: Display name shown in the app
- `signupFields`: Fields required for signup
- `features`: Enabled features. Possible values: `sync`, `ingest`, `notification`, `review`, `mail`. `mail` is present only when mail receiving is set up.
- `adminCanReadData`: `true` when the owner of the cloud account can read the stored data. The app shows this to the user before signup.

---

## Auth

Same shape as Daily Cloud Photo / Video.

### POST /auth/signup

**Request Body:**
```json
{ "username": "string", "password": "string", "email": "string" }
```

**Response 201:**
```json
{ "message": "User created. Confirmation may be required.", "confirmationRequired": true }
```

### POST /auth/confirm

**Request Body:**
```json
{ "username": "string", "confirmationCode": "string" }
```

**Response 200:** `{ "message": "User confirmed." }`

### POST /auth/signin

**Request Body:**
```json
{ "username": "string", "password": "string" }
```

**Response 200:**
```json
{ "accessToken": "string", "refreshToken": "string", "expiresIn": 3600 }
```

### POST /auth/refresh

**Request Body:** `{ "refreshToken": "string" }`

**Response 200:** `{ "accessToken": "string", "expiresIn": 3600 }`

### POST /auth/forgot-password

**Request Body:** `{ "username": "string" }`

**Response 200:** `{ "message": "Confirmation code sent." }`

### POST /auth/reset-password

**Request Body:**
```json
{ "username": "string", "confirmationCode": "string", "newPassword": "string" }
```

**Response 200:** `{ "message": "Password reset successful." }`

---

## Sync

### GET /sync[?cursor=...]

Returns accounts, transactions and items waiting for review that changed after `cursor`. Omit `cursor` for the first call.

**Response 200:**
```json
{
  "schema_version": 1,
  "accounts": [
    { "id": "cloud-inbox", "name": "クラウド取り込み", "kind": "e_money", "currency": "JPY",
      "balance": 0, "balance_as_of": "2000-01-01T00:00:00+09:00" }
  ],
  "transactions": [
    { "id": "string", "account_id": "cloud-inbox", "date": "2026-12-20", "amount": -1280,
      "description": "セブン-イレブン 渋谷店", "kind": "expense", "status": "posted",
      "posted_at": "2026-12-20T12:34:56+09:00", "sources": ["screenshot"],
      "method_hint": null, "receipt_items": null }
  ],
  "review_items": [
    { "id": "string", "date": "2026-12-20", "amount": -1280, "description": "string",
      "sources": ["notification"], "state": "review", "reason": "string", "candidate_id": "string|null" }
  ],
  "next_cursor": "1766460000000",
  "has_more": false
}
```

- `amount`: Integer yen. Negative = expense, positive = income.
- `kind`: `expense` or `income`, derived from the sign of `amount`.
- `status`: `posted`, or `cancelled` for an item the user discarded after the app may already have received it.
- `review_items[].state`: `review` (needs a check; `reason` says why, `candidate_id` points at a possible duplicate) or `draft` (amount could not be read).
- `next_cursor`: Pass it as `cursor` next time. It is the latest update time in milliseconds, as a string.
- `has_more`: `true` when another call is needed to receive the rest.
- Accounts other than `cloud-inbox` appear when a balance was read from a screenshot (`balance`, `balance_as_of`).

---

## Ingest

Data the user hands over: screenshots, receipts, statements (PDF) and notification text. It is processed in the background.

### POST /ingest/upload-url

Issues a presigned URL for uploading a file directly to object storage.

**Request Body:**
```json
{ "contentType": "image/png", "kind": "screenshot" }
```

- `contentType`: `image/jpeg`, `image/png`, `image/webp` or `application/pdf`
- `kind`: `screenshot` (default), `receipt` or `statement`

**Response 200:**
```json
{ "id": "string", "uploadUrl": "https://...", "contentType": "image/png", "expiresIn": 600, "maxBytes": 10485760 }
```

Upload with `PUT uploadUrl`, sending the same `Content-Type` header, and at most `maxBytes`. Processing starts when the upload finishes. Track it with `GET /ingest/{id}`.

### POST /ingest/notification

Sends the text of a payment notification.

**Request Body:**
```json
{ "app": "string", "title": "string", "text": "string (required)", "postedAt": "2026-12-20T12:34:56+09:00" }
```

**Response 202:** `{ "id": "string" }`

### GET /ingest/{id}

**Response 200:**
```json
{ "id": "string", "kind": "screenshot", "status": "queued", "message": "", "transactionIds": [] }
```

- `status`: `queued`, then `done`, `error` (for example the file is over 10 MB) or `limit` (the monthly job limit was reached). `message` explains `error` and `limit`.
- `transactionIds`: IDs of the transactions or review items created from this input.

---

## Review

### POST /review/{id}

Settles an item from `review_items`.

**Request Body:**
```json
{ "action": "accept", "amount": -1280 }
```

- `action`: `accept` or `discard`
- `amount`: For `accept`. Non-zero integer yen. Defaults to the amount already read.

**Response 200:** `{ "id": "string", "state": "confirmed" }` (`discarded` for `discard`)

---

## Mail (optional)

Available only when the `mail` feature is enabled. Otherwise both calls return `403 FeatureDisabled`.

### GET /mail/status

**Response 200:**
```json
{
  "address": "in-0123456789abcdef0123456789abcdef@mail.example.com",
  "forwardingConfirmation": { "code": "123456", "link": "https://...", "from": "string", "receivedAt": "string" },
  "lastReceivedAt": "string|null"
}
```

- `address`: The user's own forwarding address. Set it as the forwarding target in the mail service.
- `forwardingConfirmation`: The most recent forwarding confirmation mail (for example Gmail's), or `null`.

### POST /mail/rotate

Issues a new address and invalidates the old one.

**Response 200:** `{ "address": "string" }`

---

## Error Responses

```json
{
  "error": { "code": "ErrorCode", "message": "Human readable description" }
}
```

**HTTP Status Codes:**
- 400 — Validation error (`ValidationError`, `InvalidCode`)
- 401 — Authentication error (`Unauthorized`, `NotAuthorized`)
- 403 — Forbidden (`UserNotConfirmed`, `FeatureDisabled`)
- 404 — Resource not found (`NotFound`)
- 409 — Conflict (`UsernameExists`)
- 429 — Too many requests
- 500 — Server error

---

## Data Schema

### Object Storage

Bucket with encryption on, HTTPS only, and automatic deletion of objects after 30 days.

```
users/{userId}/ingest/{kind}/{jobId}.{ext}     uploaded files and notification JSON
mail/{messageId}                               raw mail stored by the mail receiver
```

- `userId`: Auth provider user ID (Cognito sub)
- A new object under `users/` starts background processing.

### Database (DynamoDB)

Single table. Partition key `pk`, sort key `sk`.

| pk | sk | Contents |
|----|----|----------|
| `USER#{userId}` | `TXN#{id}` | Transaction or review item: `date`, `amount`, `merchant`, `state` (`confirmed`, `review`, `draft`, `discarded`), `reason`, `candidate_id`, `sources`, `account_id`, `updated` (ms) |
| `USER#{userId}` | `BAL#{slug}` | Account balance read from an input: `name`, `kind`, `balance`, `as_of`, `updated` |
| `USER#{userId}` | `JOB#{id}` | Processing status: `kind`, `status`, `message`, `txn_ids`, `ttl` |
| `USER#{userId}` | `MAILBOX` | The user's forwarding address and last forwarding confirmation |
| `USER#{userId}` | `USAGE#{yyyymm}` | Number of AI jobs in the month |
| `MAILBOX#{local}` | `META` | Reverse lookup from address to `sub` |
