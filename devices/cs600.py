"""
Coospo CS600 device profile:
  - Contiguous zoom interval anchored at 12: 12,12,13,14,14,14
  - Free descriptive filename (<Region>_<Grid>.map)
  - motorway -> trunk; native secondary & tertiary visible at 800m (z=12)
  - track -> unclassified; cycleway -> path; river/stream/canal -> cycleway (blue)
  - Green polygons normalized to natural=wood (area=yes)
"""

import os
from core.devices.base import BaseDeviceProfile, GREEN_MATCH_BLOCK, clamp_zoom
from core.naming import sanitize_folder_name


class CS600DeviceProfile(BaseDeviceProfile):
    code = "CS600"
    display_name = "Coospo CS600"
    folder_name = "Coospo_CS600"
    writer_type = "ram"
    supports_grid_split = True
    supports_linear_waterways = True
    supports_green_areas = True

    def get_zoom_limits(self) -> dict[str, list[str]]:
        return {
            "road_primary": ["12", "13"],
            "road_sec": ["12", "13"],
            "road_local": ["12", "13", "14"],
            "road_trail": ["13", "14"],
            "water_poly": ["12", "13"],
            "waterways": ["12", "13", "14"],
            "green": ["12", "13"],
            "service": ["13", "14"],
        }

    def get_default_zooms(self) -> dict[str, str]:
        return {
            "road_primary": "12",
            "road_sec": "12",
            "road_local": "13",
            "road_trail": "13",
            "water_poly": "12",
            "waterways": "13",
            "green": "12",
            "service": "14",
        }

    def get_note_key(self) -> str:
        return "dev_note_cs600"

    def format_filename(
        self,
        region_name: str,
        label: str,
        min_lat: float,
        min_lon: float,
        max_lat: float,
        max_lon: float,
    ) -> str:
        reg = sanitize_folder_name(region_name) or "CS600_Map"
        return f"{reg}_{label}.map"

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
        tag_path = os.path.join(work_dir, "tag-mapping_CS600.xml")
        trans_path = os.path.join(work_dir, "transform_CS600.xml")

        z_road_primary = clamp_zoom(z_road_primary, 12, 13)
        z_road_sec = clamp_zoom(z_road_sec, 12, 13)
        z_road_local = clamp_zoom(z_road_local, 12, 14)
        z_road_trail = clamp_zoom(z_road_trail, 13, 14)
        zoom_water_poly = clamp_zoom(zoom_water_poly, 12, 13)
        zoom_waterways = clamp_zoom(zoom_waterways, 12, 14)
        zoom_green = clamp_zoom(zoom_green, 12, 13)
        zoom_service = clamp_zoom(zoom_service, 13, 14)

        auto_promote_local = promote_local_to_tertiary or (z_road_local == 12)

        translations = [
            """  <translation>
    <name>CS600 Motorway to Trunk</name>
    <description>Converts ignored motorway tags into trunk</description>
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
    <name>CS600 Track to Gray</name>
    <description>Converts highway=track into unclassified (continuous gray/light-blue)</description>
    <match mode="and">
      <tag k="highway" v="track"/>
    </match>
    <output>
      <copy-unmatched/>
      <tag k="highway" v="unclassified"/>
    </output>
  </translation>""",
            """  <translation>
    <name>CS600 Cycleway to Dotted Path</name>
    <description>Converts cycleway into white dotted path before reusing cycleway for water</description>
    <match mode="and">
      <tag k="highway" v="cycleway"/>
    </match>
    <output>
      <copy-unmatched/>
      <tag k="highway" v="path"/>
    </output>
  </translation>""",
        ]

        if auto_promote_local and z_road_local <= 12:
            translations.append("""  <translation>
    <name>CS600 Promote Local Roads to Tertiary at 800m</name>
    <description>Promotes local/unclassified roads to tertiary so they render at 800m (z=12) in light blue/gray</description>
    <match mode="or">
      <tag k="highway" v="unclassified"/>
      <tag k="highway" v="residential"/>
      <tag k="highway" v="living_street"/>
      <tag k="highway" v="pedestrian"/>
    </match>
    <output>
      <copy-unmatched/>
      <tag k="highway" v="tertiary"/>
    </output>
  </translation>""")

        if opt_waterways:
            translations.append("""  <translation>
    <name>CS600 Linear Water to Blue</name>
    <description>Reuses highway=cycleway to display rivers and streams in blue</description>
    <match mode="or">
      <tag k="waterway" v="river"/>
      <tag k="waterway" v="stream"/>
      <tag k="waterway" v="canal"/>
    </match>
    <output>
      <copy-unmatched/>
      <tag k="highway" v="cycleway"/>
    </output>
  </translation>""")

        if opt_green:
            translations.append(f"""  <translation>
    <name>CS600 Normalize Green Polygons to Wood</name>
    <description>CS600 only renders wood/forest as green blocks; converts all green tags to natural=wood</description>
{GREEN_MATCH_BLOCK}
    <output>
      <copy-unmatched/>
      <tag k="natural" v="wood"/>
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
                way_tags.append(f'    <osm-tag key="highway" value="{v}" zoom-appear="{z_road_primary}" />')
            for v in ("secondary", "secondary_link", "tertiary", "tertiary_link"):
                way_tags.append(f'    <osm-tag key="highway" value="{v}" zoom-appear="{z_road_sec}" />')
            for v in ("unclassified", "residential", "living_street", "pedestrian"):
                way_tags.append(f'    <osm-tag key="highway" value="{v}" zoom-appear="{z_road_local}" />')
            for v in ("path", "footway", "bridleway", "steps"):
                way_tags.append(f'    <osm-tag key="highway" value="{v}" zoom-appear="{z_road_trail}" />')
            if opt_waterways:
                way_tags.append(f'    <osm-tag key="highway" value="cycleway" zoom-appear="{zoom_waterways}" />')
            if opt_service:
                way_tags.append(f'    <osm-tag key="highway" value="service" zoom-appear="{zoom_service}" />')
            if opt_water_poly:
                way_tags.append(f'    <osm-tag key="natural" value="water" zoom-appear="{zoom_water_poly}" />')
                way_tags.append(f'    <osm-tag key="waterway" value="riverbank" zoom-appear="{zoom_water_poly}" />')
            if opt_green:
                way_tags.append(f'    <osm-tag key="natural" value="wood" zoom-appear="{zoom_green}" />')
                way_tags.append(f'    <osm-tag key="landuse" value="forest" zoom-appear="{zoom_green}" />')

            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write(
                '<tag-mapping xmlns="http://mapsforge.org/tag-mapping"\n'
                '             xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"\n'
                '             default-zoom-appear="12"\n'
                '             profile-name="gps-map-studio-cs600">\n\n'
                "  <pois>\n  </pois>\n\n  <ways>\n"
            )
            f.write("\n".join(way_tags) + "\n")
            f.write("  </ways>\n</tag-mapping>\n")

        with open(trans_path, "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write('<translations xmlns="http://openstreetmap.org/osm/0.6">\n')
            f.write("\n".join(translations) + "\n")
            f.write("</translations>\n")

        return tag_path, trans_path, "12,12,13,14,14,14"