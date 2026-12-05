"""
Clean, device-adaptive Tkinter GUI window for GPS Map Studio.
Separates daily map configuration from environment paths, uses human-readable
zoom scale labels, and embeds a collapsible execution log drawer.
"""

import datetime
import glob
import json
import os
import queue
import re
import shutil
import subprocess
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from core.devices.base import BaseDeviceProfile
from core.map_inspector import inspect_map_file
from core.naming import detect_bsc300_region_codes, sanitize_folder_name
from core.pbf_reader import read_pbf_bbox
from core.quick_test import build_radius_bbox, generate_synthetic_test_osm
from core.runner import OsmosisBatchRunner
from i18n import TRANSLATIONS


class GPSMapStudioApp:
    def __init__(
        self,
        root: tk.Tk,
        profile: BaseDeviceProfile,
        lang: str = "pt",
        config_path: str = "",
        base_dir: str = "",
    ):
        self.root = root
        self.profile = profile
        self.lang = lang if lang in TRANSLATIONS else "pt"
        self.config_path = config_path

        self.base_dir = base_dir or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.default_osmosis = self._discover_osmosis_executable()
        self.default_out_root = os.path.join(self.base_dir, "Mapas_Gerados")

        self.log_queue: queue.Queue[str] = queue.Queue()
        self.worker_thread: threading.Thread | None = None
        self.stop_event = threading.Event()
        self.runner: OsmosisBatchRunner | None = None
        self.tiles: list[dict] = []
        self.log_visible = False

        self.root.title(f"GPS Map Studio — {self.profile.display_name}")
        self.root.geometry("980x680")
        self.root.minsize(880, 620)

        self._configure_styles()
        self._init_vars()
        self._load_persisted_settings()
        self._build_ui()
        self._apply_profile_capabilities()
        self._refresh_bsc_auto_badge()
        self._poll_logs()
        self.root.after(400, lambda: self._run_health_check(silent_if_ok=True))

    def _discover_osmosis_executable(self) -> str:
        """
        Searches for any directory containing 'osmosis' (case-insensitive, e.g.,
        osmosis-0.49.2, osmosis-0.50.0, osmosis_latest) inside base_dir and its parent
        directory, returning the path to bin/osmosis.bat (or bin/osmosis on POSIX).
        """
        exe_names = ("osmosis.bat", "osmosis") if os.name == "nt" else ("osmosis", "osmosis.bat")
        search_roots = [self.base_dir, os.path.dirname(self.base_dir)]

        for root_dir in search_roots:
            if not root_dir or not os.path.isdir(root_dir):
                continue
            try:
                entries = sorted(os.listdir(root_dir), reverse=True)
            except OSError:
                continue
            for entry in entries:
                if "osmosis" in entry.lower():
                    candidate_dir = os.path.join(root_dir, entry)
                    if os.path.isdir(candidate_dir):
                        for exe in exe_names:
                            bin_path = os.path.join(candidate_dir, "bin", exe)
                            if os.path.isfile(bin_path):
                                return bin_path
        return ""

    def _configure_styles(self):
        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("TFrame", background="#f6f8fa")
        style.configure("TLabelframe", background="#f6f8fa", bordercolor="#d0d7de")
        style.configure("TLabelframe.Label", background="#f6f8fa", foreground="#1f2328", font=("Segoe UI", 9, "bold"))
        style.configure("TLabel", background="#f6f8fa", foreground="#1f2328", font=("Segoe UI", 9))
        style.configure("TCheckbutton", background="#f6f8fa", foreground="#1f2328", font=("Segoe UI", 9))
        style.configure("TButton", font=("Segoe UI", 9), padding=(8, 4))
        style.configure("Accent.TButton", font=("Segoe UI", 9, "bold"), padding=(12, 5))

    def tr(self, key: str, **kwargs) -> str:
        text = TRANSLATIONS[self.lang].get(key, key)
        return text.format(**kwargs) if kwargs else text

    def _zoom_label_for(self, key_id: str, z_code: str) -> str:
        if z_code == "12":
            if self.profile.code == "NAV_PRO":
                return self.tr("zoom_12_nav")
            if self.profile.code == "CS600" and key_id == "road_local":
                return self.tr("zoom_12_cs_local")
            return self.tr("zoom_12_std")
        if z_code == "13":
            return self.tr("zoom_13_std")
        return self.tr("zoom_14_std")

    def _parse_zoom_code(self, display_val: str) -> str:
        if "12" in display_val:
            return "12"
        if "13" in display_val:
            return "13"
        return "14"

    def _init_vars(self):
        defaults = self.profile.get_default_zooms()

        self.var_pbf = tk.StringVar()
        self.var_osmosis = tk.StringVar(value=self.default_osmosis if os.path.isfile(self.default_osmosis) else "")
        self.var_out_root = tk.StringVar(value=self.default_out_root)

        self.var_preset = tk.StringVar(value=self.tr("preset_custom"))
        self.var_region_name = tk.StringVar(value="")
        self.var_bsc_badge = tk.StringVar(value="")

        self.var_min_lat = tk.StringVar(value="-16.1000")
        self.var_min_lon = tk.StringVar(value="-48.3000")
        self.var_max_lat = tk.StringVar(value="-15.4500")
        self.var_max_lon = tk.StringVar(value="-47.3000")

        self.var_rows = tk.IntVar(value=1)
        self.var_cols = tk.IntVar(value=1)
        self.var_max_mb = tk.DoubleVar(value=95.0)
        self.var_auto_split = tk.BooleanVar(value=self.profile.supports_grid_split)
        self.var_xmx = tk.StringVar(value="4G")

        self.var_qt_lat = tk.StringVar(value="")
        self.var_qt_lon = tk.StringVar(value="")
        self.var_qt_radius = tk.DoubleVar(value=3.0)
        self.var_qt_mode = tk.StringVar(value="pbf")
        self.var_qt_scale = tk.StringVar(value="macro" if self.profile.code == "NAV_PRO" else "medium")
        self.test_favorites: list[dict] = []

        self.var_z_road_primary = tk.StringVar(value=self._zoom_label_for("road_primary", defaults["road_primary"]))
        self.var_z_road_sec = tk.StringVar(value=self._zoom_label_for("road_sec", defaults["road_sec"]))
        self.var_z_road_local = tk.StringVar(value=self._zoom_label_for("road_local", defaults["road_local"]))
        self.var_z_road_trail = tk.StringVar(value=self._zoom_label_for("road_trail", defaults["road_trail"]))

        self.var_opt_water_poly = tk.BooleanVar(value=True)
        self.var_z_water_poly = tk.StringVar(value=self._zoom_label_for("water_poly", defaults["water_poly"]))

        self.var_opt_waterways = tk.BooleanVar(value=self.profile.supports_linear_waterways)
        self.var_z_waterways = tk.StringVar(value=self._zoom_label_for("waterways", defaults["waterways"]))

        self.var_opt_green = tk.BooleanVar(value=False)
        self.var_z_green = tk.StringVar(value=self._zoom_label_for("green", defaults["green"]))

        self.var_opt_service = tk.BooleanVar(value=False)
        self.var_z_service = tk.StringVar(value=self._zoom_label_for("service", defaults["service"]))

        self.var_opt_labels = tk.BooleanVar(value=True)

        self.var_status = tk.StringVar(value=self.tr("status_ready"))
        self.var_folder_preview = tk.StringVar(value="")
        self.var_live_estimate = tk.StringVar(value="")

        for v in (self.var_region_name, self.var_out_root):
            v.trace_add("write", lambda *_: self._update_folder_preview())

        for v in (self.var_min_lat, self.var_min_lon, self.var_max_lat, self.var_max_lon):
            v.trace_add("write", lambda *_: self._refresh_bsc_auto_badge())
            v.trace_add("write", lambda *_: self._update_live_estimate_silent())

        for v in (self.var_opt_green, self.var_opt_labels, self.var_opt_water_poly, self.var_opt_waterways, self.var_opt_service):
            v.trace_add("write", lambda *_: self._update_live_estimate_silent())

    def _load_persisted_settings(self):
        if not self.config_path or not os.path.isfile(self.config_path):
            return
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            if cfg.get("osmosis") and os.path.isfile(cfg["osmosis"]):
                self.var_osmosis.set(cfg["osmosis"])
            elif self.default_osmosis and os.path.isfile(self.default_osmosis):
                self.var_osmosis.set(self.default_osmosis)
            if cfg.get("out_root"):
                self.var_out_root.set(cfg["out_root"])
            if cfg.get("xmx") in ("2G", "4G", "6G", "8G"):
                self.var_xmx.set(cfg["xmx"])
            if cfg.get("max_mb"):
                self.var_max_mb.set(min(98.0, max(15.0, float(cfg["max_mb"]))))
            if cfg.get("qt_lat"):
                self.var_qt_lat.set(str(cfg["qt_lat"]))
            if cfg.get("qt_lon"):
                self.var_qt_lon.set(str(cfg["qt_lon"]))
            if cfg.get("qt_radius"):
                self.var_qt_radius.set(float(cfg["qt_radius"]))
            if isinstance(cfg.get("test_favorites"), list):
                self.test_favorites = cfg["test_favorites"]
        except Exception:
            pass

    def _save_persisted_settings(self):
        if not self.config_path:
            return
        cfg: dict = {}
        if os.path.isfile(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
            except Exception:
                cfg = {}
        cfg.update(
            {
                "lang": self.lang,
                "osmosis": self.var_osmosis.get().strip(),
                "out_root": self.var_out_root.get().strip(),
                "xmx": self.var_xmx.get(),
                "max_mb": float(self.var_max_mb.get()),
                "qt_lat": self.var_qt_lat.get().strip(),
                "qt_lon": self.var_qt_lon.get().strip(),
                "qt_radius": float(self.var_qt_radius.get()),
                "test_favorites": self.test_favorites,
            }
        )
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(cfg, f, indent=2)
        except Exception:
            pass

    def _build_ui(self):
        self.root.configure(bg="#f6f8fa")

        # Compact Top Header Bar
        header = ttk.Frame(self.root, padding=(12, 8, 12, 2))
        header.pack(fill="x")
        ttk.Label(
            header,
            text=f"GPS Map Studio  •  {self.profile.display_name}",
            font=("Segoe UI", 11, "bold"),
            foreground="#0969da",
        ).pack(side="left")

        self.frm_bsc_extra = ttk.Frame(header)
        ttk.Label(self.frm_bsc_extra, text=self.tr("lbl_bsc_auto")).pack(side="left", padx=(14, 4))
        ttk.Label(
            self.frm_bsc_extra,
            textvariable=self.var_bsc_badge,
            foreground="#1a7f37",
            font=("Consolas", 9, "bold"),
        ).pack(side="left")

        ttk.Button(header, text=self.tr("btn_lang"), command=self._switch_language).pack(side="right")

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=10, pady=(4, 8))

        tab_main = ttk.Frame(notebook)
        tab_grid = ttk.Frame(notebook)
        tab_env = ttk.Frame(notebook)
        tab_inspect = ttk.Frame(notebook)

        notebook.add(tab_main, text=self.tr("tab_main"))
        notebook.add(tab_grid, text=self.tr("tab_grid"))
        notebook.add(tab_env, text=self.tr("tab_env"))
        notebook.add(tab_inspect, text=self.tr("tab_inspect"))

        self._build_tab_main(tab_main)
        self._build_tab_grid(tab_grid)
        self._build_tab_env(tab_env)
        self._build_tab_inspect(tab_inspect)

    def _build_tab_main(self, parent: ttk.Frame):
        # 1. Input PBF & Preset
        frm_top = ttk.LabelFrame(parent, text=self.tr("grp_files"), padding=10)
        frm_top.pack(fill="x", padx=8, pady=(8, 4))
        frm_top.columnconfigure(1, weight=1)

        ttk.Label(frm_top, text=self.tr("lbl_pbf")).grid(row=0, column=0, sticky="w", pady=2)
        ttk.Entry(frm_top, textvariable=self.var_pbf).grid(row=0, column=1, sticky="ew", padx=6)
        ttk.Button(frm_top, text=self.tr("btn_browse"), command=self._browse_pbf).grid(row=0, column=2)

        row_meta = ttk.Frame(frm_top)
        row_meta.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(8, 0))

        ttk.Label(row_meta, text=self.tr("lbl_preset")).pack(side="left")
        preset_vals = [
            self.tr("preset_custom"),
            self.tr("preset_gravel"),
            self.tr("preset_road"),
            self.tr("preset_light"),
        ]
        cb_preset = ttk.Combobox(
            row_meta,
            textvariable=self.var_preset,
            values=preset_vals,
            state="readonly",
            width=18,
        )
        cb_preset.pack(side="left", padx=(6, 16))
        cb_preset.bind("<<ComboboxSelected>>", lambda _e: self._on_preset_selected())

        ttk.Label(row_meta, text=self.tr("lbl_region")).pack(side="left")
        ttk.Entry(row_meta, textvariable=self.var_region_name, width=20).pack(side="left", padx=(6, 14))

        ttk.Label(row_meta, textvariable=self.var_folder_preview, foreground="#57606a").pack(side="right")

        # 2. Geographic Bounding Box
        frm_bbox = ttk.LabelFrame(parent, text=self.tr("grp_bbox"), padding=10)
        frm_bbox.pack(fill="x", padx=8, pady=4)

        row1 = ttk.Frame(frm_bbox)
        row1.pack(fill="x", pady=2)
        for lbl, var in (
            (self.tr("lbl_min_lat"), self.var_min_lat),
            (self.tr("lbl_min_lon"), self.var_min_lon),
            (self.tr("lbl_max_lat"), self.var_max_lat),
            (self.tr("lbl_max_lon"), self.var_max_lon),
        ):
            ttk.Label(row1, text=lbl).pack(side="left")
            ttk.Entry(row1, textvariable=var, width=10).pack(side="left", padx=(3, 10))

        ttk.Button(row1, text=self.tr("btn_center_radius"), command=self._open_center_radius_dialog).pack(
            side="right", padx=(4, 0)
        )
        ttk.Button(row1, text=self.tr("btn_read_bbox"), command=self._load_bbox_from_pbf).pack(side="right")

        row2 = ttk.Frame(frm_bbox)
        row2.pack(fill="x", pady=(8, 0))
        ttk.Label(row2, text=self.tr("lbl_rows")).pack(side="left")
        self.spn_rows = ttk.Spinbox(row2, from_=1, to=20, textvariable=self.var_rows, width=4)
        self.spn_rows.pack(side="left", padx=(4, 12))

        ttk.Label(row2, text=self.tr("lbl_cols")).pack(side="left")
        self.spn_cols = ttk.Spinbox(row2, from_=1, to=20, textvariable=self.var_cols, width=4)
        self.spn_cols.pack(side="left", padx=(4, 16))

        ttk.Checkbutton(row2, text=self.tr("chk_auto_split"), variable=self.var_auto_split, state="disabled").pack(
            side="left"
        )
        ttk.Spinbox(row2, from_=20, to=98, increment=5, textvariable=self.var_max_mb, width=5).pack(side="left", padx=4)
        ttk.Label(row2, text="MB").pack(side="left")

        self.lbl_live_est = ttk.Label(
            row2, textvariable=self.var_live_estimate, foreground="#1a7f37", font=("Segoe UI", 8, "bold")
        )
        self.lbl_live_est.pack(side="right", padx=(8, 0))

        # 3. Unified Clean Layer Table with GPS Render-Color Swatches
        frm_layers = ttk.LabelFrame(parent, text=self.tr("grp_layers"), padding=10)
        frm_layers.pack(fill="x", padx=8, pady=4)
        frm_layers.columnconfigure(0, weight=1)

        self.lbl_dev_note = ttk.Label(
            frm_layers, text=self.tr(self.profile.get_note_key()), foreground="#0969da", font=("Segoe UI", 8)
        )
        self.lbl_dev_note.grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 8))

        self.zoom_combos: dict[str, ttk.Combobox] = {}

        mandatory_rows = [
            (self.tr("lbl_road_primary"), self.var_z_road_primary, "road_primary", "#e36209"),
            (self.tr("lbl_road_sec"), self.var_z_road_sec, "road_sec", "#d4a72c"),
            (self.tr("lbl_road_local"), self.var_z_road_local, "road_local", "#8c959f"),
            (self.tr("lbl_road_trail"), self.var_z_road_trail, "road_trail", "#6e7781"),
        ]
        for idx, (label, var_z, key_id, swatch) in enumerate(mandatory_rows, start=1):
            row_lbl = ttk.Frame(frm_layers)
            row_lbl.grid(row=idx, column=0, sticky="w", pady=2)
            tk.Label(row_lbl, text="●", fg=swatch, bg="#f6f8fa", font=("Segoe UI", 10)).pack(side="left", padx=(0, 5))
            ttk.Label(row_lbl, text=label).pack(side="left")

            ttk.Label(frm_layers, text=self.tr("lbl_zoom"), foreground="#57606a").grid(
                row=idx, column=1, sticky="e", padx=(12, 6)
            )
            cb = ttk.Combobox(frm_layers, textvariable=var_z, state="readonly", width=24)
            cb.grid(row=idx, column=2, sticky="e", pady=2)
            self.zoom_combos[key_id] = cb

        ttk.Separator(frm_layers, orient="horizontal").grid(row=5, column=0, columnspan=3, sticky="ew", pady=6)

        opt_rows = [
            (self.tr("chk_water_poly"), self.var_opt_water_poly, self.var_z_water_poly, "water_poly", "#218bff"),
            (self.tr("chk_waterways"), self.var_opt_waterways, self.var_z_waterways, "waterways", "#54aeff"),
            (self.tr("chk_green"), self.var_opt_green, self.var_z_green, "green", "#2da44e"),
            (self.tr("chk_service"), self.var_opt_service, self.var_z_service, "service", "#afb8c1"),
        ]
        self.chk_waterways_widget = None

        for offset, (label, var_chk, var_z, key_id, swatch) in enumerate(opt_rows):
            r = 6 + offset
            row_opt = ttk.Frame(frm_layers)
            row_opt.grid(row=r, column=0, sticky="w", pady=2)
            tk.Label(row_opt, text="●", fg=swatch, bg="#f6f8fa", font=("Segoe UI", 10)).pack(side="left", padx=(0, 4))
            chk = ttk.Checkbutton(row_opt, text=label, variable=var_chk)
            chk.pack(side="left")

            ttk.Label(frm_layers, text=self.tr("lbl_zoom"), foreground="#57606a").grid(
                row=r, column=1, sticky="e", padx=(12, 6)
            )
            cb_z = ttk.Combobox(frm_layers, textvariable=var_z, state="readonly", width=24)
            cb_z.grid(row=r, column=2, sticky="e", pady=2)
            self.zoom_combos[key_id] = cb_z
            if key_id == "waterways":
                self.chk_waterways_widget = chk

        ttk.Checkbutton(frm_layers, text=self.tr("chk_labels"), variable=self.var_opt_labels).grid(
            row=10, column=0, columnspan=3, sticky="w", pady=(6, 0)
        )

        # 4. Action Bar & Collapsible Log Drawer
        frm_ctrl = ttk.Frame(parent)
        frm_ctrl.pack(fill="x", padx=8, pady=(8, 4))

        self.btn_run = ttk.Button(
            frm_ctrl, text=self.tr("btn_run"), style="Accent.TButton", command=self._start_generation
        )
        self.btn_run.pack(side="left", padx=(0, 8))

        self.btn_quick_test = ttk.Button(frm_ctrl, text=self.tr("btn_quick_test"), command=self._open_quick_test_dialog)
        self.btn_quick_test.pack(side="left", padx=(0, 8))

        self.btn_stop = ttk.Button(frm_ctrl, text=self.tr("btn_stop"), command=self._stop_generation, state="disabled")
        self.btn_stop.pack(side="left", padx=(0, 8))

        ttk.Button(frm_ctrl, text=self.tr("btn_open_out"), command=self._open_output_folder).pack(side="left", padx=(0, 8))
        ttk.Button(frm_ctrl, text=self.tr("btn_toggle_log"), command=self._toggle_log_drawer).pack(side="left")

        self.progress = ttk.Progressbar(frm_ctrl, mode="determinate", length=200)
        self.progress.pack(side="right")

        ttk.Label(parent, textvariable=self.var_status, foreground="#0969da").pack(fill="x", padx=10, pady=(2, 4))

        self.frm_log = ttk.LabelFrame(parent, text=self.tr("grp_log"), padding=4)
        log_bar = ttk.Frame(self.frm_log)
        log_bar.pack(fill="x")
        ttk.Button(log_bar, text=self.tr("btn_clear_log"), command=self._clear_log).pack(side="right", pady=(0, 2))

        log_body = ttk.Frame(self.frm_log)
        log_body.pack(fill="both", expand=True)
        self.txt_log = tk.Text(log_body, height=9, wrap="word", font=("Consolas", 9), bg="#0d1117", fg="#e6edf3")
        scr_log = ttk.Scrollbar(log_body, command=self.txt_log.yview)
        self.txt_log.configure(yscrollcommand=scr_log.set)
        self.txt_log.pack(side="left", fill="both", expand=True)
        scr_log.pack(side="right", fill="y")

    def _toggle_log_drawer(self, force_open: bool | None = None):
        target = (not self.log_visible) if force_open is None else force_open
        if target and not self.log_visible:
            self.frm_log.pack(fill="both", expand=True, padx=8, pady=(0, 6))
            self.log_visible = True
        elif not target and self.log_visible:
            self.frm_log.pack_forget()
            self.log_visible = False

    def _build_tab_env(self, parent: ttk.Frame):
        frm = ttk.LabelFrame(parent, text=self.tr("tab_env"), padding=12)
        frm.pack(fill="x", padx=10, pady=10)
        frm.columnconfigure(1, weight=1)

        ttk.Label(frm, text=self.tr("lbl_osmosis")).grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=self.var_osmosis).grid(row=0, column=1, sticky="ew", padx=6)
        ttk.Button(frm, text=self.tr("btn_browse"), command=self._browse_osmosis).grid(row=0, column=2)

        ttk.Label(frm, text=self.tr("lbl_out_root")).grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=self.var_out_root).grid(row=1, column=1, sticky="ew", padx=6)
        ttk.Button(frm, text=self.tr("btn_folder"), command=self._browse_out_root).grid(row=1, column=2)

        row_jvm = ttk.Frame(frm)
        row_jvm.grid(row=2, column=0, columnspan=3, sticky="w", pady=(8, 4))
        ttk.Label(row_jvm, text="Java Memory (-Xmx):").pack(side="left")
        ttk.Combobox(row_jvm, textvariable=self.var_xmx, values=["2G", "4G", "6G", "8G"], width=6, state="readonly").pack(
            side="left", padx=(6, 16)
        )
        ttk.Button(row_jvm, text=self.tr("btn_health"), command=lambda: self._run_health_check(silent_if_ok=False)).pack(
            side="left"
        )

    def _build_tab_grid(self, parent: ttk.Frame):
        top = ttk.Frame(parent, padding=8)
        top.pack(fill="x")
        ttk.Button(top, text=self.tr("btn_refresh_grid"), command=self._compute_tiles).pack(side="left")
        self.lbl_grid_summary = ttk.Label(top, text="")
        self.lbl_grid_summary.pack(side="left", padx=12)

        paned = ttk.PanedWindow(parent, orient="horizontal")
        paned.pack(fill="both", expand=True, padx=8, pady=6)

        self.canvas_grid = tk.Canvas(paned, bg="#ffffff", width=400, highlightbackground="#d0d7de")
        paned.add(self.canvas_grid, weight=1)

        frm_tbl = ttk.Frame(paned)
        paned.add(frm_tbl, weight=1)

        cols = ("grade", "arquivo", "bbox", "est_mb")
        self.tree_tiles = ttk.Treeview(frm_tbl, columns=cols, show="headings")
        self.tree_tiles.heading("grade", text=self.tr("col_grid"))
        self.tree_tiles.heading("arquivo", text=self.tr("col_file"))
        self.tree_tiles.heading("bbox", text=self.tr("col_bbox"))
        self.tree_tiles.heading("est_mb", text=self.tr("col_mb"))

        self.tree_tiles.column("grade", width=75, anchor="center")
        self.tree_tiles.column("arquivo", width=220)
        self.tree_tiles.column("bbox", width=210)
        self.tree_tiles.column("est_mb", width=65, anchor="e")

        scr = ttk.Scrollbar(frm_tbl, command=self.tree_tiles.yview)
        self.tree_tiles.configure(yscrollcommand=scr.set)
        self.tree_tiles.pack(side="left", fill="both", expand=True)
        scr.pack(side="right", fill="y")

    def _build_tab_inspect(self, parent: ttk.Frame):
        top = ttk.Frame(parent, padding=8)
        top.pack(fill="x")
        ttk.Button(top, text=self.tr("btn_inspect"), command=self._pick_and_inspect_map).pack(side="left")

        frm_out = ttk.Frame(parent, padding=8)
        frm_out.pack(fill="both", expand=True)
        self.txt_inspect = tk.Text(frm_out, wrap="word", font=("Consolas", 10))
        scr = ttk.Scrollbar(frm_out, command=self.txt_inspect.yview)
        self.txt_inspect.configure(yscrollcommand=scr.set)
        self.txt_inspect.pack(side="left", fill="both", expand=True)
        scr.pack(side="right", fill="y")

    def _apply_profile_capabilities(self):
        if self.profile.code == "BSC300":
            self.frm_bsc_extra.pack(side="left")
        else:
            self.frm_bsc_extra.pack_forget()

        if not self.profile.supports_grid_split:
            self.var_rows.set(1)
            self.var_cols.set(1)
            self.var_auto_split.set(False)
            self.spn_rows.config(state="disabled")
            self.spn_cols.config(state="disabled")

        if not self.profile.supports_linear_waterways:
            self.var_opt_waterways.set(False)
            if self.chk_waterways_widget:
                self.chk_waterways_widget.config(state="disabled")

        limits = self.profile.get_zoom_limits()
        var_map = {
            "road_primary": self.var_z_road_primary,
            "road_sec": self.var_z_road_sec,
            "road_local": self.var_z_road_local,
            "road_trail": self.var_z_road_trail,
            "water_poly": self.var_z_water_poly,
            "waterways": self.var_z_waterways,
            "green": self.var_z_green,
            "service": self.var_z_service,
        }
        for key_id, allowed_codes in limits.items():
            cb = self.zoom_combos.get(key_id)
            var = var_map.get(key_id)
            if cb and var:
                cur_code = self._parse_zoom_code(var.get())
                if cur_code not in allowed_codes:
                    cur_code = allowed_codes[0]
                display_vals = [self._zoom_label_for(key_id, c) for c in allowed_codes]
                cb.config(values=display_vals)
                var.set(self._zoom_label_for(key_id, cur_code))
                if (key_id == "waterways" and not self.profile.supports_linear_waterways) or len(allowed_codes) == 1:
                    cb.config(state="disabled")
                else:
                    cb.config(state="readonly")

        self._update_folder_preview()
        self._update_live_estimate_silent()

    def _parse_latlon_pair(self, raw_text: str) -> tuple[float, float] | None:
        nums = re.findall(r"[-+]?\d+(?:[.,]\d+)?", raw_text)
        if len(nums) >= 2:
            lat = float(nums[0].replace(",", "."))
            lon = float(nums[1].replace(",", "."))
            if -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0:
                return lat, lon
        return None

    def _open_center_radius_dialog(self):
        dlg = tk.Toplevel(self.root)
        dlg.title(self.tr("dlg_cr_title"))
        dlg.geometry("430x185")
        dlg.resizable(False, False)
        dlg.transient(self.root)
        dlg.grab_set()

        frm = ttk.Frame(dlg, padding=14)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text=self.tr("dlg_cr_paste")).pack(anchor="w")
        initial_pair = (
            f"{self.var_qt_lat.get()}, {self.var_qt_lon.get()}"
            if (self.var_qt_lat.get().strip() and self.var_qt_lon.get().strip())
            else ""
        )
        var_pair = tk.StringVar(value=initial_pair)
        ent = ttk.Entry(frm, textvariable=var_pair, width=42)
        ent.pack(fill="x", pady=(4, 10))
        ent.focus_set()

        row_r = ttk.Frame(frm)
        row_r.pack(fill="x")
        ttk.Label(row_r, text=self.tr("dlg_cr_radius")).pack(side="left")
        var_rad = tk.DoubleVar(value=25.0)
        ttk.Spinbox(row_r, from_=1.0, to=300.0, increment=5.0, textvariable=var_rad, width=8).pack(
            side="left", padx=6
        )

        def apply_cr():
            parsed = self._parse_latlon_pair(var_pair.get())
            if not parsed:
                messagebox.showerror(self.tr("msg_err"), self.tr("qt_err_coords"), parent=dlg)
                return
            lat, lon = parsed
            s, w, n, e = build_radius_bbox(lat, lon, max(0.5, float(var_rad.get())))
            self.var_min_lat.set(f"{s:.5f}")
            self.var_min_lon.set(f"{w:.5f}")
            self.var_max_lat.set(f"{n:.5f}")
            self.var_max_lon.set(f"{e:.5f}")
            dlg.destroy()
            self._compute_tiles()

        ttk.Button(row_r, text=self.tr("dlg_cr_apply"), style="Accent.TButton", command=apply_cr).pack(side="right")

    def _update_live_estimate_silent(self):
        try:
            min_lat = float(self.var_min_lat.get().replace(",", "."))
            min_lon = float(self.var_min_lon.get().replace(",", "."))
            max_lat = float(self.var_max_lat.get().replace(",", "."))
            max_lon = float(self.var_max_lon.get().replace(",", "."))
            if min_lat >= max_lat or min_lon >= max_lon:
                return
            rows = max(1, int(self.var_rows.get()))
            cols = max(1, int(self.var_cols.get()))
            max_mb = min(98.0, max(15.0, float(self.var_max_mb.get())))
        except Exception:
            return

        tiles = self._calculate_tile_list(min_lat, min_lon, max_lat, max_lon, rows, cols, max_mb)
        if not tiles:
            return
        max_tile_mb = max(t["est_mb"] for t in tiles)
        if not self.profile.supports_grid_split and max_tile_mb > max_mb:
            self.lbl_live_est.configure(foreground="#cf222e")
            self.var_live_estimate.set(self.tr("est_live_warn", count=len(tiles), mb=max_tile_mb, limit=max_mb))
        elif len(tiles) > rows * cols:
            self.lbl_live_est.configure(foreground="#9a6700")
            self.var_live_estimate.set(self.tr("est_live_split", count=len(tiles), limit=max_mb))
        else:
            self.lbl_live_est.configure(foreground="#1a7f37")
            self.var_live_estimate.set(self.tr("est_live_ok", count=len(tiles), mb=max_tile_mb))

    def _calculate_tile_list(
        self,
        min_lat: float,
        min_lon: float,
        max_lat: float,
        max_lon: float,
        rows: int,
        cols: int,
        max_mb: float,
    ) -> list[dict]:
        pbf = self.var_pbf.get().strip()
        pbf_mb = (os.path.getsize(pbf) / (1024 * 1024)) if (pbf and os.path.isfile(pbf)) else 120.0
        full_bbox = read_pbf_bbox(pbf) if (pbf and os.path.isfile(pbf)) else None
        if full_bbox:
            f_area = max(1e-6, (full_bbox[2] - full_bbox[0]) * (full_bbox[3] - full_bbox[1]))
            sel_area = (max_lat - min_lat) * (max_lon - min_lon)
            ratio = min(1.0, sel_area / f_area)
        else:
            ratio = 1.0

        weight_factor = 0.55
        if self.var_opt_green.get():
            weight_factor += 0.15
        if self.var_opt_labels.get():
            weight_factor += 0.10

        total_est_mb = max(1.0, pbf_mb * ratio * weight_factor)
        return self.profile.build_tiles(
            min_lat=min_lat,
            min_lon=min_lon,
            max_lat=max_lat,
            max_lon=max_lon,
            rows=rows,
            cols=cols,
            max_mb=max_mb,
            total_est_mb=total_est_mb,
            region_name=self.var_region_name.get(),
        )

    def _refresh_bsc_auto_badge(self):
        if self.profile.code != "BSC300":
            return
        try:
            s = float(self.var_min_lat.get().replace(",", "."))
            w = float(self.var_min_lon.get().replace(",", "."))
            n = float(self.var_max_lat.get().replace(",", "."))
            e = float(self.var_max_lon.get().replace(",", "."))
            cc, reg4 = detect_bsc300_region_codes(s, w, n, e)
            yymmdd = datetime.date.today().strftime("%y%m%d")
            self.var_bsc_badge.set(f"{cc}{reg4}{yymmdd}************.map")
        except Exception:
            self.var_bsc_badge.set("AUTO")

    def _run_health_check(self, silent_if_ok: bool = False):
        messages = []
        ok_all = True

        if shutil.which("java") is not None:
            messages.append(f"[OK] {self.tr('health_java_ok')}")
        else:
            ok_all = False
            messages.append(f"[!] {self.tr('health_java_fail')}")

        osm_path = self.var_osmosis.get().strip()
        if osm_path and os.path.isfile(osm_path):
            messages.append(f"[OK] {self.tr('health_osm_ok')}")
            osm_root = os.path.dirname(os.path.dirname(osm_path))
            lib_base = os.path.join(osm_root, "lib")
            jars = (
                glob.glob(os.path.join(lib_base, "mapsforge-map-writer*.jar"))
                + glob.glob(os.path.join(lib_base, "default", "mapsforge-map-writer*.jar"))
                + glob.glob(os.path.join(lib_base, "**", "mapsforge-map-writer*.jar"), recursive=True)
            )
            if jars:
                rel_jar = os.path.relpath(jars[0], osm_root)
                messages.append(f"[OK] {self.tr('health_jar_ok', jar=rel_jar)}")
            else:
                ok_all = False
                messages.append(f"[!] {self.tr('health_jar_fail')}")
        else:
            ok_all = False
            messages.append(f"[!] {self.tr('health_osm_fail')}")

        for m in messages:
            self._log(m)

        if not silent_if_ok or not ok_all:
            title = self.tr("health_title")
            body = "\n".join(messages)
            if ok_all:
                messagebox.showinfo(title, body)
            else:
                messagebox.showwarning(title, body)

    def _on_preset_selected(self):
        p = self.var_preset.get()
        if p == self.tr("preset_gravel"):
            self.var_z_road_primary.set(self._zoom_label_for("road_primary", "12"))
            self.var_z_road_sec.set(self._zoom_label_for("road_sec", "12"))
            self.var_z_road_local.set(self._zoom_label_for("road_local", "13"))
            self.var_z_road_trail.set(self._zoom_label_for("road_trail", "13"))
            self.var_opt_water_poly.set(True)
            self.var_z_water_poly.set(self._zoom_label_for("water_poly", "12"))
            self.var_opt_waterways.set(self.profile.supports_linear_waterways)
            self.var_z_waterways.set(self._zoom_label_for("waterways", "12" if self.profile.code == "NAV_PRO" else "13"))
            self.var_opt_green.set(True)
            self.var_z_green.set(self._zoom_label_for("green", "13" if self.profile.code == "BSC300" else "12"))
            self.var_opt_service.set(False)
            self.var_opt_labels.set(True)
            self.var_max_mb.set(95.0)
        elif p == self.tr("preset_road"):
            self.var_z_road_primary.set(self._zoom_label_for("road_primary", "12"))
            self.var_z_road_sec.set(self._zoom_label_for("road_sec", "12"))
            self.var_z_road_local.set(self._zoom_label_for("road_local", "13"))
            self.var_z_road_trail.set(self._zoom_label_for("road_trail", "14"))
            self.var_opt_water_poly.set(True)
            self.var_z_water_poly.set(self._zoom_label_for("water_poly", "12"))
            self.var_opt_waterways.set(False)
            self.var_opt_green.set(False)
            self.var_opt_service.set(False)
            self.var_opt_labels.set(True)
            self.var_max_mb.set(95.0)
        elif p == self.tr("preset_light"):
            self.var_z_road_primary.set(self._zoom_label_for("road_primary", "12"))
            self.var_z_road_sec.set(self._zoom_label_for("road_sec", "13"))
            self.var_z_road_local.set(self._zoom_label_for("road_local", "13"))
            self.var_z_road_trail.set(self._zoom_label_for("road_trail", "13"))
            self.var_opt_water_poly.set(True)
            self.var_z_water_poly.set(self._zoom_label_for("water_poly", "13"))
            self.var_opt_waterways.set(False)
            self.var_opt_green.set(False)
            self.var_opt_service.set(False)
            self.var_opt_labels.set(False)
            self.var_max_mb.set(48.0)

        self._apply_profile_capabilities()
        if self.var_pbf.get():
            self._compute_tiles()

    def _switch_language(self):
        new_lang = "en" if self.lang == "pt" else "pt"
        saved = {
            "pbf": self.var_pbf.get(),
            "osmosis": self.var_osmosis.get(),
            "out_root": self.var_out_root.get(),
            "region": self.var_region_name.get(),
            "min_lat": self.var_min_lat.get(),
            "min_lon": self.var_min_lon.get(),
            "max_lat": self.var_max_lat.get(),
            "max_lon": self.var_max_lon.get(),
            "rows": self.var_rows.get(),
            "cols": self.var_cols.get(),
            "max_mb": self.var_max_mb.get(),
            "xmx": self.var_xmx.get(),
            "zr1": self._parse_zoom_code(self.var_z_road_primary.get()),
            "zr2": self._parse_zoom_code(self.var_z_road_sec.get()),
            "zr3": self._parse_zoom_code(self.var_z_road_local.get()),
            "zr4": self._parse_zoom_code(self.var_z_road_trail.get()),
            "owp": self.var_opt_water_poly.get(),
            "zwp": self._parse_zoom_code(self.var_z_water_poly.get()),
            "oww": self.var_opt_waterways.get(),
            "zww": self._parse_zoom_code(self.var_z_waterways.get()),
            "ogr": self.var_opt_green.get(),
            "zgr": self._parse_zoom_code(self.var_z_green.get()),
            "osv": self.var_opt_service.get(),
            "zsv": self._parse_zoom_code(self.var_z_service.get()),
            "olb": self.var_opt_labels.get(),
        }
        self.lang = new_lang
        self.log_visible = False
        self._save_persisted_settings()
        for w in self.root.winfo_children():
            w.destroy()
        self._init_vars()
        self.var_pbf.set(saved["pbf"])
        self.var_osmosis.set(saved["osmosis"])
        self.var_out_root.set(saved["out_root"])
        self.var_region_name.set(saved["region"])
        self.var_min_lat.set(saved["min_lat"])
        self.var_min_lon.set(saved["min_lon"])
        self.var_max_lat.set(saved["max_lat"])
        self.var_max_lon.set(saved["max_lon"])
        self.var_rows.set(saved["rows"])
        self.var_cols.set(saved["cols"])
        self.var_max_mb.set(saved["max_mb"])
        self.var_xmx.set(saved["xmx"])
        self.var_z_road_primary.set(self._zoom_label_for("road_primary", saved["zr1"]))
        self.var_z_road_sec.set(self._zoom_label_for("road_sec", saved["zr2"]))
        self.var_z_road_local.set(self._zoom_label_for("road_local", saved["zr3"]))
        self.var_z_road_trail.set(self._zoom_label_for("road_trail", saved["zr4"]))
        self.var_opt_water_poly.set(saved["owp"])
        self.var_z_water_poly.set(self._zoom_label_for("water_poly", saved["zwp"]))
        self.var_opt_waterways.set(saved["oww"])
        self.var_z_waterways.set(self._zoom_label_for("waterways", saved["zww"]))
        self.var_opt_green.set(saved["ogr"])
        self.var_z_green.set(self._zoom_label_for("green", saved["zgr"]))
        self.var_opt_service.set(saved["osv"])
        self.var_z_service.set(self._zoom_label_for("service", saved["zsv"]))
        self.var_opt_labels.set(saved["olb"])
        self._build_ui()
        self._apply_profile_capabilities()
        self._refresh_bsc_auto_badge()
        if self.var_pbf.get():
            self._compute_tiles()

    def _get_target_output_dir(self) -> str:
        root_dir = self.var_out_root.get().strip() or self.default_out_root
        region_clean = sanitize_folder_name(self.var_region_name.get())
        date_folder = datetime.date.today().strftime("%Y-%m-%d")

        if region_clean:
            return os.path.join(root_dir, self.profile.folder_name, region_clean, date_folder)
        return os.path.join(root_dir, self.profile.folder_name, date_folder)

    def _update_folder_preview(self):
        target = self._get_target_output_dir()
        self.var_folder_preview.set(self.tr("dest_preview", path=target))

    def _browse_pbf(self):
        path = filedialog.askopenfilename(
            title=self.tr("lbl_pbf"),
            filetypes=[("OSM PBF", "*.osm.pbf *.pbf"), ("All", "*.*")],
        )
        if path:
            self.var_pbf.set(path)
            if not self.var_region_name.get().strip():
                base = os.path.basename(path)
                base = re.sub(r"(-latest)?\.osm\.pbf$", "", base, flags=re.IGNORECASE)
                self.var_region_name.set(sanitize_folder_name(base))
            self._load_bbox_from_pbf()

    def _browse_osmosis(self):
        path = filedialog.askopenfilename(
            title=self.tr("lbl_osmosis"),
            filetypes=[("Osmosis Batch", "osmosis.bat;*.bat"), ("All", "*.*")],
        )
        if path:
            self.var_osmosis.set(path)

    def _browse_out_root(self):
        path = filedialog.askdirectory(title=self.tr("lbl_out_root"))
        if path:
            self.var_out_root.set(path)

    def _load_bbox_from_pbf(self):
        pbf = self.var_pbf.get().strip()
        if not pbf or not os.path.isfile(pbf):
            messagebox.showwarning(self.tr("msg_warn"), self.tr("err_invalid_pbf"))
            return
        bbox = read_pbf_bbox(pbf)
        if bbox:
            min_lat, min_lon, max_lat, max_lon = bbox
            self.var_min_lat.set(f"{min_lat:.5f}")
            self.var_min_lon.set(f"{min_lon:.5f}")
            self.var_max_lat.set(f"{max_lat:.5f}")
            self.var_max_lon.set(f"{max_lon:.5f}")
            self._log(f"[BBOX] S={min_lat:.5f}, W={min_lon:.5f}, N={max_lat:.5f}, E={max_lon:.5f}")
            self._compute_tiles()
        else:
            messagebox.showinfo(self.tr("msg_info"), self.tr("info_no_bbox"))

    def _tile_name_helper(self, label: str, smin_lat: float, smin_lon: float, smax_lat: float, smax_lon: float) -> str:
        return self.profile.format_filename(
            self.var_region_name.get(), label, smin_lat, smin_lon, smax_lat, smax_lon
        )

    def _compute_tiles(self) -> list[dict]:
        try:
            min_lat = float(self.var_min_lat.get().replace(",", "."))
            min_lon = float(self.var_min_lon.get().replace(",", "."))
            max_lat = float(self.var_max_lat.get().replace(",", "."))
            max_lon = float(self.var_max_lon.get().replace(",", "."))
            rows = max(1, int(self.var_rows.get()))
            cols = max(1, int(self.var_cols.get()))
            max_mb = min(98.0, max(15.0, float(self.var_max_mb.get())))
            self.var_max_mb.set(max_mb)
        except ValueError:
            messagebox.showerror(self.tr("msg_err"), self.tr("err_invalid_num"))
            return []

        if min_lat >= max_lat or min_lon >= max_lon:
            messagebox.showerror(self.tr("msg_err"), self.tr("err_invalid_bbox"))
            return []

        final_tiles = self._calculate_tile_list(min_lat, min_lon, max_lat, max_lon, rows, cols, max_mb)
        self.tiles = final_tiles
        self._refresh_grid_view(min_lat, min_lon, max_lat, max_lon)
        self._update_live_estimate_silent()
        return final_tiles

    def _refresh_grid_view(self, min_lat: float, min_lon: float, max_lat: float, max_lon: float):
        for item in self.tree_tiles.get_children():
            self.tree_tiles.delete(item)

        for t in self.tiles:
            bbox_txt = f"{t['min_lat']:.4f}, {t['min_lon']:.4f}, {t['max_lat']:.4f}, {t['max_lon']:.4f}"
            self.tree_tiles.insert("", "end", values=(t["label"], t["filename"], bbox_txt, f"{t['est_mb']:.1f}"))

        self.lbl_grid_summary.config(text=self.tr("grid_summary", count=len(self.tiles), dev=self.profile.code))

        c = self.canvas_grid
        c.delete("all")
        w = max(320, c.winfo_width() or 400)
        h = max(320, c.winfo_height() or 400)
        pad = 28

        span_lon = max(1e-6, max_lon - min_lon)
        span_lat = max(1e-6, max_lat - min_lat)

        for t in self.tiles:
            x1 = pad + ((t["min_lon"] - min_lon) / span_lon) * (w - 2 * pad)
            x2 = pad + ((t["max_lon"] - min_lon) / span_lon) * (w - 2 * pad)
            y1 = pad + ((max_lat - t["max_lat"]) / span_lat) * (h - 2 * pad)
            y2 = pad + ((max_lat - t["min_lat"]) / span_lat) * (h - 2 * pad)

            fill = "#ddf4ff" if t["est_mb"] <= self.var_max_mb.get() else "#ffebe9"
            c.create_rectangle(x1, y1, x2, y2, fill=fill, outline="#0969da", width=1.5)
            c.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=f"{t['label']}\n~{t['est_mb']:.0f}MB", font=("Segoe UI", 8))

    def _generate_profile_xmls(self, work_dir: str) -> tuple[str, str, str]:
        z_local = int(self._parse_zoom_code(self.var_z_road_local.get()))
        return self.profile.generate_xmls(
            work_dir=work_dir,
            z_road_primary=int(self._parse_zoom_code(self.var_z_road_primary.get())),
            z_road_sec=int(self._parse_zoom_code(self.var_z_road_sec.get())),
            z_road_local=z_local,
            z_road_trail=int(self._parse_zoom_code(self.var_z_road_trail.get())),
            opt_water_poly=self.var_opt_water_poly.get(),
            zoom_water_poly=int(self._parse_zoom_code(self.var_z_water_poly.get())),
            opt_waterways=(self.var_opt_waterways.get() if self.profile.supports_linear_waterways else False),
            zoom_waterways=int(self._parse_zoom_code(self.var_z_waterways.get())),
            opt_green=self.var_opt_green.get(),
            zoom_green=int(self._parse_zoom_code(self.var_z_green.get())),
            opt_service=self.var_opt_service.get(),
            zoom_service=int(self._parse_zoom_code(self.var_z_service.get())),
            opt_labels=self.var_opt_labels.get(),
            promote_local_to_tertiary=(self.profile.code == "CS600" and z_local == 12),
        )

    def _start_generation(self):
        if self.worker_thread and self.worker_thread.is_alive():
            messagebox.showinfo(self.tr("msg_info"), self.tr("info_running"))
            return

        pbf = self.var_pbf.get().strip()
        osmosis = self.var_osmosis.get().strip()

        if not pbf or not os.path.isfile(pbf):
            messagebox.showerror(self.tr("msg_err"), self.tr("err_invalid_pbf"))
            return
        if not osmosis or not os.path.isfile(osmosis):
            messagebox.showerror(self.tr("msg_err"), self.tr("err_invalid_osmosis"))
            return

        self._apply_profile_capabilities()
        tiles = self._compute_tiles()
        if not tiles:
            return

        if not self.profile.supports_grid_split and any(t["est_mb"] > self.var_max_mb.get() for t in tiles):
            self._log(
                f"[WARNING] Estimated size exceeds {self.var_max_mb.get():.0f} MB. "
                f"{self.profile.display_name} requires single-file Quadkey Z5 tiles without splitting."
            )

        self._save_persisted_settings()
        self._toggle_log_drawer(force_open=True)

        out_dir = self._get_target_output_dir()
        os.makedirs(out_dir, exist_ok=True)
        work_dir = os.path.join(out_dir, "_config_xml")
        os.makedirs(work_dir, exist_ok=True)

        tag_xml, trans_xml, zoom_conf = self._generate_profile_xmls(work_dir)

        self.stop_event.clear()
        self.btn_run.config(state="disabled")
        self.btn_quick_test.config(state="disabled")
        self.btn_stop.config(state="normal")
        self.progress["maximum"] = len(tiles)
        self.progress["value"] = 0
        self.var_status.set(self.tr("status_running", total=len(tiles), path=out_dir))

        self.runner = OsmosisBatchRunner(
            log_queue=self.log_queue,
            stop_event=self.stop_event,
            filename_formatter=self._tile_name_helper,
            on_progress=lambda cur, tot: self.root.after(
                0, lambda: self.progress.configure(maximum=tot, value=cur)
            ),
            on_finished=lambda ok, path: self.root.after(0, lambda: self._on_worker_finished(ok, path)),
        )

        self.worker_thread = threading.Thread(
            target=self.runner.run,
            args=(
                pbf,
                osmosis,
                out_dir,
                tiles,
                tag_xml,
                trans_xml,
                zoom_conf,
                self.profile.writer_type,
                self.var_xmx.get(),
                self.profile.supports_grid_split,
                float(self.var_max_mb.get()),
            ),
            daemon=True,
        )
        self.worker_thread.start()

    def _on_worker_finished(self, ok: int, out_dir: str):
        self.btn_run.config(state="normal")
        self.btn_quick_test.config(state="normal")
        self.btn_stop.config(state="disabled")
        msg = self.tr("status_done", ok=ok, path=out_dir)
        self.var_status.set(msg)
        self._log(f"\n>>> {msg}\n")
        messagebox.showinfo(self.tr("msg_done_title"), msg)

    def _stop_generation(self):
        if self.runner:
            self.runner.terminate_active()
        self.var_status.set(self.tr("status_stopping"))

    def _open_quick_test_dialog(self):
        if self.worker_thread and self.worker_thread.is_alive():
            messagebox.showinfo(self.tr("msg_info"), self.tr("info_running"))
            return

        dlg = tk.Toplevel(self.root)
        dlg.title(self.tr("qt_title"))
        dlg.geometry("540x410")
        dlg.resizable(False, False)
        dlg.transient(self.root)
        dlg.grab_set()

        frm = ttk.Frame(dlg, padding=14)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text=self.tr("qt_desc"), wraplength=505).pack(anchor="w", pady=(0, 8))

        # Favorite Coordinates dedicated explicitly to Test Map Generation
        fav_box = ttk.LabelFrame(frm, text=self.tr("qt_fav_lbl"), padding=8)
        fav_box.pack(fill="x", pady=(0, 8))

        row_fav_sel = ttk.Frame(fav_box)
        row_fav_sel.pack(fill="x", pady=(0, 4))

        fav_names = [f"{item['name']} ({item['lat']:.4f}, {item['lon']:.4f})" for item in self.test_favorites]
        var_fav_sel = tk.StringVar(value=fav_names[0] if fav_names else "")
        cb_fav = ttk.Combobox(row_fav_sel, textvariable=var_fav_sel, values=fav_names, state="readonly", width=38)
        cb_fav.pack(side="left", fill="x", expand=True, padx=(0, 6))

        def on_select_fav(_e=None):
            idx = cb_fav.current()
            if 0 <= idx < len(self.test_favorites):
                item = self.test_favorites[idx]
                self.var_qt_lat.set(f"{item['lat']:.6f}")
                self.var_qt_lon.set(f"{item['lon']:.6f}")

        cb_fav.bind("<<ComboboxSelected>>", on_select_fav)

        def remove_fav():
            idx = cb_fav.current()
            if 0 <= idx < len(self.test_favorites):
                self.test_favorites.pop(idx)
                self._save_persisted_settings()
                updated = [f"{it['name']} ({it['lat']:.4f}, {it['lon']:.4f})" for it in self.test_favorites]
                cb_fav.config(values=updated)
                var_fav_sel.set(updated[0] if updated else "")

        ttk.Button(row_fav_sel, text=self.tr("qt_fav_del"), command=remove_fav).pack(side="right")

        row_fav_add = ttk.Frame(fav_box)
        row_fav_add.pack(fill="x")
        var_new_fav_name = tk.StringVar(value="")
        ttk.Label(row_fav_add, text=self.tr("qt_fav_name")).pack(side="left")
        ttk.Entry(row_fav_add, textvariable=var_new_fav_name, width=22).pack(side="left", padx=6)

        def save_fav():
            try:
                lat_v = float(self.var_qt_lat.get().replace(",", "."))
                lon_v = float(self.var_qt_lon.get().replace(",", "."))
            except ValueError:
                messagebox.showerror(self.tr("msg_err"), self.tr("qt_err_coords"), parent=dlg)
                return
            nm = var_new_fav_name.get().strip() or f"Test ({lat_v:.3f}, {lon_v:.3f})"
            self.test_favorites.append({"name": nm, "lat": lat_v, "lon": lon_v})
            self._save_persisted_settings()
            updated = [f"{it['name']} ({it['lat']:.4f}, {it['lon']:.4f})" for it in self.test_favorites]
            cb_fav.config(values=updated)
            var_fav_sel.set(updated[-1])
            var_new_fav_name.set("")

        ttk.Button(row_fav_add, text=self.tr("qt_fav_save"), command=save_fav).pack(side="right")

        grid_f = ttk.Frame(frm)
        grid_f.pack(fill="x", pady=4)

        ttk.Label(grid_f, text=self.tr("qt_lat")).grid(row=0, column=0, sticky="w", pady=3)
        ttk.Entry(grid_f, textvariable=self.var_qt_lat, width=13).grid(row=0, column=1, sticky="w", padx=(6, 12))

        ttk.Label(grid_f, text=self.tr("qt_lon")).grid(row=0, column=2, sticky="w", pady=3)
        ttk.Entry(grid_f, textvariable=self.var_qt_lon, width=13).grid(row=0, column=3, sticky="w", padx=(6, 8))

        def paste_gmaps_qt():
            try:
                clip = self.root.clipboard_get()
            except Exception:
                clip = ""
            parsed = self._parse_latlon_pair(clip)
            if parsed:
                self.var_qt_lat.set(f"{parsed[0]:.6f}")
                self.var_qt_lon.set(f"{parsed[1]:.6f}")
            else:
                messagebox.showwarning(self.tr("msg_warn"), self.tr("qt_err_coords"), parent=dlg)

        ttk.Button(grid_f, text=self.tr("qt_fav_paste"), command=paste_gmaps_qt).grid(row=0, column=4, sticky="e")

        ttk.Label(grid_f, text=self.tr("qt_radius")).grid(row=1, column=0, sticky="w", pady=3)
        ttk.Spinbox(grid_f, from_=0.5, to=15.0, increment=0.5, textvariable=self.var_qt_radius, width=8).grid(
            row=1, column=1, sticky="w", padx=6
        )

        ttk.Label(grid_f, text="Synth Scale:").grid(row=1, column=2, sticky="w", pady=3)
        ttk.Combobox(
            grid_f,
            textvariable=self.var_qt_scale,
            values=["macro", "medium", "close"],
            state="readonly",
            width=10,
        ).grid(row=1, column=3, sticky="w", padx=6)

        ttk.Label(frm, text=self.tr("qt_mode")).pack(anchor="w", pady=(8, 2))
        ttk.Radiobutton(frm, text=self.tr("qt_mode_pbf"), variable=self.var_qt_mode, value="pbf").pack(anchor="w")
        ttk.Radiobutton(frm, text=self.tr("qt_mode_synth"), variable=self.var_qt_mode, value="synth").pack(anchor="w")

        def launch_test():
            try:
                lat = float(self.var_qt_lat.get().replace(",", "."))
                lon = float(self.var_qt_lon.get().replace(",", "."))
                rad = float(self.var_qt_radius.get())
                if not (-90 <= lat <= 90 and -180 <= lon <= 180 and rad > 0):
                    raise ValueError()
            except ValueError:
                messagebox.showerror(self.tr("msg_err"), self.tr("qt_err_coords"), parent=dlg)
                return

            mode = self.var_qt_mode.get()
            osmosis = self.var_osmosis.get().strip()
            pbf = self.var_pbf.get().strip()

            if not osmosis or not os.path.isfile(osmosis):
                messagebox.showerror(self.tr("msg_err"), self.tr("err_invalid_osmosis"), parent=dlg)
                return
            if mode == "pbf" and (not pbf or not os.path.isfile(pbf)):
                messagebox.showerror(self.tr("msg_err"), self.tr("err_invalid_pbf"), parent=dlg)
                return

            dlg.destroy()
            self._run_quick_test_worker(lat, lon, rad, mode, self.var_qt_scale.get(), pbf, osmosis)

        ttk.Button(frm, text=self.tr("qt_run"), style="Accent.TButton", command=launch_test).pack(pady=(14, 0))

    def _run_quick_test_worker(
        self, lat: float, lon: float, radius_km: float, mode: str, scale_preset: str, pbf: str, osmosis: str
    ):
        self._apply_profile_capabilities()
        self._save_persisted_settings()
        self._toggle_log_drawer(force_open=True)

        out_dir = os.path.join(self._get_target_output_dir(), "_QuickTest")
        os.makedirs(out_dir, exist_ok=True)
        work_dir = os.path.join(out_dir, "_config_xml")
        os.makedirs(work_dir, exist_ok=True)

        tag_xml, trans_xml, zoom_conf = self._generate_profile_xmls(work_dir)

        txt_key = ""
        if mode == "synth":
            osm_src, txt_key, (s_lat, w_lon, n_lat, e_lon) = generate_synthetic_test_osm(
                work_dir=out_dir,
                center_lat=lat,
                center_lon=lon,
                scale_preset=scale_preset,
                device_code=self.profile.code,
                include_water_poly=self.var_opt_water_poly.get(),
                include_waterways=(self.var_opt_waterways.get() if self.profile.supports_linear_waterways else False),
                include_green=self.var_opt_green.get(),
                include_service=self.var_opt_service.get(),
            )
            label = f"CALIB_{scale_preset.upper()}"
        else:
            osm_src = pbf
            s_lat, w_lon, n_lat, e_lon = build_radius_bbox(lat, lon, radius_km)
            label = f"TEST_{radius_km:.1f}km".replace(".", "p")

        test_filename = self.profile.format_filename(
            self.var_region_name.get() or "QuickTest",
            label,
            s_lat,
            w_lon,
            n_lat,
            e_lon,
        )
        out_map = os.path.join(out_dir, test_filename)
        bbox_str = f"{s_lat:.6f},{w_lon:.6f},{n_lat:.6f},{e_lon:.6f}"

        self.stop_event.clear()
        self.btn_run.config(state="disabled")
        self.btn_quick_test.config(state="disabled")
        self.btn_stop.config(state="normal")
        self.progress["maximum"] = 1
        self.progress["value"] = 0
        self.var_status.set(self.tr("qt_status_running", dev=self.profile.code))

        def worker():
            env = os.environ.copy()
            env["OSMOSIS_OPTS"] = f"-Xmx{self.var_xmx.get()}"
            osmosis_dir = os.path.dirname(osmosis)

            if mode == "synth":
                cmd = [
                    osmosis,
                    "--read-xml",
                    f"file={osm_src}",
                    "--mapfile-writer",
                    f"file={out_map}",
                    f"type={self.profile.writer_type}",
                    f"bbox={bbox_str}",
                    "simplification-factor=1.0",
                    f"zoom-interval-conf={zoom_conf}",
                    f"tag-conf-file={tag_xml}",
                ]
            else:
                cmd = [
                    osmosis,
                    "--read-pbf",
                    f"file={osm_src}",
                    "--bounding-box",
                    f"bottom={s_lat:.6f}",
                    f"left={w_lon:.6f}",
                    f"top={n_lat:.6f}",
                    f"right={e_lon:.6f}",
                    "completeWays=yes",
                    "completeRelations=yes",
                    "--tag-transform",
                    f"file={trans_xml}",
                    "--mapfile-writer",
                    f"file={out_map}",
                    f"type={self.profile.writer_type}",
                    f"bbox={bbox_str}",
                    "simplification-factor=1.0",
                    f"zoom-interval-conf={zoom_conf}",
                    f"tag-conf-file={tag_xml}",
                ]

            self.log_queue.put(f"\n=== [QUICK TEST] {test_filename} (BBOX: {bbox_str}) ===\n")
            if txt_key:
                self.log_queue.put(f"[KEY] Zonal calibration guide: {txt_key}\n")
            ok_count = 0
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
                if proc.stdout:
                    for line in proc.stdout:
                        self.log_queue.put(line)
                proc.wait()
                if proc.returncode == 0 and os.path.isfile(out_map):
                    sz_kb = os.path.getsize(out_map) / 1024.0
                    self.log_queue.put(f"[OK] Quick test ready: {out_map} ({sz_kb:.1f} KB)\n")
                    ok_count = 1
                else:
                    self.log_queue.put(f"[ERROR] Quick test failed (code {proc.returncode})\n")
            except Exception as exc:
                self.log_queue.put(f"[EXCEPTION] {exc}\n")

            self.root.after(0, lambda: self.progress.configure(value=1))
            self.root.after(0, lambda: self._on_worker_finished(ok_count, out_dir))

        self.worker_thread = threading.Thread(target=worker, daemon=True)
        self.worker_thread.start()

    def _open_output_folder(self):
        target = self._get_target_output_dir()
        if not os.path.isdir(target):
            target = self.var_out_root.get().strip() or self.default_out_root
            os.makedirs(target, exist_ok=True)
        if os.name == "nt":
            os.startfile(target)
        else:
            subprocess.Popen(["xdg-open", target])

    def _pick_and_inspect_map(self):
        init_dir = self._get_target_output_dir()
        if not os.path.isdir(init_dir):
            init_dir = self.base_dir
        path = filedialog.askopenfilename(
            initialdir=init_dir,
            title=self.tr("btn_inspect"),
            filetypes=[("Mapsforge MAP", "*.map"), ("All", "*.*")],
        )
        if not path:
            return
        info = inspect_map_file(path)
        self.txt_inspect.delete("1.0", "end")
        if self.profile.code == "NAV_PRO":
            valid_qk = bool(re.match(r"^[0-3]{5}\.map$", os.path.basename(path)))
            self.txt_inspect.insert("end", f"nav_pro_quadkey_z5_valid: {valid_qk}\n")
        for k, v in info.items():
            if isinstance(v, list):
                self.txt_inspect.insert("end", f"{k} ({len(v)}):\n")
                for item in v:
                    self.txt_inspect.insert("end", f"  - {item}\n")
            else:
                self.txt_inspect.insert("end", f"{k}: {v}\n")

    def _log(self, text: str):
        self.log_queue.put(text + ("\n" if not text.endswith("\n") else ""))

    def _clear_log(self):
        self.txt_log.delete("1.0", "end")

    def _poll_logs(self):
        while not self.log_queue.empty():
            line = self.log_queue.get_nowait()
            self.txt_log.insert("end", line)
            self.txt_log.see("end")
        self.root.after(120, self._poll_logs)