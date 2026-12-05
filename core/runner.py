"""
Background Osmosis execution engine supporting device-specific writer types
(type=ram vs type=hd) and optional post-build auto-resplitting (<100MB).
"""

import os
import queue
import subprocess
import threading
from typing import Callable


class OsmosisBatchRunner:
    def __init__(
        self,
        log_queue: queue.Queue[str],
        stop_event: threading.Event,
        filename_formatter: Callable[[str, float, float, float, float], str],
        on_progress: Callable[[int, int], None],
        on_finished: Callable[[int, str], None],
    ):
        self.log_queue = log_queue
        self.stop_event = stop_event
        self.filename_formatter = filename_formatter
        self.on_progress = on_progress
        self.on_finished = on_finished
        self.active_process: subprocess.Popen | None = None

    def terminate_active(self) -> None:
        self.stop_event.set()
        if self.active_process and self.active_process.poll() is None:
            try:
                self.active_process.terminate()
            except Exception:
                pass

    def _compile_single_tile(
        self,
        pbf: str,
        osmosis: str,
        out_map: str,
        tile: dict,
        tag_xml: str,
        trans_xml: str,
        zoom_conf: str,
        writer_type: str,
        env: dict,
        osmosis_dir: str,
    ) -> tuple[bool, float]:
        bbox_str = f"{tile['min_lat']:.6f},{tile['min_lon']:.6f},{tile['max_lat']:.6f},{tile['max_lon']:.6f}"
        cmd = [
            osmosis,
            "--read-pbf",
            f"file={pbf}",
            "--bounding-box",
            f"bottom={tile['min_lat']:.6f}",
            f"left={tile['min_lon']:.6f}",
            f"top={tile['max_lat']:.6f}",
            f"right={tile['max_lon']:.6f}",
            "completeWays=yes",
            "completeRelations=yes",
            "--tag-transform",
            f"file={trans_xml}",
            "--mapfile-writer",
            f"file={out_map}",
            f"type={writer_type}",
            f"bbox={bbox_str}",
            "simplification-factor=1.0",
            f"zoom-interval-conf={zoom_conf}",
            f"tag-conf-file={tag_xml}",
        ]
        try:
            proc = subprocess.Popen(
                cmd,
                cwd=osmosis_dir,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            self.active_process = proc
            if proc.stdout:
                for line in proc.stdout:
                    self.log_queue.put(line)
            proc.wait()
            self.active_process = None
            if proc.returncode == 0 and os.path.isfile(out_map):
                return True, os.path.getsize(out_map) / (1024 * 1024)
            self.log_queue.put(f"[ERROR] {os.path.basename(out_map)} (code {proc.returncode})\n")
        except Exception as exc:
            self.log_queue.put(f"[EXCEPTION] {exc}\n")
        return False, 0.0

    def run(
        self,
        pbf: str,
        osmosis: str,
        out_dir: str,
        tiles: list[dict],
        tag_xml: str,
        trans_xml: str,
        zoom_conf: str,
        writer_type: str,
        xmx: str,
        auto_resplit: bool,
        max_mb: float,
    ) -> None:
        env = os.environ.copy()
        env["OSMOSIS_OPTS"] = f"-Xmx{xmx}"
        osmosis_dir = os.path.dirname(osmosis)

        pending = list(tiles)
        final_ok_count = 0
        processed_steps = 0

        while pending:
            if self.stop_event.is_set():
                self.log_queue.put("\n[STOPPED] Batch cancelled by user.\n")
                break

            t = pending.pop(0)
            processed_steps += 1
            out_map = os.path.join(out_dir, t["filename"])
            self.log_queue.put(f"\n=== [{processed_steps}] {t['filename']} ===\n")

            ok, sz_mb = self._compile_single_tile(
                pbf, osmosis, out_map, t, tag_xml, trans_xml, zoom_conf, writer_type, env, osmosis_dir
            )

            if ok:
                if auto_resplit and sz_mb > max_mb and t.get("depth", 0) < 2:
                    self.log_queue.put(
                        f"[AUTO-RESPLIT] {t['filename']} = {sz_mb:.2f} MB (> {max_mb:.0f} MB). Splitting into 4 sub-quadrants...\n"
                    )
                    try:
                        os.remove(out_map)
                    except Exception:
                        pass

                    mid_lat = (t["min_lat"] + t["max_lat"]) / 2.0
                    mid_lon = (t["min_lon"] + t["max_lon"]) / 2.0
                    quads = [
                        (t["min_lat"], t["min_lon"], mid_lat, mid_lon, "Q1"),
                        (t["min_lat"], mid_lon, mid_lat, t["max_lon"], "Q2"),
                        (mid_lat, t["min_lon"], t["max_lat"], mid_lon, "Q3"),
                        (mid_lat, mid_lon, t["max_lat"], t["max_lon"], "Q4"),
                    ]
                    sub_items = []
                    for smin_lat, smin_lon, smax_lat, smax_lon, qtag in quads:
                        sub_label = f"{t['label']}_{qtag}"
                        sub_fn = self.filename_formatter(sub_label, smin_lat, smin_lon, smax_lat, smax_lon)
                        sub_items.append(
                            {
                                "label": sub_label,
                                "filename": sub_fn,
                                "min_lat": smin_lat,
                                "min_lon": smin_lon,
                                "max_lat": smax_lat,
                                "max_lon": smax_lon,
                                "depth": t.get("depth", 0) + 1,
                            }
                        )
                    pending = sub_items + pending
                else:
                    if sz_mb > max_mb and not auto_resplit:
                        self.log_queue.put(
                            f"[WARNING] {t['filename']} = {sz_mb:.2f} MB (> {max_mb:.0f} MB). "
                            "This device does not support splitting a single cell; consider unchecking optional layers.\n"
                        )
                    self.log_queue.put(f"[OK] {t['filename']} ({sz_mb:.2f} MB)\n")
                    final_ok_count += 1

            self.on_progress(processed_steps, processed_steps + len(pending))

        self.on_finished(final_ok_count, out_dir)