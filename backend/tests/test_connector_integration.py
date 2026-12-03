"""The two connector endpoints: the link, and how the outing ended."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import parse_qs, urlparse

import pytest
import sqlalchemy as sa
from app.core.config import get_settings
from app.services.connector.router import LIMIT
from tests.test_outings_session_integration import URL, _later, api  # noqa: F401

pytestmark = pytest.mark.integration
START, OUTINGS = "/api/v1/connector/start", "/api/v1/connector/outings"
DAY = (datetime.now(ZoneInfo("Asia/Riyadh")) + timedelta(days=2)).strftime("%Y-%m-%d")
WHEN = f"{DAY}T20:30"


@pytest.fixture(autouse=True)
def web(monkeypatch):
    LIMIT.reset()
    monkeypatch.setenv("WEB_BASE_URL", "https://thouq.example/")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _link(client, district="العليا"):
    body = client.get(START, params={"district": district, "when": WHEN}).json()
    assert body["ok"], body
    return body["ref"], {k: v[0] for k, v in parse_qs(urlparse(body["url"]).query).items()}


@pytest.mark.parametrize("name", ["العليا", "حي العليا", "عليا", "Al Olaya", "al olaya"])
def test_the_link_is_filled_in_and_creates_nothing(api, name):  # noqa: F811
    client, _, conn = api
    before = conn.execute(sa.text("SELECT count(*) FROM outings")).scalar()
    ref, q = _link(client, name)
    assert len(ref) == 22 and q["connectorRef"] == ref
    assert q["district"] == "00100001141" and q["districtName"] == "العليا"
    assert (q["date"], q["time"]) == (DAY, "20:30")
    assert conn.execute(sa.text("SELECT count(*) FROM outings")).scalar() == before
    assert client.get(f"{OUTINGS}/{ref}").json() == {"ok": True, "stage": "not_created"}


def test_a_wrong_district_or_time_says_how_to_fix_it(api):  # noqa: F811
    client, _, _ = api
    bad = client.get(START, params={"district": "العلياا", "when": WHEN}).json()
    assert bad["ok"] is False and "العليا" in bad["closest"]
    assert client.get(START, params={"district": "العليا", "when": "bukra"}).json()["ok"] is False


def test_the_outing_is_linked_once_and_shows_no_person(api):  # noqa: F811
    client, user, _ = api
    ref, q = _link(client)
    body = {"name": "عشاء", "starts_at": _later(days=2), "district": q["district"], "connector_ref": ref}
    _, first = user("Private Name")
    _, second = user()
    linked = client.post(URL, json=body, headers=first)
    assert linked.status_code == 201
    assert linked.json()["connector_linked"] is True
    unlinked = client.post(URL, json=body, headers=second)  # a normal outing, not linked
    assert unlinked.status_code == 201
    assert unlinked.json()["connector_linked"] is False
    r = client.get(f"{OUTINGS}/{ref}")
    s = r.json()
    assert s["stage"] == "invite" and s["people"] == 1 and s["winner"] is None
    assert "Private Name" not in r.text and "phone" not in r.text
    assert client.get(f"{OUTINGS}/ABCD").status_code == 422


@pytest.mark.parametrize("when", ["2020-01-01T20:30", "2099-01-01T20:30", DAY, "2026-02-30T20:30"])
def test_invalid_or_unusable_dates_do_not_issue_links(api, when):
    client, _, _ = api
    body = client.get(START, params={"district": "العليا", "when": when}).json()
    assert body["ok"] is False and "ref" not in body


def test_utc_is_converted_to_riyadh_and_links_are_never_cached(api):
    client, _, _ = api
    first = client.get(START, params={"district": "العليا", "when": f"{DAY}T17:30:00Z"})
    second = client.get(START, params={"district": "العليا", "when": WHEN})
    assert parse_qs(urlparse(first.json()["url"]).query)["time"] == ["20:30"]
    assert first.json()["ref"] != second.json()["ref"]
    assert first.headers["cache-control"] == "no-store"
    assert client.get(f"{OUTINGS}/{first.json()['ref']}").headers["cache-control"] == "no-store"


@pytest.mark.parametrize("origin", ["", "javascript:bad", "http://public.example", "https://example.com/path", "https://u:p@example.com", "https://[broken"])
def test_missing_or_invalid_web_origin_fails_clearly(api, monkeypatch, origin):
    client, _, _ = api
    monkeypatch.setenv("WEB_BASE_URL", origin)
    get_settings.cache_clear()
    response = client.get(START, params={"district": "العليا", "when": WHEN})
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "CONNECTOR_NOT_CONFIGURED"


def test_connector_rate_limit_is_shared_by_both_routes(api, monkeypatch):
    from app.services.connector import router
    from app.core.rate_limit import RateLimiter
    monkeypatch.setattr(router, "LIMIT", RateLimiter(2, 60))
    client, _, _ = api
    ref, _ = _link(client)
    assert client.get(f"{OUTINGS}/{ref}").status_code == 200
    response = client.get(f"{OUTINGS}/{ref}")
    assert response.status_code == 429
    assert response.json()["error"]["retry_after_seconds"] > 0


def test_claim_collision_retries_without_reassigning_the_first_outing(api, monkeypatch):
    from sqlalchemy.orm import Session
    from app.services.outings.router import REF_USED
    client, user, conn = api
    ref, q = _link(client)
    body = {"name": "عشاء", "starts_at": _later(days=2), "district": q["district"], "connector_ref": ref}
    _, headers = user()
    first = client.post(URL, json=body, headers=headers).json()["outing_id"]
    execute = Session.execute

    def stale_lookup(self, statement, params=None, *args, **kwargs):
        # Emulate a stale pre-check; the real UNIQUE constraint still sees the first row.
        if statement is REF_USED:
            params = {"ref": "unused"}
        return execute(self, statement, params, *args, **kwargs)

    monkeypatch.setattr(Session, "execute", stale_lookup)
    second = client.post(URL, json=body, headers=headers)
    assert second.status_code == 201
    assert second.json()["connector_linked"] is False
    rows = conn.execute(sa.text("SELECT id FROM outings WHERE connector_ref = :r"), {"r": ref}).scalars().all()
    assert [str(x) for x in rows] == [first]
    assert second.json()["outing_id"] != first


def test_status_database_failure_uses_the_api_error_contract(api, monkeypatch):
    from app.services.connector import router
    def fail(*args):
        raise sa.exc.OperationalError("test", {}, Exception("offline"))
    monkeypatch.setattr(router, "outing_status", fail)
    client, _, _ = api
    response = client.get(f"{OUTINGS}/{'a' * 22}")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "CONNECTOR_UNAVAILABLE"
