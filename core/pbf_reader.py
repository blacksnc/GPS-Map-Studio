"""
Zero-dependency binary reader for extracting the bounding box from .osm.pbf headers.
"""

import struct
import zlib


def _read_varint(buf: bytes, pos: int) -> tuple[int, int]:
    result = 0
    shift = 0
    while pos < len(buf):
        b = buf[pos]
        pos += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80):
            return result, pos
        shift += 7
    raise ValueError("Incomplete varint in PBF header")


def _zigzag_decode(n: int) -> int:
    return (n >> 1) ^ -(n & 1)


def read_pbf_bbox(pbf_path: str) -> tuple[float, float, float, float] | None:
    try:
        with open(pbf_path, "rb") as f:
            raw_len = f.read(4)
            if len(raw_len) < 4:
                return None
            header_len = struct.unpack(">I", raw_len)[0]
            blob_header = f.read(header_len)

            pos = 0
            datasize = None
            blob_type = ""
            while pos < len(blob_header):
                tag, pos = _read_varint(blob_header, pos)
                field = tag >> 3
                wire = tag & 0x07
                if field == 1 and wire == 2:
                    length, pos = _read_varint(blob_header, pos)
                    blob_type = blob_header[pos : pos + length].decode("utf-8", errors="ignore")
                    pos += length
                elif field == 3 and wire == 0:
                    datasize, pos = _read_varint(blob_header, pos)
                else:
                    if wire == 0:
                        _, pos = _read_varint(blob_header, pos)
                    elif wire == 2:
                        length, pos = _read_varint(blob_header, pos)
                        pos += length

            if blob_type != "OSMHeader" or not datasize:
                return None

            blob = f.read(datasize)
            pos = 0
            raw_data = None
            zlib_data = None
            while pos < len(blob):
                tag, pos = _read_varint(blob, pos)
                field = tag >> 3
                wire = tag & 0x07
                if field == 1 and wire == 2:
                    length, pos = _read_varint(blob, pos)
                    raw_data = blob[pos : pos + length]
                    pos += length
                elif field == 3 and wire == 2:
                    length, pos = _read_varint(blob, pos)
                    zlib_data = blob[pos : pos + length]
                    pos += length
                else:
                    if wire == 0:
                        _, pos = _read_varint(blob, pos)
                    elif wire == 2:
                        length, pos = _read_varint(blob, pos)
                        pos += length

            if zlib_data is not None:
                header_block = zlib.decompress(zlib_data)
            elif raw_data is not None:
                header_block = raw_data
            else:
                return None

            pos = 0
            while pos < len(header_block):
                tag, pos = _read_varint(header_block, pos)
                field = tag >> 3
                wire = tag & 0x07
                if field == 1 and wire == 2:
                    length, pos = _read_varint(header_block, pos)
                    bbox_bytes = header_block[pos : pos + length]
                    pos += length

                    bpos = 0
                    left = right = top = bottom = None
                    while bpos < len(bbox_bytes):
                        btag, bpos = _read_varint(bbox_bytes, bpos)
                        bfield = btag >> 3
                        val, bpos = _read_varint(bbox_bytes, bpos)
                        sval = _zigzag_decode(val)
                        if bfield == 1:
                            left = sval / 1e9
                        elif bfield == 2:
                            right = sval / 1e9
                        elif bfield == 3:
                            top = sval / 1e9
                        elif bfield == 4:
                            bottom = sval / 1e9
                    if None not in (left, right, top, bottom):
                        return (bottom, left, top, right)
                else:
                    if wire == 0:
                        _, pos = _read_varint(header_block, pos)
                    elif wire == 2:
                        length, pos = _read_varint(header_block, pos)
                        pos += length
    except Exception:
        return None
    return None