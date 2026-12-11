# Perfil de Calibração & Renderização Real — iGPSPORT BSC300 / BSC300T (`800 m` até `50 m`)
# Calibration Profile & Real Firmware Rendering — iGPSPORT BSC300 / BSC300T (`800 m` down to `50 m`)

> **Idioma / Language:** [🇧🇷 Português](#-português--perfil-de-calibração-e-renderização-real-igpsport-bsc300--bsc300t) | [🇺🇸 English](#-english--calibration-profile--real-rendering-igpsport-bsc300--bsc300t)

---

## 🇧🇷 Português — Perfil de Calibração e Renderização Real (iGPSPORT BSC300 / BSC300T)

### 1. Perfil Técnico de Calibração do Hardware

| Parâmetro do Perfil | Valor Calibrado | Observação Prática |
| :--- | :--- | :--- |
| **ID / Perfil no Estúdio** | `BSC300` (`iGPSPORT BSC300 / BSC300T`) | Lançador unificado `GPS_map_studio.py` ou `bsc300_studio.py` |
| **Intervalo de Zoom (`zoom-interval-conf`)** | `13,13,13,14,14,14` | Cobertura contígua de `800 m` até `50 m` |
| **Escalas no Visor do Aparelho** | `800 m`, `400 m`, `200 m`, `100 m`, `50 m` | Menor escala física do firmware é **`50 m`** (fator `2×` sobre o CS600) |
| **Tipo de Compilação (`writer_type`)** | `hd` | Obrigatório para reconhecimento de arquivos `.map` no BSC300 |
| **Nomenclatura & Grade** | `<País2><Região4><AAMMDD><XXXYYYWWWZZZ>.map` (24 chars) | Geocode Base36 calculado na grade Web Mercator **Zoom 13 (`8192 × 8192`)** a partir do BBOX real do `.map` (offsets `44..59`) |
| **Camadas Ativas por Padrão** | 7 de 8 (`main`, `sec`, `local`, `trails`, `waterways`, `water_areas`, `vegetation`) | `railways` desativada (firmware ignora ferrovias) |

---

### 2. O Que o Firmware Realmente Renderiza vs. Mapa Final Calibrado

A tabela abaixo consolida a inspeção empírica das 5 escalas (`800 m` $\rightarrow$ `50 m`) no **iGPSPORT BSC300 / BSC300T**, mostrando o que o tema interno desenha quando recebe a tag pura e o resultado obtido com as traduções calibradas do estúdio:

| Zona / Código | Tag OSM Pura | 800 m | 400 m | 200 m | 100 m | 50 m | O Que o Firmware Desenha Nativamente | Resultado no Mapa Final Calibrado |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **A01–A02** | `motorway`, `motorway_link` | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorado totalmente** pelo tema interno. | **Barra amarela + rótulo** desde `800 m` (convertido $\rightarrow$ `trunk`). |
| **A03–A10** | `trunk`, `primary`, `secondary`, `tertiary` (+ `_link`) | ✅ | ✅ | ✅ | ✅ | ✅ | **Barras amarelas + rótulos** (`trunk_link`, `primary_link`, `secondary_link`, `tertiary_link`) em todas as escalas. | Mantido nativo (`800 m` $\rightarrow$ `50 m`). |
| **A11** | `highway=unclassified` | ❌ | ✅ | ✅ | ✅ | ✅ | **Linha cinza fina** já a partir de **`400 m`**, espessando em `200 m`–`50 m`. | Mantido nativo a partir de `400 m`. |
| **A12–A16** | `residential`, `living_street`, `pedestrian`, `service`, `road` | ❌ | ❌ | ✅ | ✅ | ✅ | **Barras brancas/cinzas paralelas** a partir de **`200 m`**. | Mantido nativo a partir de `200 m`. |
| **A17** | `highway=track` | ❌ | ✅ | ✅ | ✅ | ✅ | **Linha de terra/cascalho** visível já a partir de **`400 m`**. | Mantido nativo a partir de `400 m` (inclui `construction` $\rightarrow$ `track`). |
| **A18–A22** | `cycleway`, `path`, `footway`, `bridleway`, `steps` | ❌ | ❌ | ✅ | ✅ | ✅ | **Renderizam nativamente** de **`200 m` até `50 m`** sem poluir `400 m`. | Mantidos nativos (`200 m` $\rightarrow$ `50 m`). |
| **B01–B03** | `waterway=river`, `stream`, `canal` (linha) | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorados** pelo tema interno do BSC300. | **Linha azul royal nítida** de `800 m` até `50 m` (convertidos $\rightarrow$ `waterway=drain`). |
| **B04** | `waterway=drain` (linha) | ✅ | ✅ | ✅ | ✅ | ✅ | **Linha azul royal** visível em **todas as escalas (`800 m` $\rightarrow$ `50 m`)**! | Mantido nativo (usado como canal padrão para toda a hidrografia linear). |
| **B05–B09** | `riverbank` (linha), `coastline`, `rail`, `wall`, `fence` | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorados** como linhas abertas pelo firmware. | `riverbank` tratado como área (`C02`); `railways` desativada. |
| **C01** | `natural=water` (área) | ✅ | ✅ | ✅ | ✅ | ✅ | **Polígono ciano/azul sólido** em todas as escalas (`800 m` $\rightarrow$ `50 m`). | Mantido nativo (`800 m` $\rightarrow$ `50 m`). |
| **C02** | `waterway=riverbank` (área) | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorado** pelo tema interno do BSC300. | **Polígono ciano/azul sólido** desde `800 m` (convertido $\rightarrow$ `natural=water`). |
| **C03–C04** | `natural=wood`, `landuse=forest` (área) | ✅ | ✅ | ✅ | ✅ | ✅ | **Polígono verde sólido** em todas as escalas (`800 m` $\rightarrow$ `50 m`). | Mantido nativo (`800 m` $\rightarrow$ `50 m`). |
| **C05** | `natural=scrub` (área) | ❌ | ✅ | ✅ | ✅ | ✅ | **Polígono verde sólido** de **`400 m` até `50 m`** (oculta em `800 m`). | Normalizado $\rightarrow$ `natural=wood` para visibilidade contínua desde `800 m`. |
| **C06–C12** | `grassland`, `grass`, `meadow`, `farmland`, `park`, `nature_reserve`, `residential` | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorados totalmente** pelo firmware (inclusive `landuse=grass`). | Áreas verdes normalizadas $\rightarrow$ **`natural=wood`** (visíveis de `800 m` até `50 m`). |
| **P01–P10** | POIs de ciclismo (`peak`, `drinking_water`, `bicycle`, etc.) | ❌ | ❌ | ❌ | ❌ | ❌ | **Nenhum ícone ou rótulo de POI renderiza** no tema base. | Omitidos por padrão para manter o `.map` leve. |

---

## 🇺🇸 English — Calibration Profile & Real Rendering (iGPSPORT BSC300 / BSC300T)

### 1. Hardware Calibration Profile

| Profile Parameter | Calibrated Value | Practical Notes |
| :--- | :--- | :--- |
| **Studio Profile ID** | `BSC300` (`iGPSPORT BSC300 / BSC300T`) | Unified launcher `GPS_map_studio.py` or `bsc300_studio.py` |
| **Zoom Interval (`zoom-interval-conf`)** | `13,13,13,14,14,14` | Contiguous zoom coverage from `800 m` down to `50 m` |
| **On-Device Zoom Scales** | `800 m`, `400 m`, `200 m`, `100 m`, `50 m` | Lowest physical scale supported by firmware is **`50 m`** (`2×` factor vs. CS600) |
| **Writer Type (`writer_type`)** | `hd` | Mandatory for `.map` file recognition on BSC300 |
| **Naming & Grid Rule** | `<Country2><Region4><YYMMDD><XXXYYYWWWZZZ>.map` (24 chars) | Base36 geocode computed on Web Mercator **Zoom 13 (`8192 × 8192`)** from actual `.map` header BBOX (offsets `44..59`) |
| **Default Active Layers** | 7 of 8 (`main`, `sec`, `local`, `trails`, `waterways`, `water_areas`, `vegetation`) | `railways` disabled (firmware ignores rail tracks) |

---

### 2. What the Firmware Actually Renders vs. Final Calibrated Map

The table below summarizes the empirical verification across all 5 zoom scales (`800 m` $\rightarrow$ `50 m`) on **iGPSPORT BSC300 / BSC300T**, comparing raw OSM tags against the studio's calibrated output:

| Zone / Code | Raw OSM Tag | 800 m | 400 m | 200 m | 100 m | 50 m | Native Firmware Rendering | Final Calibrated Map Result |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **A01–A02** | `motorway`, `motorway_link` | ❌ | ❌ | ❌ | ❌ | ❌ | **Completely ignored** by internal theme. | **Yellow bar + label** from `800 m` (converted $\rightarrow$ `trunk`). |
| **A03–A10** | `trunk`, `primary`, `secondary`, `tertiary` (+ `_link`) | ✅ | ✅ | ✅ | ✅ | ✅ | **Yellow bars + labels** (`trunk_link`, `primary_link`, `secondary_link`, `tertiary_link`) across all scales. | Kept native (`800 m` $\rightarrow$ `50 m`). |
| **A11** | `highway=unclassified` | ❌ | ✅ | ✅ | ✅ | ✅ | **Thin gray line** starting at **`400 m`**, thickening at `200 m`–`50 m`. | Kept native from `400 m`. |
| **A12–A16** | `residential`, `living_street`, `pedestrian`, `service`, `road` | ❌ | ❌ | ✅ | ✅ | ✅ | **Parallel white/gray bars** starting at **`200 m`**. | Kept native from `200 m`. |
| **A17** | `highway=track` | ❌ | ✅ | ✅ | ✅ | ✅ | **Dirt/gravel track line** visible starting at **`400 m`**. | Kept native from `400 m` (includes `construction` $\rightarrow$ `track`). |
| **A18–A22** | `cycleway`, `path`, `footway`, `bridleway`, `steps` | ❌ | ❌ | ✅ | ✅ | ✅ | **Natively rendered** from **`200 m` down to `50 m`** without cluttering `400 m`. | Kept native (`200 m` $\rightarrow$ `50 m`). |
| **B01–B03** | `waterway=river`, `stream`, `canal` (line) | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignored** by BSC300 internal theme. | **Crisp royal-blue line** from `800 m` down to `50 m` (converted $\rightarrow$ `waterway=drain`). |
| **B04** | `waterway=drain` (line) | ✅ | ✅ | ✅ | ✅ | ✅ | **Royal-blue line** visible across **all scales (`800 m` $\rightarrow$ `50 m`)**! | Kept native (used as standard target for all linear waterways). |
| **B05–B09** | `riverbank` (line), `coastline`, `rail`, `wall`, `fence` | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignored** as open lines by firmware. | `riverbank` handled as polygon (`C02`); `railways` disabled. |
| **C01** | `natural=water` (area) | ✅ | ✅ | ✅ | ✅ | ✅ | **Solid cyan/blue polygon** across all scales (`800 m` $\rightarrow$ `50 m`). | Kept native (`800 m` $\rightarrow$ `50 m`). |
| **C02** | `waterway=riverbank` (area) | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignored** by BSC300 internal theme. | **Solid cyan/blue polygon** from `800 m` (converted $\rightarrow$ `natural=water`). |
| **C03–C04** | `natural=wood`, `landuse=forest` (area) | ✅ | ✅ | ✅ | ✅ | ✅ | **Solid green polygon** across all scales (`800 m` $\rightarrow$ `50 m`). | Kept native (`800 m` $\rightarrow$ `50 m`). |
| **C05** | `natural=scrub` (area) | ❌ | ✅ | ✅ | ✅ | ✅ | **Solid green polygon** from **`400 m` down to `50 m`** (hidden at `800 m`). | Normalized $\rightarrow$ `natural=wood` for continuous visibility from `800 m`. |
| **C06–C12** | `grassland`, `grass`, `meadow`, `farmland`, `park`, `nature_reserve`, `residential` | ❌ | ❌ | ❌ | ❌ | ❌ | **Completely ignored** by firmware (including `landuse=grass`). | Green polygons normalized $\rightarrow$ **`natural=wood`** (visible from `800 m` down to `50 m`). |
| **P01–P10** | Cycling POIs (`peak`, `drinking_water`, `bicycle`, etc.) | ❌ | ❌ | ❌ | ❌ | ❌ | **No POI icons or labels rendered** by base theme. | Omitted by default to keep `.map` lightweight. |