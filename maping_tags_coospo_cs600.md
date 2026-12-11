# Perfil de Calibração & Renderização Real — Coospo CS600 (`800 m` até `50 m`)
# Calibration Profile & Real Firmware Rendering — Coospo CS600 (`800 m` down to `50 m`)

> **Idioma / Language:** [🇧🇷 Português](#-português--perfil-de-calibração-e-renderização-real-coospo-cs600) | [🇺🇸 English](#-english--calibration-profile--real-rendering-coospo-cs600)

---

## 🇧🇷 Português — Perfil de Calibração e Renderização Real (Coospo CS600)

### 1. Perfil Técnico de Calibração do Hardware

| Parâmetro do Perfil | Valor Calibrado | Observação Prática |
| :--- | :--- | :--- |
| **ID / Perfil no Estúdio** | `CS600` (`Coospo CS600`) | Lançador unificado `GPS_map_studio.py` ou `cs600_studio.py` |
| **Intervalo de Zoom (`zoom-interval-conf`)** | `12,12,13,14,14,14` | Cobertura contígua de `800 m` até `50 m` |
| **Escalas no Visor do Aparelho** | `800 m`, `400 m`, `200 m`, `100 m`, `50 m` | Menor escala física do firmware é **`50 m`** |
| **Tipo de Compilação (`writer_type`)** | `ram` | Compilação rápida em memória |
| **Nomenclatura & Grade** | `<Regiao>_R01C01.map` (ou 24 chars BSC300) | Auto-divisão `< 95 MB` por arquivo com sobreposição |
| **Camadas Ativas por Padrão** | 8 de 8 (`main`, `sec`, `local`, `trails`, `waterways`, `water_areas`, `vegetation`, `railways`) | Único perfil com **`railways` ativa** a partir de `400 m` (Zoom 13) |

---

### 2. O Que o Firmware Realmente Renderiza vs. Mapa Final Calibrado

A tabela abaixo mostra **exatamente o que o tema interno do Coospo CS600 desenha na tela** quando recebe a tag pura (sem tradução) em cada escala, e qual transformação automática é aplicada para obter o **mapa final calibrado**:

| Zona / Código | Tag OSM Pura | 800 m | 400 m | 200 m | 100 m | 50 m | O Que o Firmware Desenha Nativamente | Resultado no Mapa Final Calibrado |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **A01–A02** | `motorway`, `motorway_link` | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorado totalmente** pelo tema interno. | **Vermelho/laranja + rótulo** desde `800 m` (convertido $\rightarrow$ `trunk`). |
| **A03–A04** | `trunk`, `trunk_link` | ✅ | ✅ | ✅ | ✅ | ✅ | **Linha vermelha/laranja + rótulo** (`A03:trunk`, `A04:trunk_link`). | Mantido nativo (`800 m` $\rightarrow$ `50 m`). |
| **A05–A06** | `primary`, `primary_link` | ✅ | ✅ | ✅ | ✅ | ✅ | **Linha laranja + rótulo** (`A05:primary`, `A06:primary_link`). | Mantido nativo (`800 m` $\rightarrow$ `50 m`). |
| **A07–A08** | `secondary`, `secondary_link` | ✅ | ✅ | ✅ | ✅ | ✅ | **Linha amarela/âmbar + rótulo** (`A07:secondary`, `A08:secondary_link`). | Mantido nativo (`800 m` $\rightarrow$ `50 m`). |
| **A09–A10** | `tertiary`, `tertiary_link` | ✅ | ✅ | ✅ | ✅ | ✅ | **Linha amarelo-clara + rótulo** (`A09:tertiary`, `A10:tertiary_link`). | Mantido nativo (`800 m` $\rightarrow$ `50 m`). |
| **A11–A15** | `unclassified`, `residential`, `living_street`, `pedestrian`, `service` | ❌ | ✅ | ✅ | ✅ | ✅ | **5 linhas brancas sólidas** a partir de **`400 m`**. | Mantido a partir de `400 m` *(opcional `800 m` rural via `tertiary`, deixa o arquivo mais pesado)*. |
| **A16** | `highway=road` | ❌ | ❌ | ✅ | ✅ | ✅ | **Linha branca pontilhada** a partir de **`200 m`**. | Mantido a partir de `200 m`. |
| **A17** | `highway=track` | ❌ | ❌ | ✅ | ✅ | ✅ | **Linha branca sólida** a partir de **`200 m`**. | Mantido a partir de `200 m` (inclui `construction` $\rightarrow$ `track`). |
| **A18** | `highway=cycleway` | ❌ | ❌ | ✅ | ✅ | ✅ | **Linha azul-ciano brilhante** a partir de **`200 m`**. | Ciclovias reais $\rightarrow$ `path` (pontilhado branco); `cycleway` reservada para rios! |
| **A19–A22** | `path`, `footway`, `bridleway`, `steps` | ❌ | ❌ | ✅ | ✅ | ✅ | **4 linhas brancas pontilhadas** a partir de **`200 m`** (inclui `steps`!). | Mantido a partir de `200 m` (inclui ciclovias convertidas $\rightarrow$ `path`). |
| **B01–B04** | `river`, `stream`, `canal`, `drain` (linha) | ❌ | ❌ | ❌ | ⚠️ | ❌ | **Praticamente invisível** como tag linear nativa (`river` só surge tênue em `100 m` na rotação). | **Linhas azuis brilhantes** a partir de `400 m`–`200 m` (convertidos $\rightarrow$ `cycleway`). |
| **B05** | `waterway=riverbank` (linha) | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorado** como linha aberta. | Usa a geometria fechada de área (`C02`). |
| **B06–B07** | `natural=coastline`, `railway=rail` | ❌ | ✅ | ✅ | ✅ | ✅ | **1 linha branca fina** à direita a partir de **`400 m`**. | **Ferrovias ativas** a partir de `400 m` (Zoom 13) como linha branca fina de referência. |
| **B08–B09** | `barrier=wall`, `barrier=fence` | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorados** em todas as escalas. | Ocultos para economizar espaço. |
| **C01** | `natural=water` (área) | ✅ | ✅ | ✅ | ✅ | ✅ | **Bloco azul sólido** em todas as escalas (`800 m` $\rightarrow$ `50 m`). | Mantido nativo (`800 m` $\rightarrow$ `50 m`). |
| **C02** | `waterway=riverbank` (área) | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorado totalmente** pelo firmware. | **Bloco azul sólido** desde `800 m` (convertido $\rightarrow$ `natural=water`). |
| **C03–C04** | `natural=wood`, `landuse=forest` | ✅ | ✅ | ✅ | ✅ | ✅ | **Blocos verdes sólidos** em todas as escalas (`800 m` $\rightarrow$ `50 m`). | Mantido nativo (`800 m` $\rightarrow$ `50 m`). |
| **C05–C11** | `scrub`, `grassland`, `grass`, `meadow`, `park`, `nature_reserve`, `orchard`, `vineyard` | ❌ | ❌ | ❌ | ❌ | ❌ | **Todos ignorados** nativamente pelo tema interno. | **Blocos verdes sólidos** desde `800 m` (convertidos $\rightarrow$ `natural=wood`). |
| **C09 / C12** | `landuse=farmland`, `landuse=residential` | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignorados** pelo firmware. | Omitidos para manter o `.map` leve. |
| **P01–P08** | POIs de ciclismo (`peak`, `drinking_water`, `bicycle`, `cafe`, etc.) | ❌ | ❌ | ❌ | ❌ | ❌ | **Nenhum ícone ou texto de POI renderiza** no tema base. | Omitidos por padrão para reduzir tamanho do arquivo. |

---

## 🇺🇸 English — Calibration Profile & Real Rendering (Coospo CS600)

### 1. Hardware Calibration Profile

| Profile Parameter | Calibrated Value | Practical Notes |
| :--- | :--- | :--- |
| **Studio Profile ID** | `CS600` (`Coospo CS600`) | Unified launcher `GPS_map_studio.py` or `cs600_studio.py` |
| **Zoom Interval (`zoom-interval-conf`)** | `12,12,13,14,14,14` | Contiguous zoom coverage from `800 m` down to `50 m` |
| **On-Device Zoom Scales** | `800 m`, `400 m`, `200 m`, `100 m`, `50 m` | Lowest physical scale supported by firmware is **`50 m`** |
| **Writer Type (`writer_type`)** | `ram` | Fast in-memory compilation |
| **Naming & Grid Rule** | `<Region>_R01C01.map` (or 24-char BSC300) | Auto-split `< 95 MB` per tile with edge overlap |
| **Default Active Layers** | 8 of 8 (`main`, `sec`, `local`, `trails`, `waterways`, `water_areas`, `vegetation`, `railways`) | Only profile with **`railways` enabled** from `400 m` (Zoom 13) |

---

### 2. What the Firmware Actually Renders vs. Final Calibrated Map

The table below shows **what the Coospo CS600 internal theme natively draws on screen** when fed raw OSM tags (unfiltered) at each scale, alongside the **final calibrated output** produced by the studio:

| Zone / Code | Raw OSM Tag | 800 m | 400 m | 200 m | 100 m | 50 m | Native Firmware Rendering | Final Calibrated Map Result |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **A01–A02** | `motorway`, `motorway_link` | ❌ | ❌ | ❌ | ❌ | ❌ | **Completely ignored** by internal theme. | **Red/orange + label** from `800 m` (converted $\rightarrow$ `trunk`). |
| **A03–A04** | `trunk`, `trunk_link` | ✅ | ✅ | ✅ | ✅ | ✅ | **Red/orange line + label** (`A03:trunk`, `A04:trunk_link`). | Kept native (`800 m` $\rightarrow$ `50 m`). |
| **A05–A06** | `primary`, `primary_link` | ✅ | ✅ | ✅ | ✅ | ✅ | **Orange line + label** (`A05:primary`, `A06:primary_link`). | Kept native (`800 m` $\rightarrow$ `50 m`). |
| **A07–A08** | `secondary`, `secondary_link` | ✅ | ✅ | ✅ | ✅ | ✅ | **Yellow/amber line + label** (`A07:secondary`, `A08:secondary_link`). | Kept native (`800 m` $\rightarrow$ `50 m`). |
| **A09–A10** | `tertiary`, `tertiary_link` | ✅ | ✅ | ✅ | ✅ | ✅ | **Light-yellow line + label** (`A09:tertiary`, `A10:tertiary_link`). | Kept native (`800 m` $\rightarrow$ `50 m`). |
| **A11–A15** | `unclassified`, `residential`, `living_street`, `pedestrian`, `service` | ❌ | ✅ | ✅ | ✅ | ✅ | **5 solid white lines** starting at **`400 m`**. | Kept from `400 m` *(optional `800 m` rural boost via `tertiary`, increases file weight)*. |
| **A16** | `highway=road` | ❌ | ❌ | ✅ | ✅ | ✅ | **Dotted white line** starting at **`200 m`**. | Kept from `200 m`. |
| **A17** | `highway=track` | ❌ | ❌ | ✅ | ✅ | ✅ | **Solid white line** starting at **`200 m`**. | Kept from `200 m` (includes `construction` $\rightarrow$ `track`). |
| **A18** | `highway=cycleway` | ❌ | ❌ | ✅ | ✅ | ✅ | **Bright cyan-blue line** starting at **`200 m`**. | Real cycleways $\rightarrow$ `path` (white dotted); `cycleway` reserved for rivers! |
| **A19–A22** | `path`, `footway`, `bridleway`, `steps` | ❌ | ❌ | ✅ | ✅ | ✅ | **4 dotted white lines** starting at **`200 m`** (includes `steps`!). | Kept from `200 m` (includes converted cycleways $\rightarrow$ `path`). |
| **B01–B04** | `river`, `stream`, `canal`, `drain` (line) | ❌ | ❌ | ❌ | ⚠️ | ❌ | **Virtually invisible** as native linear tag (`river` only appears faintly at `100 m` when rotated). | **Crisp blue lines** from `400 m`–`200 m` (converted $\rightarrow$ `cycleway`). |
| **B05** | `waterway=riverbank` (line) | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignored** as an open line. | Handled via closed polygon (`C02`). |
| **B06–B07** | `natural=coastline`, `railway=rail` | ❌ | ✅ | ✅ | ✅ | ✅ | **1 thin white line** on the right starting at **`400 m`**. | **Railways active** from `400 m` (Zoom 13) as a thin white reference line. |
| **B08–B09** | `barrier=wall`, `barrier=fence` | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignored** across all scales. | Hidden to save storage. |
| **C01** | `natural=water` (area) | ✅ | ✅ | ✅ | ✅ | ✅ | **Solid blue block** across all scales (`800 m` $\rightarrow$ `50 m`). | Kept native (`800 m` $\rightarrow$ `50 m`). |
| **C02** | `waterway=riverbank` (area) | ❌ | ❌ | ❌ | ❌ | ❌ | **Completely ignored** by firmware. | **Solid blue block** from `800 m` (converted $\rightarrow$ `natural=water`). |
| **C03–C04** | `natural=wood`, `landuse=forest` | ✅ | ✅ | ✅ | ✅ | ✅ | **Solid green blocks** across all scales (`800 m` $\rightarrow$ `50 m`). | Kept native (`800 m` $\rightarrow$ `50 m`). |
| **C05–C11** | `scrub`, `grassland`, `grass`, `meadow`, `park`, `nature_reserve`, `orchard`, `vineyard` | ❌ | ❌ | ❌ | ❌ | ❌ | **All ignored** natively by internal theme. | **Solid green blocks** from `800 m` (converted $\rightarrow$ `natural=wood`). |
| **C09 / C12** | `landuse=farmland`, `landuse=residential` | ❌ | ❌ | ❌ | ❌ | ❌ | **Ignored** by firmware. | Omitted to keep `.map` lightweight. |
| **P01–P08** | Cycling POIs (`peak`, `drinking_water`, `bicycle`, `cafe`, etc.) | ❌ | ❌ | ❌ | ❌ | ❌ | **No POI icons or text labels rendered** by base theme. | Omitted by default to save space. |