"""
Geographic encoding and device-specific output filename formatting:
  - Coospo CS600: Descriptive naming (<Region>_<Grid>.map)
  - iGPSPORT BSC300/T: Automatic country & deterministic 4-digit region detection +
    Web Mercator Base36 coordinate encoding (<CC><REG4><YYMMDD><MERC_B36>_<Grid>.map)
  - XOSS NAV Pro: Level-5 Quadkey prefix (<QK5>_<Region>_<Grid>.map)
"""

import datetime
import math
import re
import unicodedata


# Coarse bounding boxes (min_lat, min_lon, max_lat, max_lon, ISO_CC) for automatic country detection
COUNTRY_BBOXES: list[tuple[float, float, float, float, str]] = [
    (-33.76, -73.99, 5.27, -34.79, "BR"),    # Brazil
    (-55.06, -73.57, -21.78, -53.64, "AR"),  # Argentina
    (-55.98, -75.64, -17.50, -66.42, "CL"),  # Chile
    (-4.23, -79.00, 13.39, -66.87, "CO"),    # Colombia
    (-18.35, -81.33, -0.04, -68.65, "PE"),   # Peru
    (-34.98, -58.44, -30.08, -53.09, "UY"),  # Uruguay
    (-27.61, -62.65, -19.29, -54.26, "PY"),  # Paraguay
    (-22.90, -69.64, -9.68, -57.45, "BO"),   # Bolivia
    (-5.01, -81.08, 1.44, -75.19, "EC"),     # Ecuador
    (0.65, -73.38, 12.20, -59.80, "VE"),     # Venezuela
    (14.53, -118.40, 32.72, -86.70, "MX"),   # Mexico
    (24.52, -124.77, 49.38, -66.95, "US"),   # United States
    (41.68, -141.00, 83.11, -52.62, "CA"),   # Canada
    (36.96, -9.50, 42.15, -6.19, "PT"),      # Portugal
    (36.00, -9.30, 43.79, 3.33, "ES"),       # Spain
    (41.33, -5.14, 51.09, 9.56, "FR"),       # France
    (47.27, 5.87, 55.06, 15.04, "DE"),       # Germany
    (36.65, 6.63, 47.09, 18.52, "IT"),       # Italy
    (49.96, -8.18, 60.85, 1.76, "GB"),       # United Kingdom
    (45.82, 5.96, 47.81, 10.49, "CH"),       # Switzerland
    (46.37, 9.53, 49.02, 17.16, "AT"),       # Austria
    (50.75, 3.36, 53.56, 7.23, "NL"),        # Netherlands
    (49.50, 2.55, 51.51, 6.41, "BE"),        # Belgium
    (49.00, 14.12, 54.84, 24.15, "PL"),      # Poland
    (-43.64, 113.34, -10.67, 153.64, "AU"),  # Australia
    (-47.29, 166.43, -34.39, 178.57, "NZ"),  # New Zealand
    (24.25, 122.93, 45.52, 145.82, "JP"),    # Japan
    (33.11, 124.61, 38.61, 130.92, "KR"),    # South Korea
    (18.16, 73.50, 53.56, 134.77, "CN"),     # China
    (21.90, 120.03, 25.30, 122.01, "TW"),    # Taiwan
]


def detect_bsc300_region_codes(
    min_lat: float, min_lon: float, max_lat: float, max_lon: float
) -> tuple[str, str]:
    """
    Automatically infers the 2-letter country code and a deterministic 4-digit
    spatial cell identifier from the bounding box center.
    """
    c_lat = (min_lat + max_lat) / 2.0
    c_lon = (min_lon + max_lon) / 2.0

    # 1. Match smallest containing country bounding box
    best_cc = "XX"
    best_area = float("inf")
    for s, w, n, e, cc in COUNTRY_BBOXES:
        if s <= c_lat <= n and w <= c_lon <= e:
            area = (n - s) * (e - w)
            if area < best_area:
                best_area = area
                best_cc = cc

    # 2. Deterministic 4-digit regional cell ID (2 deg lat x 2 deg lon grid -> 0001..9999)
    lat_idx = int((c_lat + 90.0) / 2.0) % 90      # 0..89
    lon_idx = int((c_lon + 180.0) / 2.0) % 180    # 0..179
    reg_num = ((lat_idx * 100 + (lon_idx % 100)) % 9998) + 1
    reg4 = f"{reg_num:04d}"

    return best_cc, reg4


def sanitize_folder_name(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^A-Za-z0-9_-]+", "_", text.strip())
    return text.strip("_")


def to_base36(value: int, width: int = 3) -> str:
    chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    val = max(0, int(value))
    if val == 0:
        return "0".zfill(width)
    out = []
    while val > 0:
        val, rem = divmod(val, 36)
        out.append(chars[rem])
    return "".join(reversed(out)).rjust(width, "0")[-width:]


def _mercator_y_norm(lat: float) -> float:
    lat_c = max(min(lat, 85.05112878), -85.05112878)
    lat_rad = math.radians(lat_c)
    return (1.0 - math.log(math.tan(lat_rad) + (1.0 / math.cos(lat_rad))) / math.pi) / 2.0


def encode_bsc300_bbox(min_lat: float, min_lon: float, max_lat: float, max_lon: float) -> str:
    """
    Encodes bounding box position and span into the official 12-character Base36
    suffix (<F1><F2><Z1><Z2>) expected by iGPSPORT BSC300 / BSC300T firmware.
    """
    scale_n = 2**14
    f1 = to_base36(math.floor(_mercator_y_norm(max_lat) * scale_n), 3)
    f2 = to_base36(math.floor(((min_lon + 180.0) / 360.0) * scale_n), 3)
    lon_span = max(1, int(round((max_lon - min_lon) * 100)))
    lat_span = max(1, int(round((max_lat - min_lat) * 100)))
    z1 = to_base36(lon_span - 1, 3)
    z2 = to_base36(lat_span, 3)
    return f"{f1}{f2}{z1}{z2}"


def latlon_to_quadkey(lat: float, lon: float, level: int = 5) -> str:
    lat = max(min(lat, 85.05112878), -85.05112878)
    sin_lat = math.sin(math.radians(lat))
    x = (lon + 180.0) / 360.0
    y = 0.5 - math.log((1.0 + sin_lat) / (1.0 - sin_lat)) / (4.0 * math.pi)
    num_tiles = 1 << level
    tile_x = min(max(int(x * num_tiles), 0), num_tiles - 1)
    tile_y = min(max(int(y * num_tiles), 0), num_tiles - 1)

    quadkey = []
    for i in range(level, 0, -1):
        digit = 0
        mask = 1 << (i - 1)
        if (tile_x & mask) != 0:
            digit += 1
        if (tile_y & mask) != 0:
            digit += 2
        quadkey.append(str(digit))
    return "".join(quadkey)


def format_tile_filename(
    device: str,
    region_name: str,
    label: str,
    min_lat: float,
    min_lon: float,
    max_lat: float,
    max_lon: float,
    bsc_country: str = "",
    bsc_reg4: str = "",
) -> str:
    reg = sanitize_folder_name(region_name) or "Map"
    c_lat = (min_lat + max_lat) / 2.0
    c_lon = (min_lon + max_lon) / 2.0

    if device == "BSC300":
        auto_cc, auto_reg4 = detect_bsc300_region_codes(min_lat, min_lon, max_lat, max_lon)
        cc_clean = re.sub(r"[^A-Za-z]", "", bsc_country.upper())[:2]
        r4_clean = re.sub(r"[^0-9A-Za-z]", "", bsc_reg4.upper())[:4]

        cc = cc_clean.ljust(2, "X") if len(cc_clean) == 2 else auto_cc
        r4 = r4_clean.zfill(4) if r4_clean else auto_reg4
        yymmdd = datetime.date.today().strftime("%y%m%d")
        b36 = encode_bsc300_bbox(min_lat, min_lon, max_lat, max_lon)
        return f"{cc}{r4}{yymmdd}{b36}.map"

    if device == "NAV_PRO":
        qk = latlon_to_quadkey(c_lat, c_lon, level=5)
        return f"{qk}.map"

    return f"{reg}_{label}.map"