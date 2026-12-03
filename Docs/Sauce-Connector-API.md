# Sauce connector API

Implementation based on `deployment` commit `5938492`, 3 December 2026. This contract describes the local implementation, not a confirmed production release.

Base path: `/api/v1/connector`. Both endpoints are GET requests without account authentication. The reference is a 128-bit random capability (22 URL-safe characters): keep it private. No API key or WhatsApp identifier is required or stored by Thouq.

## 1. Ask for a link

`GET /start?district=العليا&when=2026-12-05T20:30`

| Query | Meaning |
|---|---|
| `district` | Required district name, Arabic or English, up to 60 characters. Exact normalized matching; unknown names return suggestions instead of selecting a fuzzy match. |
| `when` | Required ISO date and time. A missing offset means Asia/Riyadh. An explicit offset is converted to Riyadh. Seconds are reduced to minute precision. Must be in the future and within 60 days. |

Example successful response (sample reference only):

```json
{
  "ok": true,
  "ref": "AAAAAAAAAAAAAAAAAAAAAA",
  "url": "https://thouq.onrender.com/sessions/new?connectorRef=AAAAAAAAAAAAAAAAAAAAAA&district=00100001141&districtName=%D8%A7%D9%84%D8%B9%D9%84%D9%8A%D8%A7&date=2026-12-05&time=20%3A30"
}
```

Use a future date when testing; the example date is not a permanent test fixture. Each successful call produces a new reference. This GET does not write an outing, participant or pending-link record. Preserve the returned reference in Sauce and send the URL to the user; it is a creation link, not a participant invitation.

Invalid dates or unknown districts return HTTP 200 with `{"ok":false,"error":"..."}`. Unknown districts also include `closest`, an array of Arabic names. Ask the user to clarify; never silently choose a suggested district.

Opening the link only fills the form. The organizer explicitly creates an outing through authenticated `POST /api/v1/outings/session`, adding optional `connector_ref` to its normal `name`, `starts_at`, and `district` body. A used reference keeps its first association; later creations with it become ordinary unlinked outings. A uniqueness constraint handles simultaneous claims.

## 2. Read current progress and result

`GET /outings/{ref}`

The reference must match `[A-Za-z0-9_-]{22}`. An unknown or not-yet-used reference returns:

```json
{"ok":true,"stage":"not_created"}
```

Linked outings return:

```json
{
  "ok": true,
  "stage": "result",
  "people": 3,
  "ready": 3,
  "starts_at": "2026-12-05T20:30:00+03:00",
  "winner": {
    "name_ar": "مطعم توضيحي",
    "name_en": "Example restaurant",
    "district": "العليا",
    "lat": 24.7,
    "lon": 46.7,
    "support_percentage": 100
  },
  "no_winner_reason": null
}
```

| `stage` | Meaning |
|---|---|
| `not_created` | No outing has claimed this reference. |
| `invite` | The organizer created the outing and is inviting companions. |
| `preferences` | Participants are entering preferences and confirming readiness. |
| `voting` | The current round is voting; `winner` remains null. |
| `result` | The round ended. `winner` may be null. |
| `no_match` | The current round found no matching place. |

`people` and `ready` use the existing confirmed-participant/readiness rules. They are counts, not a participant list. `starts_at` reflects the saved outing, including edits made in the form. In `result`, `no_winner_reason` is `no_votes`, `everyone_passed`, or null. Readiness is not voting completion. A retry returns to the current round's progress with `winner: null`; do not keep a previous winner as the current recommendation.

No names of people, phone numbers, personal preferences, allergies, individual votes, guest tokens, account tokens, invitation codes or complete candidate lists are returned. The response is explicitly assembled from allowed fields. There is no independent reference expiry/revocation in this version.

If a restaurant's coordinates have become unavailable, `lat` or `lon` is null;
the winner remains readable. Sauce must verify the location before using it.

## Errors and polling

- HTTP 422: missing/invalid parameters, standard `{"error":{"code":"VALIDATION_ERROR",...}}` envelope.
- HTTP 429: shared limit of 120 connector requests per client per 60 seconds, with `error.retry_after_seconds`. This limiter is per server process; configure a trusted proxy address header before relying on it behind a proxy. Multiple workers do not share this memory.
- HTTP 503 `CONNECTOR_NOT_CONFIGURED`: missing or invalid `WEB_BASE_URL`; requires an HTTPS origin (localhost HTTP is allowed for development).
- HTTP 503 `CONNECTOR_UNAVAILABLE`: database read failed; retry later.

Successful start/status responses send `Cache-Control: no-store`. Poll when the user asks, or at a moderate interval; respect rate limits and transient failures. `not_created` is not proof of an invalid link.

## Deployment boundary

Run migration `0014_connector_ref`, deploy the API, then deploy the frontend. Set `WEB_BASE_URL` to the app origin. No new dependencies are needed.

The repository lists `https://thouq-api.onrender.com/api/v1` as the API base. Confirm the new endpoints there before enabling the integration in Sauce. SMS delivery, an always-available server, the requested eight-second response budget, and a real Sauce/WhatsApp journey still need deployment acceptance. Restaurant opening hours and allergy suitability require separate confirmation; this API does not book or call a restaurant.
