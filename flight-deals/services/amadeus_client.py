"""
Amadeus API wrapper.

Free tier limits:
  - Flight Offers Search:  2,000 calls/month
  - Flight Offers Price:   3,000 calls/month

Every method here increments the quota counter before returning results.
"""
import json
import logging
from datetime import date

from amadeus import Client, ResponseError

from config import settings

log = logging.getLogger(__name__)


def _get_amadeus() -> Client:
    return Client(
        client_id=settings.amadeus_client_id,
        client_secret=settings.amadeus_client_secret,
        hostname=settings.amadeus_hostname,
        log_level="warning",
    )


def _increment_quota(api_name: str, db) -> None:
    """Increment the quota counter for today and this month."""
    from datetime import datetime
    from models import ApiQuotaLog

    today = date.today()
    row = db.query(ApiQuotaLog).filter(
        ApiQuotaLog.api_name == api_name,
        ApiQuotaLog.date_bucket == today,
    ).first()

    if row is None:
        row = ApiQuotaLog(
            api_name=api_name,
            calls_today=0,
            calls_this_month=0,
            date_bucket=today,
        )
        db.add(row)

    row.calls_today += 1
    row.calls_this_month += 1
    row.last_call_at = datetime.utcnow()
    db.commit()


def get_monthly_quota_used(api_name: str, db) -> int:
    """Return total calls made this calendar month for the given API."""
    from calendar import monthrange
    from datetime import datetime
    from models import ApiQuotaLog

    now = datetime.utcnow()
    first_of_month = date(now.year, now.month, 1)

    rows = db.query(ApiQuotaLog).filter(
        ApiQuotaLog.api_name == api_name,
        ApiQuotaLog.date_bucket >= first_of_month,
    ).all()

    return sum(r.calls_today for r in rows)


def quota_guard(db) -> bool:
    """Return True if it's safe to make more search calls this month."""
    used = get_monthly_quota_used("amadeus_search", db)
    if used >= 1800:
        log.warning("Amadeus search quota at %d/2000 — suppressing poll cycle", used)
        return False
    return True


def search_flights(
    origin: str,
    destination: str,
    departure_date: date,
    travel_class: str,
    db,
    adults: int = 1,
    max_results: int = 5,
) -> list[dict]:
    """
    Search for the cheapest flight offers on a route/date.

    Returns a list of offer dicts with keys:
        price, currency, airlines, departure_date, itinerary_id, raw
    """
    amadeus = _get_amadeus()
    _increment_quota("amadeus_search", db)

    try:
        response = amadeus.shopping.flight_offers_search.get(
            originLocationCode=origin,
            destinationLocationCode=destination,
            departureDate=departure_date.isoformat(),
            adults=adults,
            travelClass=travel_class,
            max=max_results,
            currencyCode="USD",
        )
    except ResponseError as e:
        log.error("Amadeus search error for %s->%s on %s: %s", origin, destination, departure_date, e)
        return []

    results = []
    for offer in response.data:
        try:
            price = float(offer["price"]["grandTotal"])
            airlines = list({
                seg["carrierCode"]
                for itin in offer["itineraries"]
                for seg in itin["segments"]
            })
            results.append({
                "price": price,
                "currency": offer["price"].get("currency", "USD"),
                "airlines": airlines,
                "departure_date": departure_date,
                "raw": offer,  # kept for confirmation call
            })
        except (KeyError, ValueError) as e:
            log.warning("Could not parse offer: %s", e)
            continue

    log.info("search_flights %s->%s %s: %d offers returned", origin, destination, departure_date, len(results))
    return results


def confirm_price(offer_raw: dict, db) -> float | None:
    """
    Confirm a specific offer's price via the Flight Offers Price endpoint.
    Returns the confirmed price in USD, or None if the offer is no longer available.
    """
    amadeus = _get_amadeus()
    _increment_quota("amadeus_confirm", db)

    try:
        response = amadeus.shopping.flight_offers.pricing.post(
            {"data": {"type": "flight-offers-pricing", "flightOffers": [offer_raw]}}
        )
        confirmed = float(response.data["flightOffers"][0]["price"]["grandTotal"])
        log.info("Price confirmed: $%.2f", confirmed)
        return confirmed
    except (ResponseError, KeyError, ValueError) as e:
        log.warning("Price confirmation failed: %s", e)
        return None
