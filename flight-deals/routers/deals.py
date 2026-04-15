from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from models import Deal, HotelDeal

router = APIRouter(prefix="/api/deals", tags=["deals"])


class HotelOut(BaseModel):
    id: int
    hotel_name: str
    star_rating: float | None
    price_per_night: float
    currency: str
    hotel_url: str | None
    source: str | None

    model_config = {"from_attributes": True}


class DealOut(BaseModel):
    id: int
    origin: str
    destination: str
    departure_date: str
    travel_class: str
    detected_price: float
    baseline_price: float
    discount_pct: float
    airlines: list[str]
    status: str
    first_seen_at: str
    notified_at: str | None
    hotels: list[HotelOut]

    model_config = {"from_attributes": True}


def _serialize_deal(deal: Deal) -> dict:
    return {
        "id": deal.id,
        "origin": deal.origin,
        "destination": deal.destination,
        "departure_date": deal.departure_date.isoformat(),
        "travel_class": deal.travel_class,
        "detected_price": deal.detected_price,
        "baseline_price": deal.baseline_price,
        "discount_pct": round(deal.discount_pct, 1),
        "airlines": deal.airlines,
        "status": deal.status,
        "first_seen_at": deal.first_seen_at.isoformat(),
        "notified_at": deal.notified_at.isoformat() if deal.notified_at else None,
        "hotels": [
            {
                "id": h.id,
                "hotel_name": h.hotel_name,
                "star_rating": h.star_rating,
                "price_per_night": h.price_per_night,
                "currency": h.currency,
                "hotel_url": h.hotel_url,
                "source": h.source,
            }
            for h in deal.hotel_deals
        ],
    }


@router.get("")
def list_deals(
    status: str = "ACTIVE",
    db: Session = Depends(get_db),
):
    """Return deals filtered by status. Default: ACTIVE only."""
    valid_statuses = {"ACTIVE", "DISMISSED", "CONFIRMED_GONE", "EXPIRED", "ALL"}
    if status.upper() not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"status must be one of {valid_statuses}")

    query = db.query(Deal)
    if status.upper() != "ALL":
        query = query.filter(Deal.status == status.upper())

    deals = query.order_by(Deal.first_seen_at.desc()).limit(100).all()
    return [_serialize_deal(d) for d in deals]


@router.get("/{deal_id}")
def get_deal(deal_id: int, db: Session = Depends(get_db)):
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    return _serialize_deal(deal)


@router.post("/{deal_id}/dismiss")
def dismiss_deal(deal_id: int, db: Session = Depends(get_db)):
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    deal.status = "DISMISSED"
    deal.dismissed_at = datetime.utcnow()
    db.commit()
    return {"ok": True, "deal_id": deal_id, "status": "DISMISSED"}
