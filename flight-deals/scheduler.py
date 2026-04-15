"""
APScheduler configuration.

Two jobs:
  1. poll_all_routes  — runs every POLL_INTERVAL_MINUTES
     Scans each active route for price anomalies.

  2. expire_stale_deals — runs every 30 minutes
     Re-checks ACTIVE deals older than 2 hours; marks them CONFIRMED_GONE
     if the price is no longer anomalous.
"""
import asyncio
import logging
from datetime import datetime, timedelta

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from config import settings

log = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def poll_all_routes() -> None:
    """Main polling job: search each active route for price anomalies."""
    from database import SessionLocal
    from models import WatchedRoute
    from services import amadeus_client
    from services.baseline_builder import get_next_departure_date_to_sample
    from services.deal_detector import evaluate_offer

    db = SessionLocal()
    try:
        # Quota guard: abort if we're near the monthly limit
        if not amadeus_client.quota_guard(db):
            return

        routes = db.query(WatchedRoute).filter(WatchedRoute.active == True).all()
        if not routes:
            log.info("No active routes to poll")
            return

        log.info("Polling %d route(s)...", len(routes))

        for route in routes:
            departure_date = get_next_departure_date_to_sample(route)

            offers = amadeus_client.search_flights(
                origin=route.origin,
                destination=route.destination,
                departure_date=departure_date,
                travel_class=route.travel_class,
                db=db,
                max_results=5,
            )

            # Update the route's last-sampled date so next poll advances the window
            route.last_departure_date_sampled = departure_date
            db.commit()

            for offer in offers:
                await evaluate_offer(offer, route, db)

        log.info("Poll cycle complete")

    except Exception as e:
        log.exception("Unexpected error in poll_all_routes: %s", e)
    finally:
        db.close()


async def expire_stale_deals() -> None:
    """
    Re-check ACTIVE deals older than 2 hours.
    If the price is no longer anomalous on re-check, mark as CONFIRMED_GONE
    and send a brief Telegram expiry notice.
    """
    from database import SessionLocal
    from models import Deal
    from services import amadeus_client, notifier
    from services.baseline_builder import compute_baseline

    db = SessionLocal()
    try:
        two_hours_ago = datetime.utcnow() - timedelta(hours=2)
        stale = db.query(Deal).filter(
            Deal.status == "ACTIVE",
            Deal.first_seen_at < two_hours_ago,
        ).all()

        if not stale:
            return

        log.info("Checking %d potentially stale deal(s)...", len(stale))

        for deal in stale:
            # Re-search the route to get fresh prices
            from services.amadeus_client import search_flights
            offers = search_flights(
                origin=deal.origin,
                destination=deal.destination,
                departure_date=deal.departure_date,
                travel_class=deal.travel_class,
                db=db,
                max_results=3,
            )

            if not offers:
                # No results — fare likely gone
                deal.status = "CONFIRMED_GONE"
                db.commit()
                await notifier.send_deal_expired(deal)
                continue

            cheapest = min(offers, key=lambda o: o["price"])
            baseline = compute_baseline(deal.route_id, deal.travel_class, deal.departure_date, db)

            if baseline is None:
                continue

            current_discount = (baseline - cheapest["price"]) / baseline * 100

            if current_discount < settings.soft_threshold_pct:
                log.info("Deal #%d expired (cheapest now $%.2f, %.0f%% off, below threshold)",
                         deal.id, cheapest["price"], current_discount)
                deal.status = "CONFIRMED_GONE"
                db.commit()
                await notifier.send_deal_expired(deal)
            else:
                deal.last_confirmed_at = datetime.utcnow()
                db.commit()
                log.info("Deal #%d still active (cheapest $%.2f, %.0f%% off)",
                         deal.id, cheapest["price"], current_discount)

    except Exception as e:
        log.exception("Unexpected error in expire_stale_deals: %s", e)
    finally:
        db.close()


def start_scheduler() -> None:
    scheduler.add_job(
        poll_all_routes,
        trigger=IntervalTrigger(minutes=settings.poll_interval_minutes),
        id="poll_all_routes",
        replace_existing=True,
        next_run_time=datetime.utcnow(),  # run immediately on startup
    )
    scheduler.add_job(
        expire_stale_deals,
        trigger=IntervalTrigger(minutes=30),
        id="expire_stale_deals",
        replace_existing=True,
    )
    scheduler.start()
    log.info(
        "Scheduler started: polling every %d minutes, expiry check every 30 minutes",
        settings.poll_interval_minutes,
    )
