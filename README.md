# GPS Map Studio — Core Engine & Multi-Device Repository

**Bilingual Documentation: 🇺🇸 English | 🇧🇷 Português (Brasil)**

> **📌 Repository Branch Structure / Estrutura de Branches do Repositório:**
> * **`main` (this branch):** Shared core engine (`core/`), adaptive GUI (`ui/`), and bilingual dictionary (`i18n.py`).
> * **`cs600` branch:** Ready-to-run standalone build for **Coospo CS600** (`cs600_studio.py` + `core/devices/cs600.py`).
> * **`bsc300` branch:** Ready-to-run standalone build for **iGPSPORT BSC300 / BSC300T** (`bsc300_studio.py` + `core/devices/bsc300.py`).
> * **`navpro` branch:** Ready-to-run standalone build for **XOSS NAV Pro** (`navpro_studio.py` + `core/devices/navpro.py`).

---

## 🇺🇸 English — Project Overview, Branch Architecture & Setup

### 1. Project Origin & Objectives
**GPS Map Studio** is an open-source, double-click desktop application designed to generate up-to-date offline **Mapsforge (`.map`)** files from **OpenStreetMap (`.osm.pbf`)** data for budget GPS cycling computers (**Coospo CS600**, **iGPSPORT BSC300 / BSC300T**, and **XOSS NAV Pro**).

Official regional maps provided by cycling computer manufacturers are often outdated and omit rural gravel roads, singletracks, rivers, and local parks. At the same time, compiling raw OpenStreetMap extracts with default Osmosis parameters fails on these devices due to strict firmware render-themes, zoom-interval rules, and specialized filename encodings (such as Web Mercator Base36 or Level-5 Quadkeys).

**Core Objectives:**
1. **Zero Command-Line Friction:** Non-technical users launch the device-specific studio simply by **double-clicking** the `.py` launcher (`cs600_studio.py`, `bsc300_studio.py`, or `navpro_studio.py`) on Windows—no CMD commands or manual XML editing needed.
2. **Modular Core + Isolated Device Branches:** The `main` branch maintains the device-agnostic engine (`PBF reader`, `Osmosis runner`, `.MAP binary inspector`, `zonal calibration generator`, and `Tkinter GUI`), while each device branch adds only its own hardware profile and launcher.
3. **Hardware-Calibrated Tag Normalization:** Automatically rewrites OSM tags before compilation to match what each device's internal theme actually renders.

---

### 2. Base Repository Structure (`main` branch)
```text
gps-map-studio/
├── i18n.py                  # Bilingual dictionary (EN / PT-BR) & startup language dialog
├── core/
│   ├── __init__.py
│   ├── naming.py            # Country/region auto-detection, Base36 & Quadkey encoders
│   ├── pbf_reader.py        # Zero-dependency binary .osm.pbf BBOX extractor
│   ├── map_inspector.py     # Binary .map header, zoom-interval & tag table inspector
│   ├── quick_test.py        # Zonal A/B/C synthetic calibration & PBF micro-crop builder
│   ├── runner.py            # Background Osmosis executor (type=ram / type=hd + auto-resplit)
│   └── devices/
│       ├── __init__.py
│       └── base.py          # Abstract BaseDeviceProfile contract
├── ui/
│   ├── __init__.py
│   └── app_window.py        # Device-adaptive Tkinter graphical interface
├── .gitignore
├── LICENSE
└── README.md
```

---

### 3. Device Branches Overview
Switch to the branch matching your cycling computer (or download its ZIP directly from GitHub's branch selector):

| Branch | Target Device | Entrypoint (Double-Click) | Key Hardware Rules |
| :--- | :--- | :--- | :--- |
| **`cs600`** | **Coospo CS600** | `cs600_studio.py` | `zoom-interval-conf=12,12,13,14,14,14`, `type=ram`, free `*.map` naming, `motorway->trunk`, optional promotion of local roads to `tertiary` at `800 m`, `river/stream->cycleway` (blue), green polygons `-> natural=wood`. |
| **`bsc300`** | **iGPSPORT BSC300 / BSC300T** | `bsc300_studio.py` | `zoom-interval-conf=13,13,13,14,14,14`, `type=hd`, automatic 24-char Base36 regional filename (`<CC><REG4><YYMMDD><MERC_B36>.map`), `motorway->trunk`, trails `-> track`, green polygons `-> landuse=grass`. |
| **`navpro`** | **XOSS NAV Pro** | `navpro_studio.py` | Single interval `zoom-interval-conf=12,0,16` (`1.6 km` down to `50 m`), strict Level-5 Quadkey cells (`<quadkey>.map`, e.g. `21013.map`) with no sub-splitting, native blue `waterway=river` and native green polygons. |

---

### 4. Quick Installation & Usage
1. **Install Prerequisites:**
   * **Java 17+** ([Adoptium Temurin](https://adoptium.net/))
   * **Python 3.10+** ([python.org](https://www.python.org/downloads/) — check *"Add Python to PATH"*)
   * **Osmosis + Mapsforge Writer:** Extract `osmosis-0.49.2.zip` (or newer) inside the project folder and copy `mapsforge-map-writer-0.31.0-jar-with-dependencies.jar` into `osmosis-*\lib\default\`.
2. **Checkout or Download Your Device Branch:**
   ```bash
   git clone -b cs600 https://github.com/<your-user>/<your-repo>.git
   # Or replace `cs600` with `bsc300` or `navpro`
   ```
3. **Run via Double-Click:** Double-click `cs600_studio.py` (or `bsc300_studio.py` / `navpro_studio.py`) in Windows Explorer—no terminal required.

---

### 5. References & Prior Community Work
* **Hagensieker — Coospo CS600 Custom Maps Guide:** [https://hagensieker.com/2026/06/08/coospo-cs600-maps-building-a-custom-map/](https://hagensieker.com/2026/06/08/coospo-cs600-maps-building-a-custom-map/)
* **Se7enLC — Coospo Map Generation:** [https://github.com/Se7enLC/coospo-map-generation](https://github.com/Se7enLC/coospo-map-generation)
* **manujedi — BSC300-Maps:** [https://github.com/manujedi/BSC300-Maps](https://github.com/manujedi/BSC300-Maps)
* **adrianf0 — bsc300_maps:** [https://github.com/adrianf0/bsc300_maps](https://github.com/adrianf0/bsc300_maps)
* **OpenStreetMap, Mapsforge & Osmosis:** Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), compiled via [Osmosis](https://github.com/openstreetmap/osmosis) and [Mapsforge Map-Writer](https://github.com/mapsforge/mapsforge).

---

## 🇧🇷 Português — Visão Geral, Estrutura de Branches e Instalação

### 1. Estrutura de Branches do Repositório
Este repositório foi organizado com uma **branch base limpa (`main`)** contendo apenas o núcleo compartilhado, e **branches isoladas para cada ciclocomputador**:
* **`main` (esta branch):** motor compartilhado (`core/`), interface gráfica adaptativa (`ui/`) e dicionário bilíngue (`i18n.py`).
* **`cs600`:** versão pronta para **Coospo CS600** (abra com duplo clique em `cs600_studio.py`).
* **`bsc300`:** versão pronta para **iGPSPORT BSC300 / BSC300T** (abra com duplo clique em `bsc300_studio.py`).
* **`navpro`:** versão pronta para **XOSS NAV Pro** (abra com duplo clique em `navpro_studio.py`).

### 2. Como Baixar e Executar (Sem Precisar Abrir o CMD)
1. Instale o **Java 17+** ([Adoptium](https://adoptium.net/)) e o **Python 3.10+** ([python.org](https://www.python.org/downloads/)).
2. Extraia o **Osmosis** (`osmosis-0.49.2.zip` ou superior) dentro da pasta do projeto e copie o plugin `mapsforge-map-writer-0.31.0-jar-with-dependencies.jar` para `osmosis-*\lib\default\`.
3. Selecione a branch do seu aparelho no GitHub (`cs600`, `bsc300` ou `navpro`), baixe os arquivos e dê um **duplo clique** no arquivo `*_studio.py` correspondente pelo Explorador de Arquivos do Windows.

### 3. Referências e Trabalhos Anteriores da Comunidade
* **Hagensieker — Coospo CS600 Custom Maps Guide:** [https://hagensieker.com/2026/06/08/coospo-cs600-maps-building-a-custom-map/](https://hagensieker.com/2026/06/08/coospo-cs600-maps-building-a-custom-map/)
* **Se7enLC — Coospo Map Generation:** [https://github.com/Se7enLC/coospo-map-generation](https://github.com/Se7enLC/coospo-map-generation)
* **manujedi — BSC300-Maps:** [https://github.com/manujedi/BSC300-Maps](https://github.com/manujedi/BSC300-Maps)
* **adrianf0 — bsc300_maps:** [https://github.com/adrianf0/bsc300_maps](https://github.com/adrianf0/bsc300_maps)