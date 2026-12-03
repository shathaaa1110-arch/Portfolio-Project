"""Read-only voting summaries shared by the member API and the Sauce connector."""
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.services.outings.models import Outing
from app.services.outings.rounds import Round

# Counts only: who liked what stays private. A member "completed" when they answered every suggestion.
PROGRESS_SQL = text("""
    WITH items AS (SELECT count(*) AS n FROM plan_items WHERE round_id = :round),
         answered AS (
             SELECT m.participant_id, count(v.id) AS n
             FROM round_members m
             LEFT JOIN votes v ON v.participant_id = m.participant_id AND NOT v.is_tiebreak
                 AND v.plan_item_id IN (SELECT id FROM plan_items WHERE round_id = :round)
             WHERE m.round_id = :round
             GROUP BY m.participant_id)
    SELECT (SELECT n FROM items) AS items_count,
           count(*) AS members_count,
           count(*) FILTER (WHERE answered.n = (SELECT n FROM items) AND (SELECT n FROM items) > 0) AS completed_count
    FROM answered
""")
# Likes and passes from the round's members only, best first by D09: likes, then the stored rank, then the id.
TALLY_SQL = text("""
    SELECT pi.id, pi.rank, pi.restaurant_id, r.name_ar, r.name_en, r.district, r.maps_url,
           count(v.id) FILTER (WHERE v.liked) AS likes,
           count(v.id) FILTER (WHERE NOT v.liked) AS passes
    FROM plan_items pi
    JOIN restaurants r ON r.id = pi.restaurant_id
    LEFT JOIN votes v ON v.plan_item_id = pi.id AND NOT v.is_tiebreak
        AND v.participant_id IN (SELECT participant_id FROM round_members WHERE round_id = :round)
    WHERE pi.round_id = :round
    GROUP BY pi.id, r.id
    ORDER BY likes DESC, pi.rank, pi.id
""")


def progress(db: Session, rnd: Round) -> dict:
    row = db.execute(PROGRESS_SQL, {"round": rnd.id}).one()
    return {"items_count": row.items_count, "members_count": row.members_count,
            "completed_count": row.completed_count}


def read_result(db: Session, outing: Outing, rnd: Round) -> dict:
    tally = db.execute(TALLY_SQL, {"round": rnd.id}).all()
    counts = progress(db, rnd)
    members = counts["members_count"]

    def support(likes: int) -> int:
        return round(likes * 100 / members) if members else 0

    top = tally[0] if tally and tally[0].likes > 0 else None
    no_winner_reason = None
    if top is None:
        no_winner_reason = "everyone_passed" if any(t.passes for t in tally) else "no_votes"
    return {
        "outing_id": str(outing.id),
        "status": outing.status,
        "round_id": str(rnd.id),
        "winner": None if top is None else {
            "plan_item_id": str(top.id), "restaurant_id": top.restaurant_id, "name_ar": top.name_ar,
            "name_en": top.name_en, "district": top.district, "maps_url": top.maps_url,
            "likes": top.likes, "support_percentage": support(top.likes),
        },
        "no_winner_reason": no_winner_reason,
        "members_count": members,
        "completed_count": counts["completed_count"],
        "items": [{"plan_item_id": str(t.id), "rank": t.rank, "restaurant_id": t.restaurant_id,
                   "name_ar": t.name_ar, "likes": t.likes, "support_percentage": support(t.likes)}
                  for t in tally],
    }

