"""Redis-compatible WGS84 geohash encoding, decoding, Haversine distance, and radius search."""

from __future__ import annotations

import math

MIN_LAT = -85.05112878
MAX_LAT = 85.05112878
MIN_LON = -180.0
MAX_LON = 180.0

LAT_RANGE = MAX_LAT - MIN_LAT
LON_RANGE = MAX_LON - MIN_LON

EARTH_RADIUS_M = 6372797.560856
STEP = 1 << 26  # 26 bits per axis -> 52-bit geohash score

UNIT_FACTORS = {
    "m": 1.0,
    "km": 1000.0,
    "mi": 1609.34,
    "ft": 0.3048,
}


def validate_coords(lon: float, lat: float) -> bool:
    return MIN_LON <= lon <= MAX_LON and MIN_LAT <= lat <= MAX_LAT


def _spread_int32_to_int64(v: int) -> int:
    v &= 0xFFFFFFFF
    v = (v | (v << 16)) & 0x0000FFFF0000FFFF
    v = (v | (v << 8)) & 0x00FF00FF00FF00FF
    v = (v | (v << 4)) & 0x0F0F0F0F0F0F0F0F
    v = (v | (v << 2)) & 0x3333333333333333
    v = (v | (v << 1)) & 0x5555555555555555
    return v


def _compact_int64_to_int32(v: int) -> int:
    v &= 0x5555555555555555
    v = (v | (v >> 1)) & 0x3333333333333333
    v = (v | (v >> 2)) & 0x0F0F0F0F0F0F0F0F
    v = (v | (v >> 4)) & 0x00FF00FF00FF00FF
    v = (v | (v >> 8)) & 0x0000FFFF0000FFFF
    v = (v | (v >> 16)) & 0x00000000FFFFFFFF
    return v


def encode_geohash(lon: float, lat: float) -> int:
    """Encode (lon, lat) into Redis's 52-bit integer geohash score."""
    norm_lat = (lat - MIN_LAT) / LAT_RANGE
    norm_lon = (lon - MIN_LON) / LON_RANGE
    lat_int = int(norm_lat * STEP)
    lon_int = int(norm_lon * STEP)
    if lat_int >= STEP:
        lat_int = STEP - 1
    if lon_int >= STEP:
        lon_int = STEP - 1
    return _spread_int32_to_int64(lat_int) | (_spread_int32_to_int64(lon_int) << 1)


def decode_geohash(code: int) -> tuple[float, float]:
    """Decode a 52-bit Redis geohash integer back into (lon, lat)."""
    code_int = int(code)
    lat_int = _compact_int64_to_int32(code_int)
    lon_int = _compact_int64_to_int32(code_int >> 1)

    grid_lat_min = MIN_LAT + (LAT_RANGE * (lat_int / STEP))
    grid_lat_max = MIN_LAT + (LAT_RANGE * ((lat_int + 1) / STEP))
    grid_lon_min = MIN_LON + (LON_RANGE * (lon_int / STEP))
    grid_lon_max = MIN_LON + (LON_RANGE * ((lon_int + 1) / STEP))

    lat = (grid_lat_min + grid_lat_max) / 2.0
    lon = (grid_lon_min + grid_lon_max) / 2.0
    return lon, lat


def distance_m(lon1: float, lat1: float, lon2: float, lat2: float) -> float:
    """Haversine great-circle distance in meters using Redis's Earth radius."""
    lat1r = math.radians(lat1)
    lat2r = math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2.0) ** 2
        + math.cos(lat1r) * math.cos(lat2r) * math.sin(dlon / 2.0) ** 2
    )
    return 2.0 * EARTH_RADIUS_M * math.asin(min(1.0, math.sqrt(a)))


def convert_distance(meters: float, unit: str) -> float:
    factor = UNIT_FACTORS.get(unit.lower())
    if factor is None:
        raise ValueError(f"unsupported unit provided. please use M, KM, FT, MI")
    return meters / factor
