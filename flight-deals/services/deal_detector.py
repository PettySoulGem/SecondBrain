"""
Core deal detection pipeline.

For each flight offer returned from Amadeus:
  1. Store it as a PriceSample (always, regardless of whether it's a deal)
  2. Compute baseline — if insufficient data, skip anomaly check
  3. Check discount threshold
  4. If threshold met: confirm price via Amadeus price endpoint
  5. If still anomalous after confirmation: create Deal, fetch hotels, send Telegram alert
  6. De-duplicate: skip if an ACTIVE deal for same route/date/airline was seen < 6 hours ago
"""
import json
import logging
from datetime import datetime, timedelta, date

from sqlalchemy.orm import Session

from config import settings
from models import Deal, HotelDeal, PriceSample, WatchedRoute
from services.baseline_builder import compute_baseline

log = logging.getLogger(__name__)


def _store_price_sample(offer: dict, route: WatchedRoute, db: Session) -> None:
    sample = PriceSample(
        route_id=route.id,
        origin=route.origin,
        destination=route.destination,
        departure_date=offer["departure_date"],
        travel_class=route.travel_class,
        price_usd=offer["price"],
        airline_codes=json.dumps(offer.get("airlines", [])),
    )
    db.add(sample)
    db.commit()


def _is_duplicate_deal(route: WatchedRoute, departure_date: date, airlines: list, db: Session) -> bool:
    """Return True if an ACTIVE deal for this route/date/airline combo exists from the last 6 hours."""
    six_hours_ago = datetime.utcnow() - timedelta(hours=6)
    existing = db.query(Deal).filter(
        Deal.route_id == route.id,
        Deal.departure_date == departure_date,
        Deal.status == "ACTIVE",
        Deal.first_seen_at >= six_hours_ago,
    ).first()
    return existing is not None


def _create_deal(offer: dict, confirmed_price: float, baseline: float, db: Session, route: WatchedRoute) -> Deal:
    discount_pct = (baseline - confirmed_price) / baseline * 100
    deal = Deal(
        route_id=route.id,
        origin=route.origin,
        destination=route.destination,
        departure_date=offer["departure_date"],
        travel_class=route.travel_class,
        detected_price=confirmed_price,
        baseline_price=baseline,
        discount_pct=discount_pct,
        airline_codes=json.dumps(offer.get("airlines", [])),
        status="ACTIVE",
        first_seen_at=datetime.utcnow(),
    )
    db.add(deal)
    db.commit()
    db.refresh(deal)
    log.info("Created deal #%d: %s->%s %.0f%% off ($%.2f vs $%.2f baseline)",
             deal.id, route.origin, route.destination, discount_pct, confirmed_price, baseline)
    return deal


async def _attach_hotel_deals(deal: Deal, db: Session) -> list[dict]:
    from services.xotelo_client import fetch_hotel_deals
    hotels = await fetch_hotel_deals(deal.destination, deal.departure_date)
    for h in hotels:
        hotel_deal = HotelDeal(
            deal_id=deal.id,
            hotel_name=h["hotel_name"],
            star_rating=h.get("star_rating"),
            price_per_night=h["price_per_night"],
            currency=h.get("currency", "USD"),
            check_in_date=deal.departure_date,
            source=h.get("source"),
            hotel_url=h.get("hotel_url"),
            raw_data=json.dumps(h.get("raw", {})),
        )
        db.add(hotel_deal)
    db.commit()
    return hotels


async def evaluate_offer(offer: dict, route: WatchedRoute, db: Session) -> None:
    """
    Evaluate a single flight offer for deal status.
    Always stores a price sample; conditionally creates a deal and fires an alert.
    """
    from services import amadeus_client, notifier

    # Step 1: Always store the price sample for baseline building
    _store_price_sample(offer, route, db)

    # Step 2: Check if we have enough baseline data
    baseline = compute_baseline(
        route_id=route.id,
        travel_class=route.travel_class,
        departure_date=offer["departure_date"],
        db=db,
    )
    if baseline is None:
        log.debug("No sufficient baseline yet for route %s->%s, skipping anomaly check",
                  route.origin, route.destination)
        return

    # Step 3: Check discount threshold
    discount_pct = (baseline - offer["price"]) / baseline * 100
    if discount_pct < settings.soft_threshold_pct:
        return  # Normal price, nothing to do

    log.info(
        "Potential deal: %s->%s on %s — $%.2f vs $%.2f baseline (%.0f%% off)",
        route.origin, route.destination, offer["departure_date"],
        offer["price"], baseline, discount_pct,
    )

    # Step 4: De-duplicate check before burning a confirmation API call
    if _is_duplicate_deal(route, offer["departure_date"], offer.get("airlines", []), db):
        log.info("Skipping duplicate deal for %s->%s on %s", route.origin, route.destination, offer["departure_date"])
        return

    # Step 5: Confirm price via Amadeus price endpoint (costs 1 confirmation call)
    confirmed_price = amadeus_client.confirm_price(offer["raw"], db)
    if confirmed_price is None:
        log.warning("Price confirmation failed — offer may have expired")
        return

    confirmed_discount = (baseline - confirmed_price) / baseline * 100
    if confirmed_discount < settings.soft_threshold_pct:
        # Price changed during confirmation — update sample with real price, no deal
        log.info("Price changed during confirmation: $%.2f -> $%.2f (%.0f%% off, below threshold)",
                 offer["price"], confirmed_price, confirmed_discount)
        _store_price_sample({**offer, "price": confirmed_price}, route, db)
        return

    # Step 6: Real deal confirmed — create DB record
    offer_for_deal = {**offer, "price": confirmed_price}
    deal = _create_deal(offer_for_deal, confirmed_price, baseline, db, route)

    # Step 7: Fetch hotel deals for the destination
    hotels = await _attach_hotel_deals(deal, db)

    # Step 8: Send Telegram alert
    await notifier.send_deal_alert(deal, hotels)
    deal.notified_at = datetime.utcnow()
    db.commit()
