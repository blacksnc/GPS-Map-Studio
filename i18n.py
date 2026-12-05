"""
Bilingual strings (PT-BR & EN) and startup language launcher dialog.
"""

import json
import os
import sys
import tkinter as tk
from tkinter import ttk

TRANSLATIONS = {
    "pt": {
        "launcher_title": "GPS Map Studio — Idioma / Language",
        "launcher_prompt": "Selecione o idioma / Select language:",
        "launcher_remember": "Lembrar minha escolha na próxima abertura",
        "launcher_start": "Iniciar / Start",
        "tab_main": "1. Gerar Mapas",
        "tab_grid": "2. Grade & Prévia",
        "tab_env": "3. Ambiente & Caminhos",
        "tab_inspect": "4. Inspetor .MAP",
        "grp_files": "Mapa de Entrada, Perfil & Região",
        "lbl_pbf": "Arquivo .osm.pbf:",
        "lbl_osmosis": "Executável osmosis.bat:",
        "lbl_out_root": "Pasta Raiz de Saída:",
        "btn_browse": "Procurar...",
        "btn_folder": "Pasta...",
        "lbl_device": "Dispositivo:",
        "lbl_preset": "Preset:",
        "preset_custom": "Personalizado",
        "preset_gravel": "Gravel / MTB",
        "preset_road": "Estrada / Speed",
        "preset_light": "Ultra-leve (<50MB)",
        "lbl_region": "Região:",
        "lbl_bsc_auto": "Prefixo BSC300:",
        "dest_preview": "Saída: {path}",
        "grp_bbox": "Área Geográfica (BBOX) & Divisão",
        "lbl_min_lat": "Sul (Min Lat):",
        "lbl_min_lon": "Oeste (Min Lon):",
        "lbl_max_lat": "Norte (Max Lat):",
        "lbl_max_lon": "Leste (Max Lon):",
        "btn_read_bbox": "Ler do PBF",
        "btn_center_radius": "Colar Centro + Raio...",
        "dlg_cr_title": "Enquadrar por Coordenada Central + Raio",
        "dlg_cr_paste": "Cole coordenada do Google Maps (ex.: -15.7939, -47.8828):",
        "dlg_cr_radius": "Raio (km):",
        "dlg_cr_apply": "Aplicar BBOX",
        "est_live_ok": "📦 Previsão: {count} arquivo(s) (~{mb:.1f} MB máx/tile)",
        "est_live_split": "⚠️ Previsão: {count} arquivo(s) — subdividido para caber em < {limit:.0f} MB",
        "est_live_warn": "⚠️ Previsão: {count} arquivo(s) (~{mb:.1f} MB) — excede {limit:.0f} MB (não divisível neste GPS)",
        "lbl_rows": "Linhas:",
        "lbl_cols": "Colunas:",
        "chk_auto_split": "Auto-dividir se >",
        "lbl_xmx": "MB  |  JVM (-Xmx):",
        "btn_calc_grid": "Calcular Grade",
        "grp_layers": "Camadas & Escala de Aparição no Aparelho",
        "lbl_road_primary": "Vias principais (trunk, primary, motorway->trunk)",
        "lbl_road_sec": "Vias secundárias e terciárias (secondary, tertiary)",
        "lbl_road_local": "Vias locais e estradões (residential, unclassified, track)",
        "lbl_road_trail": "Trilhas e ciclovias (path, footway, bridleway, cycleway)",
        "chk_water_poly": "Polígonos de água (natural=water)",
        "chk_waterways": "Cursos d'água lineares (river, stream, canal)",
        "chk_green": "Áreas verdes e parques (normalizado por aparelho)",
        "chk_service": "Vias de serviço internas (highway=service)",
        "chk_labels": "Incluir rótulos de nomes das vias (name)",
        "lbl_zoom": "Aparecer em:",
        "zoom_12_std": "800m (Zoom 12)",
        "zoom_12_nav": "1.6km / 800m (Zoom 12)",
        "zoom_12_cs_local": "800m (Z12 — cor tertiary)",
        "zoom_13_std": "400m (Zoom 13)",
        "zoom_14_std": "200m (Zoom 14)",
        "btn_toggle_log": "Mostrar / Ocultar Log",
        "btn_run": "▶ Gerar Mapas",
        "btn_stop": "■ Parar",
        "btn_clear_log": "Limpar Log",
        "btn_open_out": "Abrir Pasta",
        "btn_health": "🩺 Testar Ambiente",
        "btn_quick_test": "⚡ Teste Rápido",
        "btn_lang": "🌐 EN / PT",
        "qt_title": "Gerar Mapa de Teste Rápido no Dispositivo",
        "qt_desc": "Gera um mapa leve (~50 KB a 2 MB) em segundos usando as exatas regras de zoom, cores e normalização selecionadas na tela principal:",
        "qt_lat": "Latitude Central:",
        "qt_lon": "Longitude Central:",
        "qt_radius": "Raio do Recorte (km):",
        "qt_fav_lbl": "Coordenadas Favoritas (Mapa de Teste):",
        "qt_fav_name": "Nome do ponto (ex.: Casa / Trilha):",
        "qt_fav_save": "Salvar Favorito",
        "qt_fav_del": "Remover",
        "qt_fav_paste": "Colar do Google Maps",
        "qt_mode": "Modo de Teste:",
        "qt_mode_pbf": "Micro-recorte real do .osm.pbf ao redor do ponto (3–8 seg)",
        "qt_mode_synth": "Grade sintética instantânea (não precisa de .osm.pbf — 1–2 seg)",
        "qt_run": "⚡ Gerar Arquivo de Teste",
        "qt_err_coords": "Informe Latitude, Longitude e Raio válidos.",
        "qt_status_running": "Gerando mapa de teste rápido para {dev}...",
        "grp_log": "Log de Execução",
        "status_ready": "Pronto. Selecione o .osm.pbf, configure os zooms/camadas e clique em Gerar Mapas.",
        "status_running": "Gerando {total} mapa(s) em {path}...",
        "status_stopping": "Solicitando interrupção...",
        "status_done": "Concluído: {ok} arquivo(s) final(is) pronto(s) em {path}. Pronto para próxima geração.",
        "btn_refresh_grid": "Atualizar Pré-visualização da Grade",
        "grid_summary": "Total: {count} arquivo(s) .map | Dispositivo: {dev}",
        "col_grid": "Grade",
        "col_file": "Nome do .map",
        "col_bbox": "BBOX (S, O, N, L)",
        "col_mb": "Est. MB",
        "btn_inspect": "Inspecionar Arquivo .map...",
        "msg_warn": "Aviso",
        "msg_err": "Erro",
        "msg_info": "Informação",
        "msg_done_title": "Processamento Finalizado",
        "health_title": "Diagnóstico de Ambiente",
        "health_java_ok": "Java encontrado no PATH.",
        "health_java_fail": "Java NÃO encontrado no PATH. Instale o OpenJDK 17+.",
        "health_osm_ok": "osmosis.bat encontrado.",
        "health_osm_fail": "osmosis.bat NÃO encontrado no caminho informado.",
        "health_jar_ok": "Plugin Mapsforge encontrado: {jar}",
        "health_jar_fail": "Plugin mapsforge-map-writer-*.jar NÃO encontrado em lib\\ (ou lib\\default\\)!",
        "err_invalid_pbf": "Selecione um arquivo .osm.pbf válido.",
        "err_invalid_osmosis": "Selecione o executável osmosis.bat válido.",
        "err_invalid_num": "Verifique os valores numéricos de BBOX, linhas, colunas e MB.",
        "err_invalid_bbox": "Coordenadas inválidas: Min deve ser menor que Max.",
        "info_no_bbox": "O cabeçalho do PBF não possui BBOX explícito. Informe as coordenadas manualmente.",
        "info_running": "Já existe uma geração em andamento.",
        "dev_note_cs600": "Perfil CS600 (12,12,13,14,14,14): motorway->trunk; Sec/Terc nativas em 800m (z=12); verdes->wood; river/stream->cycleway.",
        "dev_note_bsc300": "Perfil BSC300 (13,13,13,14,14,14): Base36 auto; motorway->trunk; trilhas->track; verdes->grass (400m); sem waterway linear.",
        "dev_note_navpro": "Perfil XOSS NAV Pro (intervalo único 12,0,16): Quadkey Z5; exibe vias e river azul desde 1.6km/800m; verdes->grass/park.",
    },
    "en": {
        "launcher_title": "GPS Map Studio — Language / Idioma",
        "launcher_prompt": "Select language / Selecione o idioma:",
        "launcher_remember": "Remember my choice on next startup",
        "launcher_start": "Start / Iniciar",
        "tab_main": "1. Build Maps",
        "tab_grid": "2. Grid & Preview",
        "tab_env": "3. Environment & Paths",
        "tab_inspect": "4. .MAP Inspector",
        "grp_files": "Input Map, Preset & Region",
        "lbl_pbf": ".osm.pbf File:",
        "lbl_osmosis": "Osmosis (osmosis.bat):",
        "lbl_out_root": "Output Root Folder:",
        "btn_browse": "Browse...",
        "btn_folder": "Folder...",
        "lbl_device": "Device:",
        "lbl_preset": "Preset:",
        "preset_custom": "Custom",
        "preset_gravel": "Gravel / MTB",
        "preset_road": "Road Cycling",
        "preset_light": "Ultra-Light (<50MB)",
        "lbl_region": "Region:",
        "lbl_bsc_auto": "BSC300 Prefix:",
        "dest_preview": "Output: {path}",
        "grp_bbox": "Geographic Area (BBOX) & Quadrant Split",
        "lbl_min_lat": "South (Min Lat):",
        "lbl_min_lon": "West (Min Lon):",
        "lbl_max_lat": "North (Max Lat):",
        "lbl_max_lon": "East (Max Lon):",
        "btn_read_bbox": "Read from PBF",
        "btn_center_radius": "Paste Center + Radius...",
        "dlg_cr_title": "Frame by Center Coordinate + Radius",
        "dlg_cr_paste": "Paste Google Maps coordinate (e.g., -15.7939, -47.8828):",
        "dlg_cr_radius": "Radius (km):",
        "dlg_cr_apply": "Apply BBOX",
        "est_live_ok": "📦 Estimate: {count} file(s) (~{mb:.1f} MB max/tile)",
        "est_live_split": "⚠️ Estimate: {count} file(s) — auto-split to stay < {limit:.0f} MB",
        "est_live_warn": "⚠️ Estimate: {count} file(s) (~{mb:.1f} MB) — exceeds {limit:.0f} MB (single cell only)",
        "lbl_rows": "Rows:",
        "lbl_cols": "Cols:",
        "chk_auto_split": "Auto-split if >",
        "lbl_xmx": "MB  |  JVM (-Xmx):",
        "btn_calc_grid": "Calculate Grid",
        "grp_layers": "Map Layers & Device Appearance Scale",
        "lbl_road_primary": "Major highways (trunk, primary, motorway->trunk)",
        "lbl_road_sec": "Secondary & tertiary roads (secondary, tertiary)",
        "lbl_road_local": "Local roads & gravel tracks (residential, unclassified, track)",
        "lbl_road_trail": "Trails & cycleways (path, footway, bridleway, cycleway)",
        "chk_water_poly": "Water polygons (natural=water)",
        "chk_waterways": "Linear waterways (river, stream, canal)",
        "chk_green": "Green areas & parks (auto-normalized per device)",
        "chk_service": "Service roads (highway=service)",
        "chk_labels": "Include road name labels (name)",
        "lbl_zoom": "Appear at:",
        "zoom_12_std": "800m (Zoom 12)",
        "zoom_12_nav": "1.6km / 800m (Zoom 12)",
        "zoom_12_cs_local": "800m (Z12 — tertiary color)",
        "zoom_13_std": "400m (Zoom 13)",
        "zoom_14_std": "200m (Zoom 14)",
        "btn_toggle_log": "Show / Hide Log",
        "btn_run": "▶ Build Maps",
        "btn_stop": "■ Stop",
        "btn_clear_log": "Clear Log",
        "btn_open_out": "Open Folder",
        "btn_health": "🩺 Check Environment",
        "btn_quick_test": "⚡ Quick Test",
        "btn_lang": "🌐 PT / EN",
        "qt_title": "Generate Quick Device Test Map",
        "qt_desc": "Builds a lightweight map (~50 KB to 2 MB) in seconds using the exact zoom, color, and normalization settings selected on the main screen:",
        "qt_lat": "Center Latitude:",
        "qt_lon": "Center Longitude:",
        "qt_radius": "Crop Radius (km):",
        "qt_fav_lbl": "Favorite Coordinates (Test Map Only):",
        "qt_fav_name": "Spot name (e.g., Home / Trailhead):",
        "qt_fav_save": "Save Favorite",
        "qt_fav_del": "Remove",
        "qt_fav_paste": "Paste from Google Maps",
        "qt_mode": "Test Mode:",
        "qt_mode_pbf": "Real .osm.pbf micro-crop around coordinate (3–8 sec)",
        "qt_mode_synth": "Instant synthetic calibration grid (no .osm.pbf needed — 1–2 sec)",
        "qt_run": "⚡ Build Test Map",
        "qt_err_coords": "Please enter valid Latitude, Longitude, and Radius values.",
        "qt_status_running": "Building quick test map for {dev}...",
        "grp_log": "Execution Log",
        "status_ready": "Ready. Select an .osm.pbf file, tune zooms/layers and click Build Maps.",
        "status_running": "Building {total} map(s) into {path}...",
        "status_stopping": "Requesting cancellation...",
        "status_done": "Finished: {ok} final file(s) ready in {path}. Ready for next batch.",
        "btn_refresh_grid": "Refresh Grid Preview",
        "grid_summary": "Total: {count} .map file(s) | Device: {dev}",
        "col_grid": "Grid",
        "col_file": ".map Filename",
        "col_bbox": "BBOX (S, W, N, E)",
        "col_mb": "Est. MB",
        "btn_inspect": "Inspect .map File...",
        "msg_warn": "Warning",
        "msg_err": "Error",
        "msg_info": "Information",
        "msg_done_title": "Build Completed",
        "health_title": "Environment Health Check",
        "health_java_ok": "Java found on system PATH.",
        "health_java_fail": "Java NOT found on PATH. Install OpenJDK 17+.",
        "health_osm_ok": "osmosis.bat found.",
        "health_osm_fail": "osmosis.bat NOT found at specified path.",
        "health_jar_ok": "Mapsforge plugin found: {jar}",
        "health_jar_fail": "Plugin mapsforge-map-writer-*.jar NOT found inside lib\\ (or lib\\default\\)!",
        "err_invalid_pbf": "Please select a valid .osm.pbf file.",
        "err_invalid_osmosis": "Please select a valid osmosis.bat executable.",
        "err_invalid_num": "Please check numeric values for BBOX, rows, columns and MB.",
        "err_invalid_bbox": "Invalid coordinates: Min must be strictly less than Max.",
        "info_no_bbox": "No explicit BBOX found in PBF header. Please enter coordinates manually.",
        "info_running": "A map generation batch is already running.",
        "dev_note_cs600": "CS600 Profile (12,12,13,14,14,14): motorway->trunk; native Sec/Tert at 800m (z=12); green->wood; river/stream->cycleway.",
        "dev_note_bsc300": "BSC300 Profile (13,13,13,14,14,14): Auto Base36; motorway->trunk; trails->track; green->grass (400m); no linear waterways.",
        "dev_note_navpro": "XOSS NAV Pro Profile (single interval 12,0,16): Quadkey Z5; renders roads & blue river from 1.6km/800m; green->grass/park.",
    },
}


def select_language_launcher(config_path: str) -> str | None:
    for arg in sys.argv[1:]:
        if arg.lower() in ("--en", "--lang=en"):
            return "en"
        if arg.lower() in ("--pt", "--lang=pt"):
            return "pt"

    existing_cfg: dict = {}
    if os.path.isfile(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                existing_cfg = json.load(f)
            if existing_cfg.get("remember") and existing_cfg.get("lang") in ("pt", "en"):
                return existing_cfg["lang"]
        except Exception:
            pass

    chosen: dict[str, str | None] = {"lang": None}

    win = tk.Tk()
    win.title(TRANSLATIONS["pt"]["launcher_title"])
    win.geometry("420x195")
    win.resizable(False, False)

    win.update_idletasks()
    x = (win.winfo_screenwidth() - 420) // 2
    y = (win.winfo_screenheight() - 195) // 2
    win.geometry(f"+{x}+{y}")

    var_lang = tk.StringVar(value=existing_cfg.get("lang", "pt"))
    var_rem = tk.BooleanVar(value=False)

    frm = ttk.Frame(win, padding=16)
    frm.pack(fill="both", expand=True)

    ttk.Label(frm, text="GPS Map Studio v4.6", font=("Segoe UI", 12, "bold")).pack(pady=(0, 6))
    ttk.Label(frm, text=TRANSLATIONS["pt"]["launcher_prompt"]).pack(pady=(0, 8))

    frm_radios = ttk.Frame(frm)
    frm_radios.pack(pady=4)
    ttk.Radiobutton(frm_radios, text="Português (PT-BR)", variable=var_lang, value="pt").pack(side="left", padx=12)
    ttk.Radiobutton(frm_radios, text="English (EN)", variable=var_lang, value="en").pack(side="left", padx=12)

    ttk.Checkbutton(frm, text=TRANSLATIONS["pt"]["launcher_remember"], variable=var_rem).pack(pady=(6, 8))

    def on_confirm():
        chosen["lang"] = var_lang.get()
        existing_cfg["lang"] = chosen["lang"]
        existing_cfg["remember"] = bool(var_rem.get())
        try:
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(existing_cfg, f, indent=2)
        except Exception:
            pass
        win.destroy()

    ttk.Button(frm, text=TRANSLATIONS["pt"]["launcher_start"], command=on_confirm, width=20).pack()
    win.mainloop()
    return chosen["lang"]