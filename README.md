# Coospo CS600 Map Studio — Offline Mapsforge (`.map`) Generator

**Bilingual Documentation: 🇺🇸 English | 🇧🇷 Português (Brasil)**

---

## 🇺🇸 English — Complete Guide, Origin, Hardware Calibration & Usage

### 1. Project Origin, Purpose & Objectives
**Coospo CS600 Map Studio** was born from a practical need faced by cyclists outside North America and Western Europe: official regional map updates provided by cycling computer manufacturers (affecting not only Coospo, but also devices such as iGPSPORT BSC300/T and XOSS NAV Pro) are often infrequent, overly simplified, or missing local gravel roads, singletracks, bridges, and rural trails mapped by the **OpenStreetMap (OSM)** community.

While the **Coospo CS600** uses the open **Mapsforge (`.map`)** vector format internally, simply compiling a raw OpenStreetMap `.osm.pbf` file with default Osmosis settings produces broken, unreadable, or blank maps on the device. Through systematic synthetic grid calibrations (`A/B/C` spatial test zones across `800 m`, `400 m`, `200 m`, `100 m`, and `50 m` scales), we reverse-engineered how the CS600 internal render theme interprets zoom intervals, highway hierarchies, water features, green areas, and street labels.

**Core Objectives of this Tool:**
1. **Zero Command-Line Friction (Non-Geek Friendly):** Eliminate complex CMD scripts, manual XML editing, and bounding-box math. On Windows, users simply **double-click `cs600_studio.py`** to launch the graphical interface.
2. **Hardware-Calibrated Tag Normalization:** Automatically rewrite OSM tags before compilation so that features ignored by the CS600 firmware (such as `motorway`, `scrub`, `park`, `meadow`, `river`, and `stream`) are translated into the exact tags the CS600 renders reliably.
3. **Safe File Sizing & Automatic Quadrant Splitting:** Automatically split large regions into multiple `< 95 MB` `.map` tiles so the CS600 memory buffer never freezes or crashes.
4. **Rapid On-Device Calibration & Inspection:** Provide a built-in **Quick Test** generator (real micro-crop or synthetic zonal grid with `.txt` answer key) and a binary **`.MAP` Inspector**.

---

### 2. Why Raw OpenStreetMap Data Must Be Transformed for the Coospo CS600
The Coospo CS600 firmware embeds a locked internal Mapsforge render-theme that recognizes only a narrow subset of OSM tags and enforces strict zoom rules:

* **Contiguous Zoom Interval Anchored at Zoom 12 (`12,12,13,14,14,14`):** The CS600 requires adjacent zoom intervals with no gaps between `maxZoom` and `minZoom`. Anchoring the base interval at `12` (`zoom-appear="12"`) is mandatory for major roads and labels to appear at the **`800 m`** zoom scale.
* **Motorways Are Ignored:** Standard `highway=motorway` and `motorway_link` are not rendered by the CS600 theme. This tool automatically converts them to `highway=trunk` so major divided highways remain visible in red/orange.
* **Native `800 m` Highway Hierarchy:** Unlike some devices that hide secondary/tertiary roads until `400 m`, the CS600 natively renders `trunk`, `primary`, `secondary`, and `tertiary` (plus `*_link`) at **`800 m`** with clear visual separation and labels.
* **Optional Promotion of Local Roads to `800 m`:** By default, `residential`, `unclassified`, and `track` appear at **`400 m` (`Zoom 13`)** in gray/light-blue. Selecting **`800m (Z12 — tertiary color)`** in the UI dropdown automatically promotes local/unclassified roads to `highway=tertiary` so rural gravel networks are visible even when zoomed out to `800 m`.
* **Trails & Cycleways:** `highway=track` is mapped to `unclassified` (continuous gray/light-blue line), while `highway=cycleway` is converted to `highway=path` (white dotted trail) so the `cycleway` slot can be repurposed for blue rivers.
* **Linear Waterways (`river`, `stream`, `canal`):** The CS600 theme has weak/missing support for `waterway=*` lines. When enabled, this tool remaps `river`, `stream`, and `canal` to `highway=cycleway`, which the CS600 renders as a crisp **blue line**.
* **Vegetation & Green Blocks:** The CS600 **only** renders `natural=wood` and `landuse=forest` as solid green polygons—ignoring `park`, `grass`, `meadow`, `scrub`, `grassland`, `farmland`, and `nature_reserve`. When green areas are enabled, all 23 green OSM tags are automatically normalized to `natural=wood` (`area=yes`).
* **POIs Omitted (`<pois>` empty):** Firmware testing confirmed that point POIs are not rendered on the CS600 map screen, so `<pois>` is kept empty to save storage and speed up map loading.

---

### 3. Complete Feature List
* **Double-Click Desktop GUI (`cs600_studio.py`):** No terminal or CMD required on Windows (once Python is installed, double-clicking `cs600_studio.py` opens the app directly).
* **Bilingual Interface (`PT-BR` / `EN`):** Switch languages anytime in the top-right corner without losing your parameters.
* **Automatic Osmosis Discovery:** Automatically finds any folder containing `osmosis` (e.g., `osmosis-0.49.2`, `osmosis-0.50.0`) inside the project or parent folder—upgrading Osmosis never breaks the configuration.
* **Smart Presets:** One-click tuning for **Gravel / MTB**, **Road Cycling**, **Ultra-Light (`< 50 MB`)**, or **Custom**.
* **Flexible BBOX Framing:**
  * Read full bounding box directly from `.osm.pbf` binary headers (`Read from PBF`).
  * Paste a center coordinate directly from Google Maps + radius in km (`Paste Center + Radius...`).
* **Real-Time Size & Tile Split Estimator:** Live indicator showing how many `.map` files will be generated and the estimated max size per tile (`< 95 MB`).
* **Automatic Post-Build Re-Splitting:** If a compiled `.map` still exceeds your MB threshold, the runner automatically subdivides that quadrant into 4 smaller tiles (`_Q1`..`_Q4`).
* **Quick Device Test (`⚡ Quick Test`):** Generate a lightweight test map in seconds—either a real `.osm.pbf` micro-crop around your saved favorite test coordinates or an instant synthetic zonal calibration grid (`Zones A, B, C` + `.txt` answer key).
* **Binary `.MAP` Inspector:** Inspect header version, creation date, embedded BBOX, zoom intervals, and tag tables of any `.map` file.

---

### 4. Repository Structure (Standalone CS600 Module)
```text
cs600-map-studio/
├── cs600_studio.py          # Double-click launcher for Coospo CS600
├── i18n.py                  # Bilingual dictionary (EN / PT-BR)
├── core/
│   ├── __init__.py
│   ├── naming.py            # Descriptive filename & folder sanitizer
│   ├── pbf_reader.py        # Binary .osm.pbf BBOX reader
│   ├── map_inspector.py     # Binary .map metadata inspector
│   ├── quick_test.py        # Zonal A/B/C synthetic & micro-crop test builder
│   ├── runner.py            # Background Osmosis executor + auto-resplit
│   └── devices/
│       ├── __init__.py
│       ├── base.py          # Device profile contract
│       └── cs600.py         # CS600 zoom (12,12,13,14,14,14) & XML rules
└── ui/
    ├── __init__.py
    └── app_window.py        # Adaptive graphical user interface
```

---

### 5. Step-by-Step Installation & Usage Guide

#### Step 1 — Prerequisites (One-Time Setup)
1. **Java 17 or newer:** Download and install from [Adoptium Temurin](https://adoptium.net/).
2. **Python 3.10 or newer:** Download from [python.org](https://www.python.org/downloads/) (check **"Add Python to PATH"** during installation).
3. **Osmosis + Mapsforge Writer Plugin:**
   * Download `osmosis-0.49.2.zip` (or newer) from [Osmosis Releases](https://github.com/openstreetmap/osmosis/releases) and extract it into the project folder (e.g., `cs600-map-studio\osmosis-0.49.2\`).
   * Download `mapsforge-map-writer-0.31.0-jar-with-dependencies.jar` (or compatible Mapsforge 0.20+/0.31+ fat JAR) and place it inside `osmosis-0.49.2\lib\`.

#### Step 2 — Download Map Data (`.osm.pbf`)
* **Country / State extracts:** [Geofabrik Download Server](https://download.geofabrik.de/)
* **Custom city / trail area:** [BBBike Custom Extract](https://extract.bbbike.org/) (select format **Protocolbuffer (PBF)**).

#### Step 3 — Run the Application (No CMD Needed!)
1. **Double-click `cs600_studio.py`** in Windows Explorer.
2. Select your language (`English` or `Português`) and click **Start**.
3. Click **Browse...** to select your `.osm.pbf` file (the bounding box is loaded automatically).
4. Adjust your preset or zoom appearance levels (`800m`, `400m`, `200m`) and click **▶ Build Maps**.
5. Once finished, click **Open Folder** to access your `.map` files inside `Mapas_Gerados\Coospo_CS600\`.

#### Step 4 — Install on the Coospo CS600
1. Connect the Coospo CS600 to your PC via USB cable.
2. Copy the generated `*.map` file(s) into the **`Maps`** folder on the device (keep only non-overlapping maps for the same region to avoid rendering conflicts).
3. Safely eject/disconnect the USB cable before turning on or viewing the map screen.

`Quick Device Tip:` Back up and remove your older .map files before copying new ones so overlapping tiles don't cause conflicts. Moving your old maps into a separate folder on the device (e.g., /maps_bkp) and copying the new map into the main folder is much faster than transferring everything over USB again.

---

### 6. References & Prior Community Work
Although this tool was built from scratch around empirical on-device calibration grids, it builds upon the foundational open-source ecosystem and earlier community research on Mapsforge cycling computers:
* **Hagensieker — Coospo CS600 Custom Maps Guide:** [https://hagensieker.com/2026/06/08/coospo-cs600-maps-building-a-custom-map/](https://hagensieker.com/2026/06/08/coospo-cs600-maps-building-a-custom-map/)
* **Se7enLC — Coospo Map Generation:** [https://github.com/Se7enLC/coospo-map-generation](https://github.com/Se7enLC/coospo-map-generation)
* **manujedi — BSC300-Maps:** [https://github.com/manujedi/BSC300-Maps](https://github.com/manujedi/BSC300-Maps)
* **adrianf0 — bsc300_maps:** [https://github.com/adrianf0/bsc300_maps](https://github.com/adrianf0/bsc300_maps)
* **OpenStreetMap, Mapsforge & Osmosis:** Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), compiled via [Osmosis](https://github.com/openstreetmap/osmosis) and [Mapsforge Map-Writer](https://github.com/mapsforge/mapsforge).

---

## 🇧🇷 Português — Guia Completo, Origem, Calibração de Hardware e Uso

### 1. Origem do Projeto, Propósito e Objetivos
O **Coospo CS600 Map Studio** nasceu de uma necessidade prática enfrentada por ciclistas no Brasil e na América Latina: os mapas oficiais disponibilizados pelas fabricantes de ciclocomputadores (um problema recorrente não só na Coospo, mas também em aparelhos como iGPSPORT BSC300/T e XOSS NAV Pro) costumam demorar anos para atualizar e frequentemente omitem estradas rurais de cascalho, trilhas de MTB, pontes e acessos locais mapeados pela comunidade **OpenStreetMap (OSM)**.

Embora o **Coospo CS600** utilize internamente o formato vetorial aberto **Mapsforge (`.map`)**, compilar um arquivo `.osm.pbf` bruto com as configurações padrão do Osmosis gera mapas incompletos, sem rios, sem áreas verdes ou completamente em branco no aparelho. Por meio de testes sistemáticos com grades sintéticas de calibração (`Zonas A, B e C` avaliadas nas escalas de `800 m`, `400 m`, `200 m`, `100 m` e `50 m`), mapeamos exatamente como o tema interno do CS600 interpreta intervalos de zoom, hierarquia de vias, hidrografia, vegetação e rótulos.

**Objetivos Principais:**
1. **Zero Linha de Comando (Amigável para Usuários Não-Técnicos):** Eliminar comandos complexos no CMD, edição manual de XMLs e cálculos de coordenadas. No Windows, basta **dar um duplo clique em `cs600_studio.py`** para abrir a interface gráfica.
2. **Normalização Calibrada para o Firmware:** Converter automaticamente tags ignoradas pelo CS600 (`motorway`, `scrub`, `park`, `meadow`, `river`, `stream`) nas tags exatas que o aparelho desenha.
3. **Divisão Automática por Tamanho (`< 95 MB`):** Subdividir regiões grandes em múltiplos quadrantes `.map` seguros para evitar travamentos na memória do GPS.
4. **Teste Rápido e Inspetor Binário:** Gerar mapas de teste em segundos (micro-recorte real ou grade sintética com gabarito `.txt`) e inspecionar metadados de qualquer `.map`.

---

### 2. Por que os Dados Brutos do OpenStreetMap Precisam Ser Editados para o CS600?
O tema visual embutido no firmware do Coospo CS600 é travado e reconhece apenas um subconjunto restrito de tags OSM:

* **Intervalo de Zoom Contíguo Ancorado no Zoom 12 (`12,12,13,14,14,14`):** O CS600 exige intervalos de zoom adjacentes, sem lacunas entre o `maxZoom` de um nível e o `minZoom` do próximo. Ancorar o início no zoom `12` (`zoom-appear="12"`) é obrigatório para que vias principais e rótulos apareçam já na escala de **`800 m`**.
* **Rodovias `motorway` São Ignoradas:** As tags `highway=motorway` e `motorway_link` não aparecem no tema do CS600. O programa as converte automaticamente para `highway=trunk` (exibidas em vermelho/laranja).
* **Hierarquia Nativa em `800 m`:** O CS600 exibe nativamente `trunk`, `primary`, `secondary` e `tertiary` (e seus `*_link`) já em **`800 m`**, com distinção clara de cores e nomes das vias.
* **Promoção Opcional de Vias Locais para `800 m`:** Por padrão, `residential`, `unclassified` e `track` aparecem em **`400 m` (`Zoom 13`)** em cinza/azul-claro. Se você selecionar **`800m (Z12 — cor tertiary)`** no menu dropdown de vias locais, o programa promove essas vias para `tertiary` para que toda a malha rural apareça mesmo com zoom afastado em `800 m`.
* **Trilhas e Ciclovias:** `highway=track` é convertido em `unclassified` (linha contínua cinza/azul-clara) e `highway=cycleway` em `path` (trilha pontilhada branca), liberando a tag `cycleway` para representar rios em azul.
* **Rios e Córregos (`river`, `stream`, `canal`):** O suporte nativo a `waterway=*` linear é limitado no CS600. Quando ativado, o programa remapeia rios e córregos para `highway=cycleway`, fazendo o aparelho desenhá-los como **linhas azuis**.
* **Áreas Verdes e Parques:** O CS600 **só** pinta blocos verdes sólidos para `natural=wood` e `landuse=forest` — ignorando `park`, `grass`, `meadow`, `scrub`, `grassland`, `farmland` e `nature_reserve`. Quando a camada de áreas verdes é marcada, todas as 23 tags de vegetação são normalizadas para `natural=wood` (`area=yes`).
* **POIs Omitidos (`<pois>` vazio):** Os testes confirmaram que nós pontuais de POI não renderizam na tela de mapa do CS600, portanto `<pois>` é mantido vazio para reduzir o tamanho do arquivo.

---

### 3. Como Instalar e Usar (Sem Precisar Abrir o CMD)

#### Passo 1 — Pré-requisitos (Apenas na Primeira Vez)
1. **Java 17 ou superior:** Instale a partir de [Adoptium Temurin](https://adoptium.net/).
2. **Python 3.10 ou superior:** Instale a partir de [python.org](https://www.python.org/downloads/) (marque **"Add Python to PATH"**).
3. **Osmosis + Plugin Mapsforge:**
   * Baixe o `osmosis-0.49.2.zip` (ou versão mais recente) e extraia dentro da pasta do projeto (ex.: `cs600-map-studio\osmosis-0.49.2\`). O programa detecta automaticamente qualquer pasta contendo `osmosis` no nome.
   * Coloque o arquivo `mapsforge-map-writer-0.31.0-jar-with-dependencies.jar` dentro de `osmosis-0.49.2\lib\`.

#### Passo 2 — Baixar os Dados do Mapa (`.osm.pbf`)
* **Estados ou países inteiros:** [Geofabrik](https://download.geofabrik.de/)
* **Recorte personalizado de cidade ou região:** [BBBike Custom Extract](https://extract.bbbike.org/) (escolha o formato **Protocolbuffer (PBF)**).

#### Passo 3 — Executar o Programa (Duplo Clique!)
1. Dê um **duplo clique no arquivo `cs600_studio.py`** diretamente pelo Explorador de Arquivos do Windows (não é necessário abrir o Prompt de Comando / CMD).
2. Escolha o idioma (`Português` ou `English`) e clique em **Iniciar**.
3. Clique em **Procurar...** e selecione seu arquivo `.osm.pbf` (as coordenadas BBOX são preenchidas automaticamente).
4. Escolha um preset (`Gravel / MTB`, `Estrada / Speed`, `Ultra-leve`) ou personalize as camadas e clique em **▶ Gerar Mapas**.
5. Ao concluir, clique em **Abrir Pasta** para pegar os arquivos `.map` gerados.

#### Passo 4 — Copiar para o Coospo CS600
1. Conecte o CS600 ao computador via cabo USB.
2. Copie os arquivos `*.map` gerados para a pasta **`Maps`** do aparelho (evite manter dois mapas cobrindo a mesma área simultaneamente).
3. Desconecte o cabo USB antes de abrir a tela de mapa no aparelho.

`Dica rápida:` Faça o backup e remova os seus arquivos .map antes de copiar os novos para evitar que haja sobreposição de área e conflitos aconteçam. Mover os seus mapas antigos para uma pasta separada no dispositivo (ex., /maps_bkp) e copiar o novo mapa para a pasta principal é muito mais rápido do que copiar tudo para o dispositivo via USB novamente.

---

### 4. Referências e Trabalhos Anteriores da Comunidade
Embora esta ferramenta tenha sido desenvolvida de forma independente a partir de testes próprios de calibração, reconhecemos e referenciamos as iniciativas pioneiras da comunidade sobre mapas Mapsforge em ciclocomputadores:
* **Hagensieker — Coospo CS600 Custom Maps Guide:** [https://hagensieker.com/2026/06/08/coospo-cs600-maps-building-a-custom-map/](https://hagensieker.com/2026/06/08/coospo-cs600-maps-building-a-custom-map/)
* **Se7enLC — Coospo Map Generation:** [https://github.com/Se7enLC/coospo-map-generation](https://github.com/Se7enLC/coospo-map-generation)
* **manujedi — BSC300-Maps:** [https://github.com/manujedi/BSC300-Maps](https://github.com/manujedi/BSC300-Maps)
* **adrianf0 — bsc300_maps:** [https://github.com/adrianf0/bsc300_maps](https://github.com/adrianf0/bsc300_maps)
* **OpenStreetMap, Mapsforge & Osmosis:** Dados de mapa © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), compilados com [Osmosis](https://github.com/openstreetmap/osmosis) e [Mapsforge Map-Writer](https://github.com/mapsforge/mapsforge).
