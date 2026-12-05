"""
Binary metadata and tag table inspector for Mapsforge .map files.
"""

import datetime
import os
import struct


def inspect_map_file(map_path: str) -> dict:
    info = {
        "file": os.path.basename(map_path),
        "size_mb": round(os.path.getsize(map_path) / (1024 * 1024), 2),
        "valid": False,
    }
    try:
        with open(map_path, "rb") as f:
            magic = f.read(20)
            if not magic.startswith(b"mapsforge binary OSM"):
                info["error"] = "Invalid Mapsforge binary signature"
                return info

            _header_size = struct.unpack(">I", f.read(4))[0]
            file_version = struct.unpack(">I", f.read(4))[0]
            file_size = struct.unpack(">Q", f.read(8))[0]
            date_ms = struct.unpack(">Q", f.read(8))[0]
            min_lat, min_lon, max_lat, max_lon = struct.unpack(">iiii", f.read(16))
            tile_size = struct.unpack(">H", f.read(2))[0]

            def read_vbe_str() -> str:
                length = 0
                shift = 0
                while True:
                    b = f.read(1)[0]
                    length |= (b & 0x7F) << shift
                    if not (b & 0x80):
                        break
                    shift += 7
                return f.read(length).decode("utf-8", errors="replace")

            projection = read_vbe_str()
            flags = f.read(1)[0]
            if flags & 0x40:
                f.read(8)
            if flags & 0x20:
                f.read(1)
            if flags & 0x10:
                read_vbe_str()
            comment = read_vbe_str() if (flags & 0x08) else ""
            created_by = read_vbe_str() if (flags & 0x04) else ""

            poi_count = struct.unpack(">H", f.read(2))[0]
            poi_tags = [read_vbe_str() for _ in range(poi_count)]
            way_count = struct.unpack(">H", f.read(2))[0]
            way_tags = [read_vbe_str() for _ in range(way_count)]

            zoom_intervals = f.read(1)[0]
            intervals = []
            for _ in range(zoom_intervals):
                base_z, min_z, max_z = struct.unpack(">BBB", f.read(3))
                _sub_start, _sub_size = struct.unpack(">QQ", f.read(16))
                intervals.append(f"base={base_z} [{min_z}..{max_z}]")

            dt = datetime.datetime.fromtimestamp(date_ms / 1000.0, tz=datetime.timezone.utc)
            info.update(
                {
                    "valid": True,
                    "version": file_version,
                    "declared_size_mb": round(file_size / (1024 * 1024), 2),
                    "date_utc": dt.strftime("%Y-%m-%d %H:%M:%S UTC"),
                    "bbox": (
                        round(min_lat / 1e6, 5),
                        round(min_lon / 1e6, 5),
                        round(max_lat / 1e6, 5),
                        round(max_lon / 1e6, 5),
                    ),
                    "tile_size": tile_size,
                    "projection": projection,
                    "created_by": created_by,
                    "comment": comment,
                    "zoom_intervals": intervals,
                    "poi_tag_count": poi_count,
                    "poi_tags": poi_tags,
                    "way_tag_count": way_count,
                    "way_tags": way_tags,
                }
            )
    except Exception as e:
        info["error"] = str(e)
    return info