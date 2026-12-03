"""The connector shows the winner with its place, and no person."""
import pytest
import sqlalchemy as sa
from tests.test_plan_generation_integration import api, fresh_limits, secret  # noqa: F401
from tests.test_voting_integration import _answer_all, voting  # noqa: F401
from tests.round_helpers import R
from app.services.connector.router import LIMIT

pytestmark = pytest.mark.integration
OUTINGS = "/api/v1/connector/outings"


@pytest.fixture(autouse=True)
def reset_connector_limit():
    LIMIT.reset()


def test_the_winner_comes_with_its_place(voting):  # noqa: F811
    client, conn, oid, organizer, member, guest, items = voting
    ref = "a" * 22
    conn.execute(sa.text("UPDATE outings SET connector_ref = :r WHERE id = :o"), {"r": ref, "o": oid})
    assert client.get(f"{OUTINGS}/{ref}").json()["stage"] == "voting"
    for who in (organizer, member, guest):
        _answer_all(client, oid, who, items, items[:1])
    s = client.get(f"{OUTINGS}/{ref}").json()
    assert s["stage"] == "result" and s["winner"]["support_percentage"] == 100
    assert s["winner"]["name_ar"] and 24 < s["winner"]["lat"] < 26 and 46 < s["winner"]["lon"] < 47.5
    assert set(s) == {"ok", "stage", "people", "ready", "starts_at", "winner", "no_winner_reason"}
    assert set(s["winner"]) == {"name_ar", "name_en", "district", "lat", "lon", "support_percentage"}
    conn.execute(sa.text("UPDATE restaurants SET latitude = NULL, longitude = NULL"))
    missing_location = client.get(f"{OUTINGS}/{ref}").json()
    assert missing_location["winner"]["lat"] is None and missing_location["winner"]["lon"] is None
    assert missing_location["winner"]["name_ar"] == s["winner"]["name_ar"]


@pytest.mark.parametrize("vote", [False, None])
def test_no_winner_is_explicit_and_retry_hides_the_previous_result(voting, vote):
    client, conn, oid, organizer, member, guest, items = voting
    ref = "b" * 22
    conn.execute(sa.text("UPDATE outings SET connector_ref = :r WHERE id = :o"), {"r": ref, "o": oid})
    if vote is False:
        for who in (organizer, member, guest):
            _answer_all(client, oid, who, items)
    else:
        assert client.post(f"/api/v1/outings/{oid}/end-voting", headers=organizer,
                           json=R(client, oid, organizer)).status_code == 200
    body = client.get(f"{OUTINGS}/{ref}").json()
    assert body["stage"] == "result" and body["winner"] is None
    assert body["no_winner_reason"] == ("everyone_passed" if vote is False else "no_votes")
    assert client.post(f"/api/v1/outings/{oid}/retry", headers=organizer,
                       json=R(client, oid, organizer)).status_code == 200
    current = client.get(f"{OUTINGS}/{ref}").json()
    assert current["stage"] == "preferences" and current["winner"] is None
    assert "no_winner_reason" not in current


def test_no_matching_restaurant_is_a_distinct_stage(voting):
    client, conn, oid, *_ = voting
    ref = "c" * 22
    conn.execute(sa.text("UPDATE outings SET connector_ref = :r WHERE id = :o"), {"r": ref, "o": oid})
    conn.execute(sa.text("UPDATE outing_rounds SET outcome = 'no_matches' WHERE id = "
                         "(SELECT current_round_id FROM outings WHERE id = :o)"), {"o": oid})
    body = client.get(f"{OUTINGS}/{ref}").json()
    assert body["stage"] == "no_match" and body["winner"] is None
