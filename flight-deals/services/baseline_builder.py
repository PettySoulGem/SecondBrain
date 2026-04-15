"""
Historical price baseline computation.

Strategy:
- Group samples by (route_id, departure_month_bucket, travel_class)
- Use median (not mean) — robust against outlier error fares in history
- Require MIN_BASELINE_SAMPLES before activating anomaly detection

The "departure_month_bucket" approach means we don't need exact date matches;
any sample for a flight departing in June 2026 on LHR-JFK informs our June baseline.
"""
import statistics
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from config import settings
from models import PriceSample, WatchedRoute


def compute_baseline(
    route_id: int,
    travel_class: str,
    departure_date,
    db: Session,
    lookback_days: int = 60,
) -> float | None:
    """
    Return the median price for a given route/class/departure-month bucket
    using samples collected over the last `lookback_days`.

    Returns None if insufficient samples exist (anomaly detection stays silent).
    """
    cutoff = datetime.utcnow() - timedelta(days=lookback_days)

    # Month bucket: compare all samples within the same calendar month as departure_date
    month_start = departure_date.replace(day=1)
    if departure_date.month == 12:
        month_end = departure_date.replace(year=departure_date.year + 1, month=1, day=1)
    else:
        month_end = departure_date.replace(month=departure_date.month + 1, day=1)

    samples = db.query(PriceSample).filter(
        PriceSample.route_id == route_id,
        PriceSample.travel_class == travel_class,
        PriceSample.departure_date >= month_start,
        PriceSample.departure_date < month_end,
        PriceSample.sampled_at >= cutoff,
    ).all()

    if len(samples) < settings.min_baseline_samples:
        return None

    prices = [s.price_usd for s in samples]
    return statistics.median(prices)


def has_sufficient_baseline(
    route_id: int,
    travel_class: str,
    departure_date,
    db: Session,
) -> bool:
    """Return True if we have enough samples to detect anomalies for this route/date."""
    return compute_baseline(route_id, travel_class, departure_date, db) is not None


def get_next_departure_date_to_sample(route: WatchedRoute) -> "date":
    """
    Return the next departure date to sample for this route.
    Rotates through the advance_days_min..advance_days_max window week by week,
    so we build baseline data across the full booking horizon.
    """
    from datetime import date, timedelta

    today = date.today()
    window_start = today + timedelta(days=route.advance_days_min)
    window_end = today + timedelta(days=route.advance_days_max)

    if route.last_departure_date_sampled is None:
        return window_start

    # Advance by 7 days from the last sampled date; wrap around if beyond window
    next_date = route.last_departure_date_sampled + timedelta(days=7)
    if next_date > window_end:
        next_date = window_start

    return next_date
