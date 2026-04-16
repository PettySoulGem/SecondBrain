// Thin wrapper around suncalc. Phase 3 will build the Sun View UI on top.
// Keeping this isolated behind a service module so the screen can be
// swapped for a richer provider (AR overlay, NREL API, etc.) without
// refactoring call sites.

import SunCalc from "suncalc";

export interface SunSnapshot {
  sunrise: Date;
  sunset: Date;
  solarNoon: Date;
  azimuthDeg: number;
  altitudeDeg: number;
}

export function getSunSnapshot(date: Date, lat: number, lng: number): SunSnapshot {
  const times = SunCalc.getTimes(date, lat, lng);
  const position = SunCalc.getPosition(date, lat, lng);
  return {
    sunrise: times.sunrise,
    sunset: times.sunset,
    solarNoon: times.solarNoon,
    azimuthDeg: ((position.azimuth * 180) / Math.PI + 180) % 360,
    altitudeDeg: (position.altitude * 180) / Math.PI,
  };
}
