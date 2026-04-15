from datetime import date, datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models import ApiQuotaLog, Deal, PriceSample, WatchedRoute

router = APIRouter(prefix="/api/stats", tags=["stats"])

AMADEUS_SEARCH_MONTHLY_LIMIT = 2000
AMADEUS_CONFIRM_MONTHLY_LIMIT = 3000


def _monthly_usage(api_name: str, db: Session) -> int:
    now = datetime.utcnow()
    first_of_month = date(now.year, now.month, 1)
    rows = db.query(ApiQuotaLog).filter(
        ApiQuotaLog.api_name == api_name,
        ApiQuotaLog.date_bucket >= first_of_month,
    ).all()
    return sum(r.calls_today for r in rows)


def _last_call_at(api_name: str, db: Session) -> str | None:
    row = db.query(ApiQuotaLog).filter(
        ApiQuotaLog.api_name == api_name,
    ).order_by(ApiQuotaLog.last_call_at.desc()).first()
    if row and row.last_call_at:
        return row.last_call_at.isoformat()
    return None


@router.get("")
def get_stats(db: Session = Depends(get_db)):
    search_used = _monthly_usage("amadeus_search", db)
    confirm_used = _monthly_usage("amadeus_confirm", db)

    active_deals = db.query(Deal).filter(Deal.status == "ACTIVE").count()
    total_deals = db.query(Deal).count()
    total_samples = db.query(PriceSample).count()
    active_routes = db.query(WatchedRoute).filter(WatchedRoute.active == True).count()

    last_poll = _last_call_at("amadeus_search", db)

    return {
        "quota": {
            "amadeus_search": {
                "used": search_used,
                "limit": AMADEUS_SEARCH_MONTHLY_LIMIT,
                "pct": round(search_used / AMADEUS_SEARCH_MONTHLY_LIMIT * 100, 1),
            },
            "amadeus_confirm": {
                "used": confirm_used,
                "limit": AMADEUS_CONFIRM_MONTHLY_LIMIT,
                "pct": round(confirm_used / AMADEUS_CONFIRM_MONTHLY_LIMIT * 100, 1),
            },
        },
        "deals": {
            "active": active_deals,
            "total": total_deals,
        },
        "samples": total_samples,
        "routes": active_routes,
        "last_poll_at": last_poll,
    }
