import json
from datetime import datetime, date

from sqlalchemy import (
    Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, String, Text
)
from sqlalchemy.orm import relationship

from database import Base


class WatchedRoute(Base):
    __tablename__ = "watched_routes"

    id = Column(Integer, primary_key=True, index=True)
    origin = Column(String(3), nullable=False)        # IATA code e.g. "LHR"
    destination = Column(String(3), nullable=False)   # IATA code e.g. "JFK"
    travel_class = Column(String(20), default="ECONOMY")  # ECONOMY | BUSINESS | FIRST
    advance_days_min = Column(Integer, default=7)     # search window start (days from now)
    advance_days_max = Column(Integer, default=90)    # search window end
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Track which departure date we last sampled so we rotate through the window
    last_departure_date_sampled = Column(Date, nullable=True)

    price_samples = relationship("PriceSample", back_populates="route", cascade="all, delete-orphan")
    deals = relationship("Deal", back_populates="route", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<WatchedRoute {self.origin}-{self.destination} ({self.travel_class})>"


class PriceSample(Base):
    """Every price observation. Forms the historical baseline for anomaly detection."""
    __tablename__ = "price_samples"

    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("watched_routes.id"), nullable=False)
    origin = Column(String(3), nullable=False)
    destination = Column(String(3), nullable=False)
    departure_date = Column(Date, nullable=False)
    travel_class = Column(String(20), nullable=False)
    price_usd = Column(Float, nullable=False)
    airline_codes = Column(Text, default="[]")   # JSON array e.g. '["AA","BA"]'
    sampled_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    route = relationship("WatchedRoute", back_populates="price_samples")

    @property
    def airlines(self) -> list:
        return json.loads(self.airline_codes or "[]")


class Deal(Base):
    """A confirmed price anomaly. Created only after Amadeus price confirmation."""
    __tablename__ = "deals"

    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("watched_routes.id"), nullable=False)
    origin = Column(String(3), nullable=False)
    destination = Column(String(3), nullable=False)
    departure_date = Column(Date, nullable=False)
    travel_class = Column(String(20), nullable=False)
    detected_price = Column(Float, nullable=False)
    baseline_price = Column(Float, nullable=False)
    discount_pct = Column(Float, nullable=False)
    airline_codes = Column(Text, default="[]")   # JSON array
    booking_link = Column(Text, nullable=True)

    # ACTIVE | DISMISSED | EXPIRED | CONFIRMED_GONE
    status = Column(String(20), default="ACTIVE", nullable=False)

    first_seen_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_confirmed_at = Column(DateTime, nullable=True)
    notified_at = Column(DateTime, nullable=True)
    dismissed_at = Column(DateTime, nullable=True)

    route = relationship("WatchedRoute", back_populates="deals")
    hotel_deals = relationship("HotelDeal", back_populates="deal", cascade="all, delete-orphan")

    @property
    def airlines(self) -> list:
        return json.loads(self.airline_codes or "[]")

    def __repr__(self):
        return f"<Deal #{self.id} {self.origin}-{self.destination} {self.discount_pct:.0f}% off>"


class HotelDeal(Base):
    """Hotel options linked to a flight deal. Fetched reactively after deal is confirmed."""
    __tablename__ = "hotel_deals"

    id = Column(Integer, primary_key=True, index=True)
    deal_id = Column(Integer, ForeignKey("deals.id"), nullable=False)
    hotel_name = Column(String(255), nullable=False)
    star_rating = Column(Float, nullable=True)
    price_per_night = Column(Float, nullable=False)
    currency = Column(String(3), default="USD")
    check_in_date = Column(Date, nullable=True)
    check_out_date = Column(Date, nullable=True)
    source = Column(String(50), nullable=True)   # "xotelo"
    hotel_url = Column(Text, nullable=True)
    raw_data = Column(Text, nullable=True)        # JSON blob of full API response
    fetched_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    deal = relationship("Deal", back_populates="hotel_deals")


class ApiQuotaLog(Base):
    """Tracks API call counts per day to stay within free tier limits."""
    __tablename__ = "api_quota_log"

    id = Column(Integer, primary_key=True, index=True)
    api_name = Column(String(50), nullable=False)   # "amadeus_search" | "amadeus_confirm" | "xotelo"
    calls_today = Column(Integer, default=0)
    calls_this_month = Column(Integer, default=0)
    last_call_at = Column(DateTime, nullable=True)
    date_bucket = Column(Date, nullable=False)      # calendar day this row covers

    def __repr__(self):
        return f"<ApiQuotaLog {self.api_name} {self.date_bucket}: {self.calls_today} today>"
