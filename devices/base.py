"""
Abstract base class defining the contract for each cycling computer profile.
"""

from abc import ABC, abstractmethod
import math


GREEN_MATCH_BLOCK = """    <match mode="or">
      <tag k="landuse" v="forest"/>
      <tag k="landuse" v="grass"/>
      <tag k="landuse" v="meadow"/>
      <tag k="landuse" v="village_green"/>
      <tag k="landuse" v="recreation_ground"/>
      <tag k="landuse" v="orchard"/>
      <tag k="landuse" v="vineyard"/>
      <tag k="landuse" v="allotments"/>
      <tag k="landuse" v="greenfield"/>
      <tag k="landuse" v="farmland"/>
      <tag k="leisure" v="park"/>
      <tag k="leisure" v="garden"/>
      <tag k="leisure" v="nature_reserve"/>
      <tag k="leisure" v="golf_course"/>
      <tag k="leisure" v="pitch"/>
      <tag k="natural" v="wood"/>
      <tag k="natural" v="scrub"/>
      <tag k="natural" v="grassland"/>
      <tag k="natural" v="heath"/>
      <tag k="natural" v="fell"/>
      <tag k="natural" v="wetland"/>
      <tag k="boundary" v="national_park"/>
      <tag k="boundary" v="protected_area"/>
    </match>"""


def clamp_zoom(val: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, val))


class BaseDeviceProfile(ABC):
    code: str = ""
    display_name: str = ""
    folder_name: str = ""
    writer_type: str = "ram"
    supports_grid_split: bool = True
    supports_linear_waterways: bool = True
    supports_green_areas: bool = True

    @abstractmethod
    def get_zoom_limits(self) -> dict[str, list[str]]:
        ...

    @abstractmethod
    def get_default_zooms(self) -> dict[str, str]:
        ...

    @abstractmethod
    def get_note_key(self) -> str:
        ...

    @abstractmethod
    def format_filename(
        self,
        region_name: str,
        label: str,
        min_lat: float,
        min_lon: float,
        max_lat: float,
        max_lon: float,
    ) -> str:
        ...

    @abstractmethod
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
    ) -> tuple[str, str, str]:
        ...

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
        """Default rectangular grid builder with <max_mb subdivision."""
        dlat = (max_lat - min_lat) / rows
        dlon = (max_lon - min_lon) / cols

        raw_tiles = []
        for r in range(rows):
            for c in range(cols):
                t_max_lat = max_lat - r * dlat
                t_min_lat = max_lat - (r + 1) * dlat
                t_min_lon = min_lon + c * dlon
                t_max_lon = min_lon + (c + 1) * dlon
                est_mb = total_est_mb / (rows * cols)
                raw_tiles.append(
                    {
                        "label": f"L{r+1}C{c+1}",
                        "min_lat": t_min_lat,
                        "min_lon": t_min_lon,
                        "max_lat": t_max_lat,
                        "max_lon": t_max_lon,
                        "est_mb": est_mb,
                    }
                )

        final_tiles = []
        for t in raw_tiles:
            if t["est_mb"] <= max_mb:
                final_tiles.append(t)
            else:
                n_parts = math.ceil(t["est_mb"] / max_mb)
                sub_cols = math.ceil(math.sqrt(n_parts))
                sub_rows = math.ceil(n_parts / sub_cols)
                sdlat = (t["max_lat"] - t["min_lat"]) / sub_rows
                sdlon = (t["max_lon"] - t["min_lon"]) / sub_cols
                part_idx = 1
                for sr in range(sub_rows):
                    for sc in range(sub_cols):
                        s_max_lat = t["max_lat"] - sr * sdlat
                        s_min_lat = t["max_lat"] - (sr + 1) * sdlat
                        s_min_lon = t["min_lon"] + sc * sdlon
                        s_max_lon = t["min_lon"] + (sc + 1) * sdlon
                        final_tiles.append(
                            {
                                "label": f"{t['label']}_P{part_idx}",
                                "min_lat": s_min_lat,
                                "min_lon": s_min_lon,
                                "max_lat": s_max_lat,
                                "max_lon": s_max_lon,
                                "est_mb": t["est_mb"] / (sub_rows * sub_cols),
                            }
                        )
                        part_idx += 1

        for t in final_tiles:
            t["filename"] = self.format_filename(
                region_name, t["label"], t["min_lat"], t["min_lon"], t["max_lat"], t["max_lon"]
            )
        return final_tiles