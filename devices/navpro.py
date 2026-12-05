"""
XOSS NAV Pro device profile:
  - Single zoom interval: 12,0,16 (supports 1.6km and 800m down to 50m)
  - Strict Level-5 Quadkey filename (<quadkey>.map, e.g., 21013.map)
  - Snaps/groups tiles by exact Z5 Quadkey cells with NO sub-quadrant splitting
    (prevents duplicate/overlapping files on NAV Pro firmware)
  - Native blue waterway=river (stream/canal -> river) & native green vegetation blocks
"""

import math
import os
from core.devices.base import BaseDeviceProfile, clamp_zoom
from core.naming import latlon_to_quadkey


def _quadkey_z5_bounds(tile_x: int, tile_y: int, level: int = 5) -> tuple[float, float, float, float]:
    """Returns (min_lat, min_lon, max_lat, max_lon) for a Web Mercator tile at `level`."""
    n = 1 << level
    min_lon = tile_x / n * 360.0 - 180.0
    max_lon = (tile_x + 1) / n * 360.0 - 180.0

    def y_to_lat(ty: int) -> float:
        merc_y = math.pi * (1.0 - 2.0 * ty / n)
        return math.degrees(math.atan(math.sinh(merc_y)))

    max_lat = y_to_lat(tile_y)
    min_lat = y_to_lat(tile_y + 1)
    return (min_lat, min_lon, max_lat, max_lon)


def _latlon_to_tile_xy(lat: float, lon: float, level: int = 5) -> tuple[int, int]:
    lat_c = max(min(lat, 85.05112878), -85.05112878)
    sin_lat = math.sin(math.radians(lat_c))
    x = (lon + 180.0) / 360.0
    y = 0.5 - math.log((1.0 + sin_lat) / (1.0 - sin_lat)) / (4.0 * math.pi)
    n = 1 << level
    tx = min(max(int(x * n), 0), n - 1)
    ty = min(max(int(y * n), 0), n - 1)
    return tx, ty


class NavProDeviceProfile(BaseDeviceProfile):
    code = "NAV_PRO"
    display_name = "XOSS NAV Pro"
    folder_name = "XOSS_NAV_Pro"
    writer_type = "ram"
    supports_grid_split = False
    supports_linear_waterways = True
    supports_green_areas = True

    def get_zoom_limits(self) -> dict[str, list[str]]:
        return {
            "road_primary": ["12", "13", "14"],
            "road_sec": ["12", "13", "14"],
            "road_local": ["12", "13", "14"],
            "road_trail": ["12", "13", "14"],
            "water_poly": ["12", "13", "14"],
            "waterways": ["12", "13", "14"],
            "green": ["12", "13", "14"],
            "service": ["13", "14"],
        }

    def get_default_zooms(self) -> dict[str, str]:
        return {
            "road_primary": "12",
            "road_sec": "12",
            "road_local": "13",
            "road_trail": "13",
            "water_poly": "12",
            "waterways": "12",
            "green": "12",
            "service": "14",
        }

    def get_note_key(self) -> str:
        return "dev_note_navpro"

    def format_filename(
        self,
        region_name: str,
        label: str,
        min_lat: float,
        min_lon: float,
        max_lat: float,
        max_lon: float,
    ) -> str:
        c_lat = (min_lat + max_lat) / 2.0
        c_lon = (min_lon + max_lon) / 2.0
        qk = latlon_to_quadkey(c_lat, c_lon, level=5)
        return f"{qk}.map"

    def build_tiles(
        self,
        min_lat: float,
        min_lon: float,
        max_lat: float,
        max_lon: float,
        rows: int,
        cols: int,
        max_mb: float,
        total_est_mb: float,
        region_name: str,
    ) -> list[dict]:
        """
        Generates exactly one `<quadkey>.map` per intersected Level-5 Quadkey cell,
        avoiding duplicate filenames or overlapping slices on XOSS NAV Pro.
        """
        tx1, ty_north = _latlon_to_tile_xy(max_lat, min_lon, level=5)
        tx2, ty_south = _latlon_to_tile_xy(min_lat, max_lon, level=5)

        x_min, x_max = min(tx1, tx2), max(tx1, tx2)
        y_min, y_max = min(ty_north, ty_south), max(ty_north, ty_south)

        total_span = max(1e-6, (max_lat - min_lat) * (max_lon - min_lon))
        tiles: list[dict] = []

        for ty in range(y_min, y_max + 1):
            for tx in range(x_min, x_max + 1):
                q_s, q_w, q_n, q_e = _quadkey_z5_bounds(tx, ty, level=5)
                c_s = max(min_lat, q_s)
                c_w = max(min_lon, q_w)
                c_n = min(max_lat, q_n)
                c_e = min(max_lon, q_e)
                if c_s >= c_n or c_w >= c_e:
                    continue

                qk = latlon_to_quadkey((c_s + c_n) / 2.0, (c_w + c_e) / 2.0, level=5)
                cell_area = (c_n - c_s) * (c_e - c_w)
                est_mb = max(0.5, total_est_mb * (cell_area / total_span))
                tiles.append(
                    {
                        "label": f"QK_{qk}",
                        "filename": f"{qk}.map",
                        "min_lat": c_s,
                        "min_lon": c_w,
                        "max_lat": c_n,
                        "max_lon": c_e,
                        "est_mb": est_mb,
                    }
                )
        return tiles

    def generate_xmls(
        self,
        work_dir: str,
        z_road_primary: int,
        z_road_sec: int,
        z_road_local: int,
        z_road_trail: int,
        opt_water_poly: bool,
        zoom_water_poly: int,
        opt_waterways: bool,
        zoom_waterways: int,
        opt_green: bool,
        zoom_green: int,
        opt_service: bool,
        zoom_service: int,
        opt_labels: bool,
        promote_local_to_tertiary: bool = False,
    ) -> tuple[str, str, str]:
        tag_path = os.path.join(work_dir, "tag-mapping_NAV_PRO.xml")
        trans_path = os.path.join(work_dir, "transform_NAV_PRO.xml")

        z_road_primary = clamp_zoom(z_road_primary, 12, 14)
        z_road_sec = clamp_zoom(z_road_sec, 12, 14)
        z_road_local = clamp_zoom(z_road_local, 12, 14)
        z_road_trail = clamp_zoom(z_road_trail, 12, 14)
        zoom_water_poly = clamp_zoom(zoom_water_poly, 12, 14)
        zoom_waterways = clamp_zoom(zoom_waterways, 12, 14)
        zoom_green = clamp_zoom(zoom_green, 12, 14)
        zoom_service = clamp_zoom(zoom_service, 13, 14)

        translations: list[str] = []
        if opt_waterways:
            translations.append("""  <translation>
    <name>NAV Pro Streams to River</name>
    <description>Maps stream/canal to waterway=river for native blue rendering</description>
    <match mode="or">
      <tag k="waterway" v="stream"/>
      <tag k="waterway" v="canal"/>
    </match>
    <output>
      <copy-unmatched/>
      <tag k="waterway" v="river"/>
    </output>
  </translation>""")

        if opt_green:
            translations.append("""  <translation>
    <name>NAV Pro Extra Vegetation to Grass</name>
    <description>Converts wood/forest/scrub/orchard into native grass polygon</description>
    <match mode="or">
      <tag k="natural" v="wood"/>
      <tag k="natural" v="scrub"/>
      <tag k="natural" v="heath"/>
      <tag k="landuse" v="forest"/>
      <tag k="landuse" v="orchard"/>
      <tag k="landuse" v="vineyard"/>
    </match>
    <output>
      <copy-unmatched/>
      <tag k="landuse" v="grass"/>
      <tag k="area" v="yes"/>
    </output>
  </translation>""")

        if not opt_labels:
            translations.append("""  <translation>
    <name>Strip Optional Road Labels</name>
    <match mode="and">
      <tag k="name" v=".*"/>
    </match>
    <output>
      <copy-unmatched/>
    </output>
  </translation>""")

        with open(tag_path, "w", encoding="utf-8") as f:
            way_tags = []
            for v in ("motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link"):
                way_tags.append(f'    <osm-tag key="highway" value="{v}" zoom-appear="{z_road_primary}" />')
            for v in ("secondary", "secondary_link", "tertiary", "tertiary_link"):
                way_tags.append(f'    <osm-tag key="highway" value="{v}" zoom-appear="{z_road_sec}" />')
            for v in ("unclassified", "residential", "road", "living_street", "pedestrian", "track"):
                way_tags.append(f'    <osm-tag key="highway" value="{v}" zoom-appear="{z_road_local}" />')
            for v in ("cycleway", "path", "footway", "bridleway"):
                way_tags.append(f'    <osm-tag key="highway" value="{v}" zoom-appear="{z_road_trail}" />')
            if opt_service:
                way_tags.append(f'    <osm-tag key="highway" value="service" zoom-appear="{zoom_service}" />')
            if opt_water_poly:
                way_tags.append(f'    <osm-tag key="natural" value="water" zoom-appear="{zoom_water_poly}" />')
            if opt_waterways:
                way_tags.append(f'    <osm-tag key="waterway" value="river" zoom-appear="{zoom_waterways}" />')
            if opt_green:
                for k, v in (
                    ("landuse", "grass"),
                    ("landuse", "meadow"),
                    ("leisure", "park"),
                    ("leisure", "nature_reserve"),
                    ("natural", "grassland"),
                ):
                    way_tags.append(f'    <osm-tag key="{k}" value="{v}" zoom-appear="{zoom_green}" />')

            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write(
                '<tag-mapping xmlns="http://mapsforge.org/tag-mapping"\n'
                '             xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"\n'
                '             default-zoom-appear="12"\n'
                '             profile-name="gps-map-studio-navpro">\n\n'
                "  <pois>\n  </pois>\n\n  <ways>\n"
            )
            f.write("\n".join(way_tags) + "\n")
            f.write("  </ways>\n</tag-mapping>\n")

        with open(trans_path, "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write('<translations xmlns="http://openstreetmap.org/osm/0.6">\n')
            f.write("\n".join(translations) + "\n")
            f.write("</translations>\n")

        return tag_path, trans_path, "12,0,16"