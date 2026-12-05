"""
iGPSPORT BSC300 / BSC300T device profile:
  - zoom-interval-conf=13,13,13,14,14,14 with type=hd
  - Automatic country + deterministic 4-digit region + Web Mercator Base36 filename
  - motorway -> trunk; path/footway/bridleway/steps -> track (renders white/gray from 400m)
  - Green polygons normalized to landuse=grass (renders green from 400m)
  - Linear waterways disabled (unsupported by BSC300 firmware)
"""

import datetime
import os
from core.devices.base import BaseDeviceProfile, GREEN_MATCH_BLOCK, clamp_zoom
from core.naming import detect_bsc300_region_codes, encode_bsc300_bbox


class BSC300DeviceProfile(BaseDeviceProfile):
    code = "BSC300"
    display_name = "iGPSPORT BSC300 / BSC300T"
    folder_name = "iGPSPORT_BSC300"
    writer_type = "hd"
    supports_grid_split = True
    supports_linear_waterways = False
    supports_green_areas = True

    def get_zoom_limits(self) -> dict[str, list[str]]:
        return {
            "road_primary": ["13"],
            "road_sec": ["13"],
            "road_local": ["13", "14"],
            "road_trail": ["13", "14"],
            "water_poly": ["13", "14"],
            "waterways": ["13"],
            "green": ["13", "14"],
            "service": ["13", "14"],
        }

    def get_default_zooms(self) -> dict[str, str]:
        return {
            "road_primary": "13",
            "road_sec": "13",
            "road_local": "13",
            "road_trail": "13",
            "water_poly": "13",
            "waterways": "13",
            "green": "13",
            "service": "14",
        }

    def get_note_key(self) -> str:
        return "dev_note_bsc300"

    def format_filename(
        self,
        region_name: str,
        label: str,
        min_lat: float,
        min_lon: float,
        max_lat: float,
        max_lon: float,
    ) -> str:
        cc, r4 = detect_bsc300_region_codes(min_lat, min_lon, max_lat, max_lon)
        yymmdd = datetime.date.today().strftime("%y%m%d")
        b36 = encode_bsc300_bbox(min_lat, min_lon, max_lat, max_lon)
        return f"{cc}{r4}{yymmdd}{b36}.map"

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
        tag_path = os.path.join(work_dir, "tag-mapping_BSC300.xml")
        trans_path = os.path.join(work_dir, "transform_BSC300.xml")

        z_road_local = clamp_zoom(z_road_local, 13, 14)
        z_road_trail = clamp_zoom(z_road_trail, 13, 14)
        zoom_water_poly = clamp_zoom(zoom_water_poly, 13, 14)
        zoom_green = clamp_zoom(zoom_green, 13, 14)
        zoom_service = clamp_zoom(zoom_service, 13, 14)

        translations = [
            """  <translation>
    <name>BSC300 Motorway to Trunk</name>
    <description>Converts ignored motorway tags into trunk (yellow)</description>
    <match mode="or">
      <tag k="highway" v="motorway"/>
      <tag k="highway" v="motorway_link"/>
    </match>
    <output>
      <copy-unmatched/>
      <tag k="highway" v="trunk"/>
    </output>
  </translation>""",
            """  <translation>
    <name>BSC300 Trails to Track</name>
    <description>BSC300 ignores path/footway/bridleway/steps; converts them to track</description>
    <match mode="or">
      <tag k="highway" v="path"/>
      <tag k="highway" v="footway"/>
      <tag k="highway" v="bridleway"/>
      <tag k="highway" v="steps"/>
    </match>
    <output>
      <copy-unmatched/>
      <tag k="highway" v="track"/>
    </output>
  </translation>""",
        ]

        if opt_green:
            translations.append(f"""  <translation>
    <name>BSC300 Normalize Green Polygons to Grass</name>
    <description>Converts vegetation/park polygons to landuse=grass rendered from 400m</description>
{GREEN_MATCH_BLOCK}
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
            for v in ("trunk", "trunk_link", "primary", "primary_link"):
                way_tags.append('    <osm-tag key="highway" value="' + v + '" zoom-appear="13" />')
            for v in ("secondary", "secondary_link", "tertiary", "tertiary_link"):
                way_tags.append('    <osm-tag key="highway" value="' + v + '" zoom-appear="13" />')
            for v in ("unclassified", "residential", "road", "living_street", "pedestrian"):
                way_tags.append(f'    <osm-tag key="highway" value="{v}" zoom-appear="{z_road_local}" />')
            for v in ("track", "cycleway"):
                way_tags.append(f'    <osm-tag key="highway" value="{v}" zoom-appear="{z_road_trail}" />')
            if opt_service:
                way_tags.append(f'    <osm-tag key="highway" value="service" zoom-appear="{zoom_service}" />')
            if opt_water_poly:
                way_tags.append(f'    <osm-tag key="natural" value="water" zoom-appear="{zoom_water_poly}" />')
            if opt_green:
                way_tags.append(f'    <osm-tag key="landuse" value="grass" zoom-appear="{zoom_green}" />')

            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write(
                '<tag-mapping xmlns="http://mapsforge.org/tag-mapping"\n'
                '             xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"\n'
                '             default-zoom-appear="13"\n'
                '             profile-name="gps-map-studio-bsc300">\n\n'
                "  <pois>\n  </pois>\n\n  <ways>\n"
            )
            f.write("\n".join(way_tags) + "\n")
            f.write("  </ways>\n</tag-mapping>\n")

        with open(trans_path, "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write('<translations xmlns="http://openstreetmap.org/osm/0.6">\n')
            f.write("\n".join(translations) + "\n")
            f.write("</translations>\n")

        return tag_path, trans_path, "13,13,13,14,14,14"