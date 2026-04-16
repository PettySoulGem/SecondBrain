"""
Telegram notification sender.

Setup (5 minutes):
  1. Message @BotFather on Telegram → /newbot → get your BOT_TOKEN
  2. Send any message to your new bot
  3. Visit https://api.telegram.org/bot<TOKEN>/getUpdates → copy your chat_id
  4. Put both in your .env file
"""
import logging

from telegram import Bot
from telegram.error import TelegramError

from config import settings

log = logging.getLogger(__name__)

_STAR_MAP = {5: "★★★★★", 4: "★★★★", 3: "★★★", 2: "★★", 1: "★", 0: ""}


def _stars(rating: float | None) -> str:
    if rating is None:
        return ""
    full = int(round(rating))
    half = "½" if (rating - full) >= 0.4 else ""
    return _STAR_MAP.get(full, "") + half


async def send_deal_alert(deal, hotels: list[dict]) -> None:
    """Send a formatted Telegram message for a confirmed flight deal."""
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        log.warning("Telegram not configured — skipping notification for deal #%d", deal.id)
        return

    airlines_str = " / ".join(deal.airlines) if deal.airlines else "Unknown"
    departure_str = deal.departure_date.strftime("%b %d %Y (%a)")

    # Build hotel section
    hotel_lines = []
    for h in hotels:
        star_str = _stars(h.get("star_rating") or 0)
        price = h.get("price_per_night", 0)
        name = h.get("hotel_name", "Hotel")
        url = h.get("hotel_url", "")
        line = f"{star_str}  {name}  ${price:.0f}/night"
        if url:
            line += f"\n    {url}"
        hotel_lines.append(line)

    hotel_section = ""
    if hotel_lines:
        dest = deal.destination
        hotel_section = f"\n\n— Hotels near {dest} —\n" + "\n".join(hotel_lines)

    label = "DEAL ALERT" if deal.discount_pct >= settings.hard_threshold_pct else "Notable Deal"

    message = (
        f"✈️ {label} — {deal.discount_pct:.0f}% off\n\n"
        f"{deal.origin} → {deal.destination} | {deal.travel_class.title()} | {airlines_str}\n"
        f"Date: {departure_str}\n"
        f"Price: ${deal.detected_price:.0f}  (median was ~${deal.baseline_price:.0f})"
        f"{hotel_section}\n\n"
        f"Deal #{deal.id} | Detected just now"
    )

    try:
        bot = Bot(token=settings.telegram_bot_token)
        await bot.send_message(
            chat_id=settings.telegram_chat_id,
            text=message,
            disable_web_page_preview=True,
        )
        log.info("Telegram alert sent for deal #%d", deal.id)
    except TelegramError as e:
        log.error("Failed to send Telegram alert for deal #%d: %s", deal.id, e)


async def send_deal_expired(deal) -> None:
    """Send a brief note that a deal has likely expired."""
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        return

    message = (
        f"Deal #{deal.id} ({deal.origin}→{deal.destination}, "
        f"${deal.detected_price:.0f}) has likely expired."
    )

    try:
        bot = Bot(token=settings.telegram_bot_token)
        await bot.send_message(chat_id=settings.telegram_chat_id, text=message)
    except TelegramError as e:
        log.error("Failed to send expiry notice for deal #%d: %s", deal.id, e)
