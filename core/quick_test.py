"""
Zonal calibration test generator (Zones A, B, C + .txt answer key) and
fast PBF radius micro-crop helper for rapid on-device verification.
"""

import math
import os
from xml.sax.saxutils import escape


SCALE_PRESETS: dict[str, dict[str, float]] = {
    "medium": {"length_m": 1200.0, "step_m": 135.0, "poly_m": 180.0, "pad_m": 400.0},
    "macro": {"length_m": 4500.0, "step_m": 650.0, "poly_m": 1200.0, "pad_m": 1500.0},
    "close": {"length_m": 360.0, "step_m": 28.0, "poly_m": 65.0, "pad_m": 200.0},
}

FULL_HIGHWAY_TAGS: list[tuple[str, str]] = [
    ("highway", "motorway"),
    ("highway", "motorway_link"),
    ("highway", "trunk"),
    ("highway", "trunk_link"),
    ("highway", "primary"),
    ("highway", "primary_link"),
    ("highway", "secondary"),
    ("highway", "secondary_link"),
    ("highway", "tertiary"),
    ("highway", "tertiary_link"),
    ("highway", "unclassified"),
    ("highway", "residential"),
    ("highway", "living_street"),
    ("highway", "pedestrian"),
    ("highway", "service"),
    ("highway", "road"),
    ("highway", "track"),
    ("highway", "cycleway"),
    ("highway", "path"),
    ("highway", "footway"),
    ("highway", "bridleway"),
    ("highway", "steps"),
]

FULL_LINEAR_TAGS: list[tuple[str, str]] = [
    ("waterway", "river"),
    ("waterway", "riverbank"),
    ("waterway", "stream"),
    ("waterway", "canal"),
    ("waterway", "drain"),
    ("natural", "coastline"),
    ("railway", "rail"),
    ("barrier", "wall"),
    ("barrier", "fence"),
]

FULL_POLYGON_TAGS: list[tuple[str, str]] = [
    ("natural", "water"),
    ("natural", "wood"),
    ("landuse", "forest"),
    ("natural", "scrub"),
    ("natural", "grassland"),
    ("landuse", "grass"),
    ("landuse", "meadow"),
    ("landuse", "farmland"),
    ("landuse", "residential"),
    ("landuse", "reservoir"),
    ("leisure", "park"),
    ("leisure", "nature_reserve"),
]


def meters_to_dlat(meters: float) -> float:
    return meters / 111_320.0


def meters_to_dlon(meters: float, lat: float) -> float:
    return meters / (111_320.0 * max(0.2, math.cos(math.radians(lat))))


def build_radius_bbox(center_lat: float, center_lon: float, radius_km: float) -> tuple[float, float, float, float]:
    r_m = max(300.0, radius_km * 1000.0)
    dlat = meters_to_dlat(r_m)
    dlon = meters_to_dlon(r_m, center_lat)
    return (center_lat - dlat, center_lon - dlon, center_lat + dlat, center_lon + dlon)


def generate_synthetic_test_osm(
    work_dir: str,
    center_lat: float,
    center_lon: float,
    scale_preset: str = "medium",
    device_code: str = "CS600",
    include_water_poly: bool = True,
    include_waterways: bool = True,
    include_green: bool = True,
    include_service: bool = True,
) -> tuple[str, str, tuple[float, float, float, float]]:
    """
    Generates a full zonal synthetic .osm calibration map (Zone A West: highways;
    Zone B North-East: waterways/linear features; Zone C South-East: area polygons)
    and writes a companion .txt answer key mapping every code (A01, B01, C01...)
    to its exact coordinates and OSM tag.
    """
    cfg = SCALE_PRESETS.get(scale_preset, SCALE_PRESETS["medium"])
    length_m = cfg["length_m"]
    step_m = cfg["step_m"]
    poly_m = cfg["poly_m"]
    pad_m = cfg["pad_m"]

    nodes: list[str] = []
    ways: list[str] = []
    guide_lines: list[str] = [
        f"GPS Map Studio — Zonal Calibration Key ({device_code} | {scale_preset.upper()})",
        f"Center: {center_lat:.6f}, {center_lon:.6f}",
        "-" * 72,
    ]
    all_lats: list[float] = [center_lat]
    all_lons: list[float] = [center_lon]

    nid = 1
    wid = 1
    ts = "2026-12-05T00:00:00Z"

    def add_node(lat: float, lon: float) -> int:
        nonlocal nid
        cur = nid
        nid += 1
        all_lats.append(lat)
        all_lons.append(lon)
        nodes.append(f'  <node id="{cur}" version="1" timestamp="{ts}" lat="{lat:.6f}" lon="{lon:.6f}"/>')
        return cur

    def add_line(c_lat: float, c_lon: float, tags: list[tuple[str, str]], code_lbl: str):
        nonlocal wid
        half_dlon = meters_to_dlon(length_m / 2.0, c_lat)
        nids = [
            add_node(c_lat, c_lon - half_dlon + (2.0 * half_dlon) * (i / 4.0))
            for i in range(5)
        ]
        cur_w = wid
        wid += 1
        nds_xml = "\n".join(f'    <nd ref="{n}"/>' for n in nids)
        tag_xml = "\n".join(f'    <tag k="{escape(k)}" v="{escape(v)}"/>' for k, v in tags)
        ways.append(
            f'  <way id="{cur_w}" version="1" timestamp="{ts}">\n'
            f'{nds_xml}\n'
            f'{tag_xml}\n'
            f'    <tag k="name" v="{escape(code_lbl)}"/>\n'
            f'  </way>'
        )
        tag_desc = ", ".join(f"{k}={v}" for k, v in tags)
        guide_lines.append(f"{code_lbl:<26} | lat={c_lat:.6f}, lon={c_lon:.6f} | {tag_desc}")

    def add_box(c_lat: float, c_lon: float, tags: list[tuple[str, str]], code_lbl: str):
        nonlocal wid
        dlat = meters_to_dlat(poly_m / 2.0)
        dlon = meters_to_dlon(poly_m / 2.0, c_lat)
        n1 = add_node(c_lat - dlat, c_lon - dlon)
        n2 = add_node(c_lat - dlat, c_lon + dlon)
        n3 = add_node(c_lat + dlat, c_lon + dlon)
        n4 = add_node(c_lat + dlat, c_lon - dlon)
        cur_w = wid
        wid += 1
        tag_xml = "\n".join(f'    <tag k="{escape(k)}" v="{escape(v)}"/>' for k, v in tags)
        ways.append(
            f'  <way id="{cur_w}" version="1" timestamp="{ts}">\n'
            f'    <nd ref="{n1}"/>\n'
            f'    <nd ref="{n2}"/>\n'
            f'    <nd ref="{n3}"/>\n'
            f'    <nd ref="{n4}"/>\n'
            f'    <nd ref="{n1}"/>\n'
            f'    <tag k="area" v="yes"/>\n'
            f'{tag_xml}\n'
            f'    <tag k="name" v="{escape(code_lbl)}"/>\n'
            f'  </way>'
        )
        tag_desc = ", ".join(f"{k}={v}" for k, v in tags)
        guide_lines.append(f"{code_lbl:<26} | lat={c_lat:.6f}, lon={c_lon:.6f} | {tag_desc}")

    west_lon = center_lon - meters_to_dlon(length_m * 0.65, center_lat)
    east_lon = center_lon + meters_to_dlon(length_m * 0.65, center_lat)

    # Zone A (West): Complete highway hierarchy North -> South
    hw_list = [t for t in FULL_HIGHWAY_TAGS if include_service or t[1] != "service"]
    start_north = center_lat + meters_to_dlat((len(hw_list) / 2.0) * step_m)
    guide_lines.append("=== ZONA A (OESTE): VIAS highway=* ===")
    for idx, (k, v) in enumerate(hw_list, start=1):
        lat_i = start_north - meters_to_dlat(idx * step_m)
        add_line(lat_i, west_lon, [(k, v)], f"A{idx:02d}:{v}")

    # Zone B (North-East): Linear waterways, rail & barriers
    if include_waterways:
        guide_lines.append("\n=== ZONA B (LESTE SUPERIOR): LINEAR / AGUA / OUTROS ===")
        for idx, (k, v) in enumerate(FULL_LINEAR_TAGS, start=1):
            lat_i = start_north - meters_to_dlat(idx * step_m)
            add_line(lat_i, east_lon, [(k, v)], f"B{idx:02d}:{v}")

    # Zone C (South-East): Closed area polygons
    poly_list: list[tuple[str, str]] = []
    for k, v in FULL_POLYGON_TAGS:
        if k == "natural" and v == "water" and not include_water_poly:
            continue
        if k != "natural" or v != "water":
            if not include_green:
                continue
        poly_list.append((k, v))

    if poly_list:
        guide_lines.append("\n=== ZONA C (LESTE INFERIOR): POLIGONOS area=yes ===")
        poly_step = poly_m * 1.45
        for idx, (k, v) in enumerate(poly_list, start=1):
            col = (idx - 1) % 2
            row = (idx - 1) // 2
            c_lat = center_lat - meters_to_dlat(step_m + row * poly_step)
            c_lon = east_lon + meters_to_dlon((col - 0.5) * poly_step, center_lat)
            add_box(c_lat, c_lon, [(k, v)], f"C{idx:02d}:{v}")

    extra_deg = 1.5 if device_code == "NAV_PRO" else 0.0
    pad_lat = meters_to_dlat(pad_m) + extra_deg
    pad_lon = meters_to_dlon(pad_m, center_lat) + extra_deg
    min_lat = max(-85.05112878, min(all_lats) - pad_lat)
    max_lat = min(85.05112878, max(all_lats) + pad_lat)
    min_lon = max(-180.0, min(all_lons) - pad_lon)
    max_lon = min(180.0, max(all_lons) + pad_lon)

    osm_path = os.path.join(work_dir, f"calibration_{device_code.lower()}_{scale_preset}.osm")
    txt_path = os.path.join(work_dir, f"calibration_{device_code.lower()}_{scale_preset}_key.txt")

    with open(osm_path, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write('<osm version="0.6" generator="gps-map-studio-calibration">\n')
        f.write(
            f'  <bounds minlat="{min_lat:.6f}" minlon="{min_lon:.6f}" '
            f'maxlat="{max_lat:.6f}" maxlon="{max_lon:.6f}"/>\n'
        )
        f.write("\n".join(nodes) + "\n")
        f.write("\n".join(ways) + "\n")
        f.write("</osm>\n")

    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(guide_lines) + "\n")

    return osm_path, txt_path, (min_lat, min_lon, max_lat, max_lon)