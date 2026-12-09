# GPS Map Studio — Offline Mapsforge (`.map`) Generator for Cycling Computers

**Bilingual Documentation: 🇺🇸 English | 🇧🇷 Português (Brasil)**

> **Quick Navigation:** [🇺🇸 English Guide](#-english--quick-start--device-guides) | [🇧🇷 Guia em Português](#-português--guia-rápido-e-detalhes-por-aparelho)

---

## 🇺🇸 English — Quick Start & Device Guides

### 1. What Is GPS Map Studio?
I created **GPS Map Studio** out of a practical need faced by cyclists outside North America and Western Europe: official regional map updates provided by cycling computer manufacturers are often years out of date, overly simplified, or missing rural gravel roads, singletracks, bridges, and local trails mapped by the **OpenStreetMap (OSM)** community.

Although cycling computers like the **Coospo CS600**, **iGPSPORT BSC300 / BSC300T**, and **XOSS NAV Pro** use the open **Mapsforge (`.map`)** format internally, compiling a raw OpenStreetMap `.osm.pbf` file with default settings produces broken, incomplete, or blank maps. Each manufacturer embeds a locked internal render theme with strict rules for zoom levels, road tags, water features, parks, and file naming.

**What this tool does for you (Zero Command-Line Needed):**
* **Simple Desktop Interface (Double-Click Launch):** No terminal/CMD commands, no manual XML editing, and no coordinate math. On Windows, just double-click the launcher for your device (`cs600_studio.py`, `bsc300_studio.py`, or `navpro_studio.py`).
* **Automatic Tag & Zoom Calibration:** Automatically translates standard OSM features (motorways, gravel tracks, trails, rivers, parks) into the exact tags and zoom intervals your GPS firmware actually displays.
* **Safe File Sizes (`< 95 MB`):** Automatically splits large regions into smaller `.map` tiles so your cycling computer never freezes or runs out of memory.
* **Quick Device Test (`⚡ Quick Test`) & `.MAP` Inspector:** Generate a tiny test map around your favorite coordinate in seconds before compiling a whole state or country.

---

### 2. Supported Devices Status
This repository hosts the official **Releases** for **GPS Map Studio** (available either as individual device packages or the unified multi-device suite):

* **Coospo CS600 — Primary Supported Device (Fully Calibrated):** Extensively tested across all zoom scales (`800 m` down to `50 m`) with full support for highways, local gravel promotion, blue rivers/streams, green parks/forests, and road labels.
* **iGPSPORT BSC300 / BSC300T — Supported (In Community Testing):** Includes automatic regional Base36 file naming (`<Country><Region><YYMMDD><MercatorB36>.map`), `type=hd` compilation, trail-to-track conversion, and green vegetation blocks. Currently undergoing broader community testing.
* **XOSS NAV Pro — Supported (In Community Testing):** Includes strict Level-5 Quadkey cell alignment (`<quadkey>.map`), single-interval zoom (`12,0,16`) down to `1.6 km`, native blue rivers, and green parks. Currently undergoing broader community testing.

---

### 3. Quick Start Guide (No CMD / Terminal Required!)

#### Step 1 — Download from Releases
1. Go to the **[Releases](../../releases)** page of this repository and download the `.zip` package for your cycling computer (or the full multi-device package).
2. Extract the `.zip` file to a folder on your PC (for example, `C:\GPS_Map_Studio\`).

#### Step 2 — One-Time Prerequisites
1. **Java 17 or newer:** Download and install from [Adoptium Temurin](https://adoptium.net/).
2. **Python 3.10 or newer:** Download from [python.org](https://www.python.org/downloads/) (make sure to check **"Add Python to PATH"** during installation).
3. **Osmosis + Mapsforge Writer Plugin:**
   * Download `osmosis-0.49.2.zip` (or newer) from [Osmosis Releases](https://github.com/openstreetmap/osmosis/releases) and extract it inside the app folder (e.g., `C:\GPS_Map_Studio\osmosis-0.49.2\`). *(The app automatically detects any folder with `osmosis` in its name.)*
   * Download `mapsforge-map-writer-0.31.0-jar-with-dependencies.jar` (or compatible Mapsforge 0.20+/0.31+ fat JAR) and place it inside `osmosis-0.49.2\lib\default\`.

#### Step 3 — Download OpenStreetMap Data (`.osm.pbf`)
* **Whole countries or states:** [Geofabrik Download Server](https://download.geofabrik.de/)
* **Custom city or riding area:** [BBBike Custom Extract](https://extract.bbbike.org/) (select format **Protocolbuffer (PBF)**).

#### Step 4 — Generate Your Map (Double-Click!)
1. In Windows Explorer, **double-click** the launcher for your device:
   * **`cs600_studio.py`** for **Coospo CS600** *(primary release)*
   * **`bsc300_studio.py`** for **iGPSPORT BSC300 / BSC300T** *(testing)*
   * **`navpro_studio.py`** for **XOSS NAV Pro** *(testing)*
   * *(Or `main.py` if using the unified multi-device package.)*
2. Choose your language (**English** or **Português**) and click **Start**.
3. Click **Browse...** and select your `.osm.pbf` file (coordinates are filled automatically, or you can click **Paste Center + Radius...** to frame an area around a Google Maps coordinate).
4. Pick a preset (**Gravel / MTB**, **Road Cycling**, **Ultra-Light `< 50 MB`**) or adjust which layers appear at `800 m`, `400 m`, and `200 m`.
5. Click **▶ Build Maps**. When finished, click **Open Folder** to find your `.map` files inside `Mapas_Gerados\`.

#### Step 5 — Copy to Your Cycling Computer
1. Connect your cycling computer to your PC via USB cable.
2. Copy the generated `*.map` file(s) into the device's map folder:
   * **Coospo CS600:** `Maps\`
   * **iGPSPORT BSC300 / BSC300T:** `iGPSPORT\Maps\`
   * **XOSS NAV Pro:** device root / map folder (`<quadkey>.map`)
3. Safely eject/disconnect the USB cable before turning on the map screen.

> **Quick Device Tip:** Backup and remove your older `.map` files before copying new ones so overlapping tiles don't cause conflicts. Moving your old maps into a separate folder on the device (e.g., `/maps_bkp`) and copying the new map into the main folder is much faster than transferring everything over USB again.

---

### 4. Technical Deep Dive — Hardware Calibration Details (For Advanced Users)
If you want to understand *why* raw OSM data needs pre-processing for each firmware, here is what I mapped through synthetic calibration grids (`800 m` down to `50 m`) and binary `.map` header analysis:

#### A. Coospo CS600 (Primary Calibrated Profile)
* **Zoom Interval (`12,12,13,14,14,14`):** Requires contiguous zoom intervals with no gaps, anchored at `zoom-appear="12"`, so main highways and road labels appear cleanly at the **`800 m`** scale.
* **Motorways Fixed:** Standard `highway=motorway` and `motorway_link` are ignored by the CS600 firmware. They are automatically converted to `highway=trunk` (red/orange).
* **Highway Hierarchy & Optional `800 m` Rural Boost:** `trunk`, `primary`, `secondary`, and `tertiary` render natively at `800 m`. By default, local roads (`residential`, `unclassified`, `track`) appear at **`400 m` (`Zoom 13`)**, but selecting **`800m (Z12 — tertiary color)`** promotes them to `tertiary` so rural gravel networks remain visible when zoomed out.
* **Blue Rivers & Streams:** Linear `waterway=*` tags are poorly supported by the CS600 theme. Real `cycleway` lines are converted to dotted `path`, freeing `highway=cycleway` so `river`, `stream`, and `canal` can be remapped to `cycleway`—rendering as crisp **blue lines**.
* **Green Parks & Forests (`natural=wood` Only):** The CS600 only renders `natural=wood` and `landuse=forest` as green blocks, ignoring `park`, `grass`, `meadow`, `scrub`, `farmland`, and `nature_reserve`. All 23 green tags are automatically normalized to `natural=wood` (`area=yes`).
* **Filename Format:** Free descriptive naming (`<Region>_<Grid>.map`) with automatic quadrant splitting below `95 MB`.

#### B. iGPSPORT BSC300 / BSC300T *(Community Testing)*
* **Mandatory 24-Char Base36 Filename & `type=hd`:** The BSC300 ignores arbitrary filenames. Every file must follow `<Country2><Region4><YYMMDD><F1><F2><Z1><Z2>.map` (encoding Web Mercator tile coordinates at $2^{14}$ and span in Base36) and be compiled with `type=hd` and `zoom-interval-conf=13,13,13,14,14,14`. The app calculates this filename automatically.
* **Firmware Scale Behavior:** Displays only the yellow highway cluster at `800 m`; adds street labels, white/gray local roads/tracks, blue outlines of `natural=water`, and green blocks at `400 m` and `200 m`; hides labels at `100 m` and `50 m`.
* **Tag Normalization:** Converts `motorway` $\rightarrow$ `trunk`; converts ignored trail tags (`path`, `footway`, `bridleway`, `steps`) $\rightarrow$ `track`; normalizes all 23 green tags $\rightarrow$ `landuse=grass` (`area=yes`). Linear `waterway=*` tags do not render on BSC300 and are disabled to save space.

#### C. XOSS NAV Pro *(Community Testing)*
* **Strict Level-5 Quadkey Alignment (`<quadkey>.map`):** Only loads files named after the exact 5-digit Z5 Quadkey cell (e.g., `21013.map`). Sub-splitting a single Z5 cell is disabled to prevent duplicate/conflicting files on the device.
* **Single Zoom Interval (`12,0,16`):** Supports zooming out to **`1.6 km`** (showing major roads, blue `waterway=river`, and solid blue `natural=water` polygons) down to `50 m`.
* **Tag Normalization:** Promotes `stream` and `canal` $\rightarrow$ `waterway=river` (blue lines) and normalizes extra forest/wood/scrub/orchard tags $\rightarrow$ `landuse=grass` (`area=yes`).

---

### 5. References & Community Credits
Although I built this tool from scratch around my own on-device calibration grids, I gratefully acknowledge the open-source ecosystem and earlier community research on Mapsforge cycling computers:
* **Hagensieker — Coospo CS600 Custom Maps Guide:** <https://hagensieker.com/2026/06/08/coospo-cs600-maps-building-a-custom-map/>
* **Se7enLC — Coospo Map Generation:** <https://github.com/Se7enLC/coospo-map-generation>
* **manujedi — BSC300-Maps:** <https://github.com/manujedi/BSC300-Maps>
* **adrianf0 — bsc300_maps:** <https://github.com/adrianf0/bsc300_maps>
* **OpenStreetMap, Mapsforge & Osmosis:** Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), compiled via [Osmosis](https://github.com/openstreetmap/osmosis) and [Mapsforge Map-Writer](https://github.com/mapsforge/mapsforge).

---

## 🇧🇷 Português — Guia Rápido e Detalhes por Aparelho

### 1. O Que É o GPS Map Studio?
Criei o **GPS Map Studio** a partir de uma necessidade prática enfrentada por ciclistas no Brasil e na América Latina: os mapas oficiais disponibilizados pelas fabricantes de ciclocomputadores costumam demorar anos para atualizar e frequentemente omitem estradas rurais de cascalho, trilhas de MTB, pontes e acessos locais mapeados pela comunidade **OpenStreetMap (OSM)**.

Embora aparelhos como o **Coospo CS600**, **iGPSPORT BSC300 / BSC300T** e **XOSS NAV Pro** utilizem internamente o formato vetorial aberto **Mapsforge (`.map`)**, compilar um arquivo `.osm.pbf` bruto com as configurações padrão gera mapas incompletos, sem rios, sem áreas verdes ou totalmente em branco. Cada fabricante embute um tema interno travado com regras rígidas de zoom, tags de vias, hidrografia, parques e nomenclatura de arquivos.

**O que este programa faz por você (Zero Linha de Comando):**
* **Interface Gráfica via Duplo Clique:** Sem comandos no CMD/terminal, sem editar arquivos XML e sem cálculos manuais de coordenadas. No Windows, basta dar um duplo clique no inicializador do seu aparelho (`cs600_studio.py`, `bsc300_studio.py` ou `navpro_studio.py`).
* **Calibração Automática de Tags e Zoom:** Converte automaticamente elementos padrão do OSM (rodovias, estradões de terra, trilhas, rios e parques) para as tags exatas e níveis de zoom que o seu GPS realmente desenha.
* **Arquivos Seguros (`< 95 MB`):** Divide regiões grandes automaticamente em quadrantes menores `.map` para que o aparelho nunca trave por falta de memória.
* **Teste Rápido (`⚡ Teste Rápido`) e Inspetor `.MAP`:** Gera um pequeno mapa de teste ao redor da sua coordenada favorita em poucos segundos antes de compilar um estado ou país inteiro.

---

### 2. Status dos Dispositivos Suportados
Este repositório centraliza os **Releases** oficiais do **GPS Map Studio** (disponíveis tanto em pacotes individuais por aparelho quanto na versão unificada):

* **Coospo CS600 — Dispositivo Principal (Totalmente Calibrado):** Amplamente testado em todas as escalas (`800 m` até `50 m`), com suporte completo a rodovias, promoção de vias locais/cascalho para `800 m`, rios/córregos em azul, parques/matas em verde e nomes de ruas.
* **iGPSPORT BSC300 / BSC300T — Suportado (Em Fase de Testes):** Inclui geração automática do nome regional oficial em Base36 (`<País><Região><AAMMDD><MercatorB36>.map`), compilação `type=hd`, conversão de trilhas para `track` e blocos verdes. Em fase de testes pela comunidade.
* **XOSS NAV Pro — Suportado (Em Fase de Testes):** Inclui alinhamento estrito por célula Quadkey nível 5 (`<quadkey>.map`), intervalo único de zoom (`12,0,16`) a partir de `1,6 km`, rios azuis nativos e áreas verdes. Em fase de testes pela comunidade.

---

### 3. Guia Rápido de Instalação e Uso (Sem Precisar Abrir o CMD!)

#### Passo 1 — Baixar na Aba Releases
1. Acesse a página **[Releases](../../releases)** deste repositório e baixe o pacote `.zip` do seu ciclocomputador (ou o pacote completo multi-dispositivo).
2. Extraia o arquivo `.zip` em uma pasta no computador (por exemplo, `C:\GPS_Map_Studio\`).

#### Passo 2 — Pré-requisitos (Apenas na Primeira Vez)
1. **Java 17 ou superior:** Baixe e instale em [Adoptium Temurin](https://adoptium.net/).
2. **Python 3.10 ou superior:** Baixe em [python.org](https://www.python.org/downloads/) (lembre-se de marcar **"Add Python to PATH"** durante a instalação).
3. **Osmosis + Plugin Mapsforge:**
   * Baixe o `osmosis-0.49.2.zip` (ou superior) em [Osmosis Releases](https://github.com/openstreetmap/osmosis/releases) e extraia dentro da pasta do programa (ex.: `C:\GPS_Map_Studio\osmosis-0.49.2\`). *(O programa detecta automaticamente qualquer pasta que contenha `osmosis` no nome.)*
   * Baixe o `mapsforge-map-writer-0.31.0-jar-with-dependencies.jar` (ou versão compatível) e coloque dentro de `osmosis-0.49.2\lib\default\`.

#### Passo 3 — Baixar os Dados do Mapa (`.osm.pbf`)
* **Países ou estados inteiros:** [Geofabrik Download Server](https://download.geofabrik.de/)
* **Recorte personalizado de cidade ou região:** [BBBike Custom Extract](https://extract.bbbike.org/) (escolha o formato **Protocolbuffer (PBF)**).

#### Passo 4 — Gerar Seu Mapa (Duplo Clique!)
1. No Explorador de Arquivos do Windows, dê um **duplo clique** no arquivo correspondente ao seu aparelho:
   * **`cs600_studio.py`** para **Coospo CS600** *(versão principal)*
   * **`bsc300_studio.py`** para **iGPSPORT BSC300 / BSC300T** *(em testes)*
   * **`navpro_studio.py`** para **XOSS NAV Pro** *(em testes)*
   * *(Ou `main.py` caso esteja usando o pacote unificado.)*
2. Escolha o idioma (**Português** ou **English**) e clique em **Iniciar**.
3. Clique em **Procurar...** e selecione seu arquivo `.osm.pbf` (as coordenadas são preenchidas automaticamente, ou você pode clicar em **Colar Centro + Raio...** para enquadrar uma área a partir de uma coordenada do Google Maps).
4. Escolha um preset (**Gravel / MTB**, **Estrada / Speed**, **Ultra-leve `< 50 MB`**) ou personalize quais camadas aparecem em `800 m`, `400 m` e `200 m`.
5. Clique em **▶ Gerar Mapas**. Ao concluir, clique em **Abrir Pasta** para pegar os arquivos `.map` gerados dentro de `Mapas_Gerados\`.

#### Passo 5 — Copiar para o Ciclocomputador
1. Conecte o ciclocomputador ao computador via cabo USB.
2. Copie os arquivos `*.map` gerados para a pasta de mapas do aparelho:
   * **Coospo CS600:** `Maps\`
   * **iGPSPORT BSC300 / BSC300T:** `iGPSPORT\Maps\`
   * **XOSS NAV Pro:** pasta raiz / mapas do aparelho (`<quadkey>.map`)
3. Desconecte o cabo USB com segurança antes de abrir a tela de mapa no aparelho.

> **Quick Device Tip:** Backup and remove your older `.map` files before copying new ones so overlapping tiles don't cause conflicts. Moving your old maps into a separate folder on the device (e.g., `/maps_bkp`) and copying the new map into the main folder is much faster than transferring everything over USB again.

---

### 4. Detalhes Técnicos — Calibração por Hardware (Para Usuários Avançados)
Caso queira entender *por que* os dados brutos do OpenStreetMap precisam ser transformados para cada aparelho, este é o resumo do que mapeei por meio de grades sintéticas de calibração (`800 m` até `50 m`) e inspeção binária dos arquivos `.map`:

#### A. Coospo CS600 (Perfil Principal Calibrado)
* **Intervalo de Zoom (`12,12,13,14,14,14`):** Exige intervalos contíguos sem lacunas, ancorados em `zoom-appear="12"`, garantindo que vias principais e nomes de ruas apareçam já na escala de **`800 m`**.
* **Rodovias `motorway` Corrigidas:** As tags `highway=motorway` e `motorway_link` são ignoradas pelo tema do CS600. Elas são convertidas automaticamente para `highway=trunk` (vermelho/laranja).
* **Hierarquia de Vias e Promoção Opcional para `800 m`:** `trunk`, `primary`, `secondary` e `tertiary` aparecem nativamente em `800 m`. Por padrão, vias locais (`residential`, `unclassified`, `track`) aparecem em **`400 m` (`Zoom 13`)**, mas ao selecionar **`800m (Z12 — cor tertiary)`** elas são promovidas para `tertiary` para manter toda a malha rural visível mesmo com zoom afastado.
* **Rios e Córregos em Azul:** O tema do CS600 não desenha bem linhas `waterway=*`. As ciclovias reais (`cycleway`) são convertidas em `path` pontilhado branco, liberando a tag `highway=cycleway` para que `river`, `stream` e `canal` sejam remapeados para `cycleway` — aparecendo como **linhas azuis**.
* **Áreas Verdes (`natural=wood` Apenas):** O CS600 só pinta blocos verdes sólidos para `natural=wood` e `landuse=forest`, ignorando `park`, `grass`, `meadow`, `scrub`, `farmland` e `nature_reserve`. Todas as 23 tags de vegetação são normalizadas para `natural=wood` (`area=yes`).
* **Nomenclatura:** Nomes descritivos livres (`<Região>_<Grade>.map`) com subdivisão automática abaixo de `95 MB`.

#### B. iGPSPORT BSC300 / BSC300T *(Em Fase de Testes)*
* **Nome Obrigatório Base36 (24 caracteres) e `type=hd`:** O BSC300 ignora nomes comuns. Todo arquivo precisa seguir `<País2><Região4><AAMMDD><F1><F2><Z1><Z2>.map` (codificando coordenadas Web Mercator em $2^{14}$ e extensão em Base36), compilado com `type=hd` e `zoom-interval-conf=13,13,13,14,14,14`. O programa calcula esse nome automaticamente.
* **Comportamento por Escala:** Exibe apenas o agrupamento amarelo de rodovias em `800 m`; adiciona nomes de ruas, vias locais/trilhas em branco/cinza, contorno azul de `natural=water` e blocos verdes em `400 m` e `200 m`; oculta rótulos em `100 m` e `50 m`.
* **Normalização de Tags:** Converte `motorway` $\rightarrow$ `trunk`; converte trilhas ignoradas (`path`, `footway`, `bridleway`, `steps`) $\rightarrow$ `track`; normaliza as 23 tags verdes $\rightarrow$ `landuse=grass` (`area=yes`). Linhas `waterway=*` não renderizam no BSC300 e ficam desativadas para economizar espaço.

#### C. XOSS NAV Pro *(Em Fase de Testes)*
* **Alinhamento Estrito Quadkey Nível 5 (`<quadkey>.map`):** Só carrega arquivos nomeados com a Quadkey Z5 exata da região (ex.: `21013.map`). A subdivisão interna dentro da mesma célula Z5 é bloqueada para evitar conflito ou duplicidade no aparelho.
* **Intervalo Único de Zoom (`12,0,16`):** Permite navegar desde **`1,6 km`** (destacando rodovias principais, `waterway=river` em azul e `natural=water` em bloco azul sólido) até `50 m`.
* **Normalização de Tags:** Promove `stream` e `canal` $\rightarrow$ `waterway=river` (linhas azuis) e normaliza `wood`, `forest`, `scrub` e `orchard` $\rightarrow$ `landuse=grass` (`area=yes`).

---

### 5. Referências e Créditos da Comunidade
Embora eu tenha desenvolvido esta ferramenta do zero a partir dos meus próprios testes de calibração nos aparelhos, agradeço e referencio o ecossistema open-source e os trabalhos anteriores da comunidade sobre mapas Mapsforge em ciclocomputadores:
* **Hagensieker — Coospo CS600 Custom Maps Guide:** <https://hagensieker.com/2026/06/08/coospo-cs600-maps-building-a-custom-map/>
* **Se7enLC — Coospo Map Generation:** <https://github.com/Se7enLC/coospo-map-generation>
* **manujedi — BSC300-Maps:** <https://github.com/manujedi/BSC300-Maps>
* **adrianf0 — bsc300_maps:** <https://github.com/adrianf0/bsc300_maps>
* **OpenStreetMap, Mapsforge & Osmosis:** Dados de mapa © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), compilados com [Osmosis](https://github.com/openstreetmap/osmosis) e [Mapsforge Map-Writer](https://github.com/mapsforge/mapsforge).
