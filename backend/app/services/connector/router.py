"""What Sauce may ask Thouq: a link that starts an outing, and how the outing ended.

No login. Nothing personal is returned: no names, phones, votes or answers.
The ref is long and random, so nobody can guess another outing.
"""
import difflib
import secrets
import logging
import re
from datetime import datetime
from urllib.parse import urlencode, urlsplit
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, Path, Query, Request, Response
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.errors import ApiError
from app.core.rate_limit import RateLimiter, enforce
from app.services.outings.models import RESULT, Outing, now_utc
from app.services.outings.router import MAX_AHEAD
from app.services.outings.rounds import read_current
from app.services.outings.stages import readiness
from app.services.restaurants.search import normalize
from app.services.voting import read_result

RIYADH = ZoneInfo("Asia/Riyadh")
LIMIT = RateLimiter(limit=120, window_seconds=60)
DISTRICTS = text("SELECT id, name_ar, name_en FROM districts")
PLACE = text("SELECT latitude, longitude FROM restaurants WHERE id = :id")

router = APIRouter(prefix="/connector", tags=["connector"])
logger = logging.getLogger(__name__)


def web_origin() -> str:
    """Fail clearly when deployment has not configured a usable public app origin."""
    origin = get_settings().web_base_url.strip().rstrip("/")
    try:
        url = urlsplit(origin)
        _ = url.port
    except ValueError:
        raise ApiError(503, "CONNECTOR_NOT_CONFIGURED", "Set WEB_BASE_URL to the web app origin.")
    local = url.scheme == "http" and url.hostname in {"localhost", "127.0.0.1"}
    if (not url.hostname or (url.scheme != "https" and not local)
            or url.username or url.password or url.query or url.fragment or url.path):
        raise ApiError(503, "CONNECTOR_NOT_CONFIGURED", "Set WEB_BASE_URL to the web app origin.")
    return origin


def unavailable() -> ApiError:
    return ApiError(503, "CONNECTOR_UNAVAILABLE", "The connector is temporarily unavailable. Try again later.")


@router.get("/start")
def start(request: Request, response: Response, district: str = Query(min_length=1, max_length=60),
          when: str = Query(min_length=1, max_length=35),
          db: Session = Depends(get_db)) -> dict:
    response.headers["Cache-Control"] = "no-store"
    enforce(LIMIT, request)
    origin = web_origin()
    try:
        if not re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", when):
            raise ValueError
        at = datetime.fromisoformat(when)
        at = at.replace(tzinfo=RIYADH) if at.tzinfo is None else at.astimezone(RIYADH)
    except (ValueError, OverflowError):
        return {"ok": False, "error": "Send the Riyadh time like 2026-12-05T20:30."}
    at = at.replace(second=0, microsecond=0)  # the app's form has minute precision
    now = now_utc()
    if not now < at <= now + MAX_AHEAD:
        return {"ok": False, "error": "Choose a future time within the next 60 days."}

    by_name = {}
    try:
        districts = db.execute(DISTRICTS).all()
    except SQLAlchemyError:
        logger.exception("connector district lookup failed")
        raise unavailable()
    for d in districts:
        by_name[normalize(d.name_ar)] = d
        by_name[normalize(d.name_en or d.name_ar)] = d
    wanted = normalize(district).removeprefix("حي ")
    found = by_name.get(wanted) or by_name.get("ال" + wanted)
    if found is None:
        close = difflib.get_close_matches(wanted, by_name, n=3)
        return {"ok": False, "error": "Unknown district. Ask which one is meant.",
                "closest": list(dict.fromkeys(by_name[c].name_ar for c in close))}

    ref = secrets.token_urlsafe(16)
    query = urlencode({"connectorRef": ref, "district": found.id, "districtName": found.name_ar,
                       "date": at.strftime("%Y-%m-%d"), "time": at.strftime("%H:%M")})
    return {"ok": True, "ref": ref, "url": f"{origin}/sessions/new?{query}"}


@router.get("/outings/{ref}")
def status(request: Request, response: Response, ref: str = Path(pattern=r"^[A-Za-z0-9_-]{22}$"),
           db: Session = Depends(get_db)) -> dict:
    response.headers["Cache-Control"] = "no-store"
    enforce(LIMIT, request)
    try:
        return outing_status(db, ref)
    except SQLAlchemyError:
        logger.error("connector status lookup failed")  # do not log SQL parameters containing the private ref
        raise unavailable()


def outing_status(db: Session, ref: str) -> dict:
    # Share-lock the outing while reading its current round. Retry/voting writers use
    # FOR UPDATE, so a response cannot combine one round's state with another's votes.
    outing = db.scalars(select(Outing).where(Outing.connector_ref == ref).with_for_update(read=True)).first()
    if outing is None:
        return {"ok": True, "stage": "not_created"}
    round_ = read_current(db, outing)
    ready, people = readiness(db, outing.id)
    answer = {"ok": True, "stage": "no_match" if round_.ended else outing.status, "people": people,
              "ready": ready, "starts_at": outing.starts_at.astimezone(RIYADH).isoformat(), "winner": None}
    if outing.status == RESULT:
        result = read_result(db, outing, round_)
        win = result["winner"]
        answer["no_winner_reason"] = result["no_winner_reason"]
        if win:
            place = db.execute(PLACE, {"id": win["restaurant_id"]}).one()
            answer["winner"] = {"name_ar": win["name_ar"], "name_en": win["name_en"], "district": win["district"],
                                "lat": float(place.latitude) if place.latitude is not None else None,
                                "lon": float(place.longitude) if place.longitude is not None else None,
                                "support_percentage": win["support_percentage"]}
    return answer
