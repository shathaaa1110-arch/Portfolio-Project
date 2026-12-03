# Sauce connector validation — 3 December 2026

Base: `deployment` commit `5938492edbeea77b1304a9e2283d73930e747b57`.
Implementation branch: `codex/sauce-connector`.
These results describe this local change, not a Render deployment or a test inside Sauce.

## Results

| Check | Result |
|---|---|
| Backend suite, Python 3.12 / PostgreSQL 18.4 | **513 passed**, no failures or skips; one dependency deprecation warning |
| Frontend `npm run check` | **161 passed** across the configured suites, plus TypeScript and architecture checks |
| Connector-specific tests | 26 backend tests and 8 frontend tests, included above |
| Expo SDK 58 web export | Passed, static single-page app exported locally |
| Migration from empty local test DB | Reached `0014_connector_ref` |
| Migration preservation/rollback | Scratch-schema test passed: existing rows survive upgrade/downgrade, NULL allowed for ordinary outings, duplicate references rejected |
| Mobile browser, 390 × 844 | Prefilled district/date/time visible; linkage notice and create action readable; no horizontal overflow |
| Invalid URL in browser | Clear Arabic message and disabled creation; no page crash |
| Signed-out create action in browser | Asked for login without creating an outing |
| Browser console | No errors during the observed creation-page checks |
| Whitespace check | `git diff --check` passed |

The first full backend run used PostgreSQL 17 and found two existing assertions
that require PostgreSQL 18's delete-restriction SQLSTATE. Re-running on the
project's documented PostgreSQL 18 version passed. No existing assertion was
weakened to hide that environment mismatch.

## Behaviors covered

- Arabic/English district matching and ambiguous/unknown district suggestions.
- Riyadh time and conversion from UTC; rejection of past, distant, malformed and date-only input.
- Link issuance creates no outing; each call returns a fresh reference.
- Missing/invalid web origin, database failure, malformed references and rate limits.
- `not_created`, linked invitation, voting, winner, no votes, everyone passed, no match and retry to preferences.
- Winner response explicitly contains only allowed place fields. Missing coordinates return null.
- First reference association survives reuse and a simulated stale pre-check that reaches the real PostgreSQL uniqueness constraint.
- Form defaults, edited time, login/resume, malformed or repeated query parameters, and switching to a different Sauce link.
- Ordinary creation sends no reference; successful creation clears the pending draft.

The collision test deterministically simulates the stale read; it is not a load
test with two HTTP clients. Existing round/voting regression tests run with the
shared result reader.

## Local commands

Use the repository's approved **local disposable** `thouq_test` database and
configure `TEST_DATABASE_URL` privately. Do not point these tests at hosted data.

```sh
python database/reset_test_db.py
python -m pytest backend/tests -q
npm run check
cd frontend
EXPO_PUBLIC_API_URL=http://127.0.0.1:8761/api/v1 EXPO_PUBLIC_USE_MOCK=false EXPO_PUBLIC_SESSION_ROUNDS_ENABLED=true npx expo export --platform web --output-dir /tmp/thouq-sauce-web
```

The Python commands above use an environment with `backend/requirements.txt`
installed. The local API preview used `SMS_MODE=mock` and a separate disposable
PostgreSQL container. No real SMS, restaurant booking or outbound Sauce request
was sent.

## Visual evidence

![Prefilled mobile form](qa/sauce-connector/prefilled-mobile.jpg)

![Invalid reference is blocked](qa/sauce-connector/invalid-link-mobile.jpg)

## Still required for production acceptance

- Merge/release review, production migration and API/web deployment.
- Set and verify `WEB_BASE_URL` on the API service.
- Confirm real SMS delivery, host availability and the eight-second response budget.
- Give Sauce the verified deployed API base and run a real organizer/guest journey through Sauce/WhatsApp.
- Confirm the winning place and opening hours before booking; no allergy or booking guarantees were added.

Native-device testing and a full browser login-to-voting journey were not rerun
for this change. Login resume and the complete API voting/result flow were
verified by automated tests; the browser checks above cover the new entry point.
