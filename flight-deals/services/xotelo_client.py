"""
Xotelo hotel API client (free, no auth required).
Fetched reactively — only when a flight deal is confirmed, not on a schedule.
"""
import logging
from datetime import date, timedelta

import httpx

log = logging.getLogger(__name__)

XOTELO_BASE = "https://data.xotelo.com/api/list"

# Simple IATA -> city name mapping for common destinations.
# Extend this dict as you add watched routes.
IATA_TO_CITY: dict[str, str] = {
    "JFK": "New York",
    "LGA": "New York",
    "EWR": "New York",
    "LAX": "Los Angeles",
    "SFO": "San Francisco",
    "ORD": "Chicago",
    "MIA": "Miami",
    "LHR": "London",
    "CDG": "Paris",
    "AMS": "Amsterdam",
    "FCO": "Rome",
    "MAD": "Madrid",
    "BCN": "Barcelona",
    "DXB": "Dubai",
    "HND": "Tokyo",
    "NRT": "Tokyo",
    "SIN": "Singapore",
    "BKK": "Bangkok",
    "SYD": "Sydney",
    "MEL": "Melbourne",
    "YYZ": "Toronto",
    "YVR": "Vancouver",
    "GRU": "Sao Paulo",
    "EZE": "Buenos Aires",
    "CPT": "Cape Town",
    "JNB": "Johannesburg",
}


async def fetch_hotel_deals(
    destination_iata: str,
    check_in: date,
    nights: int = 3,
    top_n: int = 3,
) -> list[dict]:
    """
    Fetch the top N hotels by value (price / star rating) at a destination.

    Returns a list of hotel dicts with keys:
        hotel_name, star_rating, price_per_night, currency, hotel_url, source
    """
    city = IATA_TO_CITY.get(destination_iata.upper())
    if not city:
        log.warning("No city mapping for IATA code %s — skipping hotel fetch", destination_iata)
        return []

    check_out = check_in + timedelta(days=nights)

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                XOTELO_BASE,
                params={
                    "chk_in": check_in.isoformat(),
                    "chk_out": check_out.isoformat(),
                    "location": city,
                    "rows": 20,
                },
            )
            resp.raise_for_status()
            data = resp.json()
    except (httpx.HTTPError, ValueError) as e:
        log.error("Xotelo API error for %s: %s", city, e)
        return []

    hotels_raw = data.get("result", {}).get("list", [])

    parsed = []
    for h in hotels_raw:
        try:
            price = float(h.get("rate", 0))
            stars = float(h.get("stars", 0) or 0)
            if price <= 0:
                continue
            parsed.append({
                "hotel_name": h.get("hotel_name", "Unknown Hotel"),
                "star_rating": stars,
                "price_per_night": price,
                "currency": "USD",
                "hotel_url": h.get("url"),
                "source": "xotelo",
                "raw": h,
            })
        except (KeyError, ValueError):
            continue

    # Sort by value: lowest price/star ratio first (most stars per dollar)
    parsed.sort(key=lambda h: h["price_per_night"] / max(h["star_rating"], 1))

    log.info("fetch_hotel_deals %s (%s): %d hotels parsed, returning top %d", destination_iata, city, len(parsed), top_n)
    return parsed[:top_n]
