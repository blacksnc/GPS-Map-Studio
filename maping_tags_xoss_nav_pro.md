# Perfil de Calibração & Renderização Real — XOSS NAV Pro (`1.6 km` até `25 m`)
# Calibration Profile & Real Firmware Rendering — XOSS NAV Pro (`1.6 km` down to `25 m`)

> **Idioma / Language:** [🇧🇷 Português](#-português--perfil-de-calibração-e-renderização-real-xoss-nav-pro) | [🇺🇸 English](#-english--calibration-profile--real-rendering-xoss-nav-pro)

---

## 🇧🇷 Português — Perfil de Calibração e Renderização Real (XOSS NAV Pro)

### 1. Perfil Técnico de Calibração do Hardware

| Parâmetro do Perfil | Valor Calibrado | Observação Prática |
| :--- | :--- | :--- |
| **ID / Perfil no Estúdio** | `NAV_PRO` (`XOSS NAV Pro`) | Lançador unificado `GPS_map_studio.py` ou `navpro_studio.py` |
| **Intervalo de Zoom (`zoom-interval-conf`)** | `12,0,16` | Intervalo único contínuo de `1.6 km` até `25 m` |
| **Escalas no Visor do Aparelho** | `1.6 km`, `800 m`, `400 m`, `200 m`, `100 m`, `50 m`, `25 m` | Suporta zoom fino até **`25 m`** (equivale ao `50 m` do CS600) |
| **Tipo de Compilação (`writer_type`)** | `ram` | Compilação em memória |
| **Nomenclatura & Grade** | `<quadkey>.map` (Quadkey Z5, ex.: `21013.map`) | Exatamente **1 arquivo por célula Quadkey nível 5**, sem subdivisão interna |
| **Camadas Ativas por Padrão** | 7 de 8 (`main`, `sec`, `local`, `trails`, `waterways`, `water_areas`, `vegetation`) | `railways` desativada (firmware não renderiza ferrovias) |

---

### 2. O Que o Firmware Realmente Renderiza vs. Mapa Final Calibrado

A tabela abaixo mostra **exatamente o que o tema interno do XOSS NAV Pro desenha na tela** quando recebe a tag pura (sem tradução) em cada escala, e qual transformação automática é aplicada para obter o **mapa final calibrado**:

| Zona / Código | Tag OSM Pura | 1.6 km | 800 m | 400 m | 200 m | 100 m | 50 m | 25 m | O Que o Firmware Desenha Nativamente | Resultado no Mapa Final Calibrado |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **A01–A02** | `motorway`, `motorway_link` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorado totalmente** pelo tema interno. | **Laranja escuro com borda + rótulo** desde `1.6 km` (convertido $\rightarrow$ `trunk`). |
| **A03–A04** | `trunk`, `trunk_link` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **Laranja escuro com borda + rótulo** (`A03:trunk`). | Mantido nativo (`1.6 km` $\rightarrow$ `25 m`). |
| **A05–A06** | `primary`, `primary_link` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **Laranja/âmbar + rótulo** (`A05:primary`). | Mantido nativo (`1.6 km` $\rightarrow$ `25 m`). |
| **A07–A08** | `secondary`, `secondary_link` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **Linha amarela** (sem rótulo no tema nativo). | Mantido nativo (`1.6 km` $\rightarrow$ `25 m`). |
| **A09–A10** | `tertiary`, `tertiary_link` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **Amarelo claro + rótulo** (`A09:tertiary` a partir de `800 m`). | Mantido nativo (`1.6 km` $\rightarrow$ `25 m`). |
| **A11–A15** | `unclassified`, `residential`, `living_street`, `pedestrian`, `service` | ❌ | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ | **Branco com borda cinza + rótulo** (`A11:unclassified`, `A12:residential`, `A13:living_street`) a partir de **`400 m`**. | Mantido nativo a partir de `400 m`. |
| **A16** | `highway=road` | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ | ✅ | **Linha branca/cinza + rótulo** (`A16:road`) a partir de **`100 m`**. | Mantido nativo a partir de `100 m`. |
| **A17–A18** | `highway=track`, `cycleway` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorados nativamente** em todos os zooms (nem linha nem nome). | **Linha fina + rótulo** a partir de `100 m` (convertidos $\rightarrow$ `path`). |
| **A19–A21** | `path`, `footway`, `bridleway` | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ | ✅ | **Linha fina + rótulo** (`A19:path`, `A21:bridleway`) a partir de **`100 m`**. | Mantido nativo a partir de `100 m`. |
| **A22** | `highway=steps` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorado nativamente** em todas as escalas. | **Linha fina + rótulo** a partir de `100 m` (convertido $\rightarrow$ `path`). |
| **B01–B04** | `river`, `stream`, `canal`, `drain` (linha) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **Linhas azuis nativas + rótulo** (`B01:river`) desde **`1.6 km`** até `25 m`. | Mantido nativo (nenhum truque necessário para rios!). |
| **B05** | `waterway=riverbank` (linha) | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorado** como linha aberta. | Usa a geometria fechada de área (`C02`). |
| **B06** | `natural=coastline` | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Linha azul fina + rótulo** (`B06:coastline` em `1.6 km`). | Mantido nativo. |
| **B07–B09** | `railway=rail`, `barrier=wall`, `barrier=fence` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorados** pelo firmware em todas as escalas. | Desativados no perfil NAV Pro. |
| **C01** | `natural=water` (área) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **Bloco azul sólido + rótulo** (`C01:water` em `1.6 km`). | Mantido nativo (`1.6 km` $\rightarrow$ `25 m`). |
| **C02** | `waterway=riverbank` (área) | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | **Contorno azul vazado** nativo (`1.6 km` até `100 m`). | Mantido nativo (rios largos renderizam com contorno azul). |
| **C03–C08** | `wood`, `forest`, `scrub`, `grassland`, `grass`, `meadow` | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **Blocos verdes sólidos** a partir de **`800 m`** (sem texto). | Mantido nativo (`800 m` $\rightarrow$ `25 m`). |
| **C10–C11** | `leisure=park`, `leisure=nature_reserve` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorados nativamente** pelo tema interno. | **Blocos verdes sólidos** a partir de `800 m` (convertidos $\rightarrow$ `natural=wood`). |
| **C09 / C12** | `landuse=farmland`, `landuse=residential` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorados** pelo firmware. | Omitidos para manter o `.map` leve. |
| **P01–P10** | POIs de ciclismo (`peak`, `drinking_water`, `bicycle`, etc.) | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Nenhum ícone ou rótulo de POI renderiza** no tema base. | Bloco `<pois>` omitido no perfil NAV Pro. |

---

## 🇺🇸 English — Calibration Profile & Real Rendering (XOSS NAV Pro)

### 1. Hardware Calibration Profile

| Profile Parameter | Calibrated Value | Practical Notes |
| :--- | :--- | :--- |
| **Studio Profile ID** | `NAV_PRO` (`XOSS NAV Pro`) | Unified launcher `GPS_map_studio.py` or `navpro_studio.py` |
| **Zoom Interval (`zoom-interval-conf`)** | `12,0,16` | Single contiguous interval from `1.6 km` down to `25 m` |
| **On-Device Zoom Scales** | `1.6 km`, `800 m`, `400 m`, `200 m`, `100 m`, `50 m`, `25 m` | Supports fine zoom down to **`25 m`** (matches CS600 `50 m`) |
| **Writer Type (`writer_type`)** | `ram` | In-memory compilation |
| **Naming & Grid Rule** | `<quadkey>.map` (Level-5 Quadkey, e.g., `21013.map`) | Exactly **1 file per Level-5 Quadkey cell**, no internal splitting |
| **Default Active Layers** | 7 of 8 (`main`, `sec`, `local`, `trails`, `waterways`, `water_areas`, `vegetation`) | `railways` disabled (firmware does not render rail tracks) |

---

### 2. What the Firmware Actually Renders vs. Final Calibrated Map

The table below shows **what the XOSS NAV Pro internal theme natively draws on screen** when fed raw OSM tags (unfiltered) at each scale, alongside the **final calibrated output** produced by the studio:

| Zone / Code | Raw OSM Tag | 1.6 km | 800 m | 400 m | 200 m | 100 m | 50 m | 25 m | Native Firmware Rendering | Final Calibrated Map Result |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **A01–A02** | `motorway`, `motorway_link` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Completely ignored** by internal theme. | **Dark orange with casing + label** from `1.6 km` (converted $\rightarrow$ `trunk`). |
| **A03–A04** | `trunk`, `trunk_link` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **Dark orange with casing + label** (`A03:trunk`). | Kept native (`1.6 km` $\rightarrow$ `25 m`). |
| **A05–A06** | `primary`, `primary_link` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **Orange/amber + label** (`A05:primary`). | Kept native (`1.6 km` $\rightarrow$ `25 m`). |
| **A07–A08** | `secondary`, `secondary_link` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **Yellow line** (no label in native theme). | Kept native (`1.6 km` $\rightarrow$ `25 m`). |
| **A09–A10** | `tertiary`, `tertiary_link` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **Light-yellow + label** (`A09:tertiary` from `800 m`). | Kept native (`1.6 km` $\rightarrow$ `25 m`). |
| **A11–A15** | `unclassified`, `residential`, `living_street`, `pedestrian`, `service` | ❌ | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ | **White with gray casing + label** (`A11:unclassified`, `A12:residential`, `A13:living_street`) from **`400 m`**. | Kept native from `400 m`. |
| **A16** | `highway=road` | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ | ✅ | **White/gray line + label** (`A16:road`) from **`100 m`**. | Kept native from `100 m`. |
| **A17–A18** | `highway=track`, `cycleway` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Natively ignored** across all zoom levels (no line or label). | **Thin line + label** from `100 m` (converted $\rightarrow$ `path`). |
| **A19–A21** | `path`, `footway`, `bridleway` | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ | ✅ | **Thin line + label** (`A19:path`, `A21:bridleway`) from **`100 m`**. | Kept native from `100 m`. |
| **A22** | `highway=steps` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Natively ignored** across all scales. | **Thin line + label** from `100 m` (converted $\rightarrow$ `path`). |
| **B01–B04** | `river`, `stream`, `canal`, `drain` (line) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **Native blue lines + label** (`B01:river`) from **`1.6 km`** down to `25 m`. | Kept native (no remap trick needed for rivers!). |
| **B05** | `waterway=riverbank` (line) | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignored** as an open line. | Handled via closed polygon (`C02`). |
| **B06** | `natural=coastline` | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Thin blue line + label** (`B06:coastline` at `1.6 km`). | Kept native. |
| **B07–B09** | `railway=rail`, `barrier=wall`, `barrier=fence` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignored** by firmware across all scales. | Disabled in NAV Pro profile. |
| **C01** | `natural=water` (area) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **Solid blue block + label** (`C01:water` at `1.6 km`). | Kept native (`1.6 km` $\rightarrow$ `25 m`). |
| **C02** | `waterway=riverbank` (area) | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | **Native hollow blue outline** (`1.6 km` down to `100 m`). | Kept native (wide rivers render with blue outline). |
| **C03–C08** | `wood`, `forest`, `scrub`, `grassland`, `grass`, `meadow` | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **Solid green blocks** starting at **`800 m`** (no text). | Kept native (`800 m` $\rightarrow$ `25 m`). |
| **C10–C11** | `leisure=park`, `leisure=nature_reserve` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Natively ignored** by internal theme. | **Solid green blocks** from `800 m` (converted $\rightarrow$ `natural=wood`). |
| **C09 / C12** | `landuse=farmland`, `landuse=residential` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignored** by firmware. | Omitted to keep `.map` lightweight. |
| **P01–P10** | Cycling POIs (`peak`, `drinking_water`, `bicycle`, etc.) | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | **No POI icons or text labels rendered** by base theme. | `<pois>` block omitted in NAV Pro profile. |