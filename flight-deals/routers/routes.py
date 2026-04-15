from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from config import settings
from database import get_db
from models import WatchedRoute

router = APIRouter(prefix="/api/routes", tags=["routes"])


def _require_api_key(x_api_key: str = Header(default="")):
    if x_api_key != settings.dashboard_api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")


class RouteCreate(BaseModel):
    origin: str
    destination: str
    travel_class: str = "ECONOMY"
    advance_days_min: int = 7
    advance_days_max: int = 90


def _serialize(route: WatchedRoute) -> dict:
    return {
        "id": route.id,
        "origin": route.origin.upper(),
        "destination": route.destination.upper(),
        "travel_class": route.travel_class,
        "advance_days_min": route.advance_days_min,
        "advance_days_max": route.advance_days_max,
        "active": route.active,
        "created_at": route.created_at.isoformat(),
    }


@router.get("")
def list_routes(db: Session = Depends(get_db)):
    routes = db.query(WatchedRoute).order_by(WatchedRoute.created_at.desc()).all()
    return [_serialize(r) for r in routes]


@router.post("", dependencies=[Depends(_require_api_key)])
def add_route(body: RouteCreate, db: Session = Depends(get_db)):
    origin = body.origin.strip().upper()
    destination = body.destination.strip().upper()

    if len(origin) != 3 or len(destination) != 3:
        raise HTTPException(status_code=400, detail="origin and destination must be 3-letter IATA codes")

    existing = db.query(WatchedRoute).filter(
        WatchedRoute.origin == origin,
        WatchedRoute.destination == destination,
        WatchedRoute.travel_class == body.travel_class.upper(),
        WatchedRoute.active == True,
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Route already being watched")

    route = WatchedRoute(
        origin=origin,
        destination=destination,
        travel_class=body.travel_class.upper(),
        advance_days_min=body.advance_days_min,
        advance_days_max=body.advance_days_max,
    )
    db.add(route)
    db.commit()
    db.refresh(route)
    return _serialize(route)


@router.delete("/{route_id}", dependencies=[Depends(_require_api_key)])
def deactivate_route(route_id: int, db: Session = Depends(get_db)):
    route = db.query(WatchedRoute).filter(WatchedRoute.id == route_id).first()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    route.active = False
    db.commit()
    return {"ok": True, "route_id": route_id, "active": False}
