# GPS Map Studio (`v3.3.1`)

> **Language / Idioma:** [🇺🇸 English](#-english--gps-map-studio) | [🇧🇷 Português](#-português--gps-map-studio)

---

## 🇺🇸 English — GPS Map Studio

**GPS Map Studio** is a cross-platform desktop studio (**Windows, macOS, and Linux**) for generating lightweight, hardware-calibrated **`.map` (Mapsforge)** offline vector maps tailored for cycling computers:

* **Coospo CS600** *(fully calibrated across all scales: `800 m` down to `50 m`)*
* **iGPSPORT BSC300 / BSC300T** *(fully calibrated across all scales: `800 m` down to `50 m`)*
* **XOSS NAV Pro** *(fully calibrated across all scales: `1.6 km` down to `25 m`)*

### ⚡ TL;DR (Download $\rightarrow$ Run $\rightarrow$ Compile)

1. **Download & Extract:** Grab the release `.zip` (which already bundles **Osmosis** and the Mapsforge writer plugin ready to go) and ensure **Python 3.10+** and **Java 17+** are installed.
2. **Launch:** Double-click or run `python GPS_map_studio.py` *(or use the dedicated shortcuts `cs600_studio.py`, `bsc300_studio.py`, `navpro_studio.py`)*.
3. **Compile & Sync:** Pick your `.osm.pbf` region file, click **▶ Build Maps**, and send the generated `.map` files safely to your cycling computer via **Tab 5 (USB Sync)**.

👉 Need more details? Jump to the [Step-by-Step Guide](#-step-by-step-guide-en) or inspect the full scale-by-scale device profiles in the repository:
* [`maping_tags_coospo_cs600.md`](maping_tags_coospo_cs600.md)
* [`maping_tags_igpsport_bsc300.md`](maping_tags_igpsport_bsc300.md)
* [`maping_tags_xoss_nav_pro.md`](maping_tags_xoss_nav_pro.md)

---

### ✨ Key Features

* **Unified Multi-Device Studio (`GPS_map_studio.py`):** Switch seamlessly between hardware profiles in a single app, or launch straight into a locked device profile (`cs600_studio.py`, `bsc300_studio.py`, `navpro_studio.py`).
* **Smart Auto-Splitting (`< 95 MB`):** Automatically calculates the optimal grid rows/columns with edge overlap so individual `.map` files stay fast and within device memory limits.
* **Interactive Grid & Size Forecast (Tab 2):** Preview tile boundaries, filenames, and estimated megabytes before compiling.
* **Shareable Layer Presets & Contextual Help (`?`):** Built-in profiles (*Calibrated*, *MTB & Gravel*, *Road*, *Ultra-Light*), JSON/TXT export, and per-layer `?` popovers explaining included tags and display scales.
* **⚡ Quick Test & 3:4 Calibration Preview:** Generate tiny test maps (`50 KB – 2 MB`) from a real `.osm.pbf` micro-crop or a 43-tag synthetic grid with an instant `3:4` visual key and random `.gpx` loop generator.
* **`.MAP` Binary Inspector & Batch Renamer (Tab 4):** Read binary headers, detect country/region codes across 249 countries and islands, and batch-validate 24-character BSC300 filenames.
* **Safe USB Sync & Deduplication (Tab 5):** Auto-detects connected cycling computers via USB device name/label, warns on device mismatches, skips identical `.map` binaries already on the GPS, backs up replaced files into `Maps_BKP/`, and supports 1-click backup restore.
* **Guided Wizard Mode (`🧭`):** Optional 5-step beginner workflow alongside the full 5-tab power-user interface.

---

### 📊 Hardware Calibration Profiles & Recommended Display Rules

Cycling computer firmwares ignore standard OSM tags unless they match the internal theme rules and zoom thresholds. **GPS Map Studio** applies automatic normalization behind the scenes so your maps render cleanly:

| Parameter / Feature | Coospo CS600 | iGPSPORT BSC300 / T | XOSS NAV Pro |
| :--- | :--- | :--- | :--- |
| **Calibration Status** | ✅ **Complete (`800 m` $\rightarrow$ `50 m`)** | ✅ **Complete (`800 m` $\rightarrow$ `50 m`)** | ✅ **Complete (`1.6 km` $\rightarrow$ `25 m`)** |
| **Zoom Interval** | `12,12,13,14,14,14` | `13,13,13,14,14,14` | `12,0,16` |
| **Writer Mode** | `ram` | `hd` *(mandatory)* | `ram` |
| **Filename Standard** | `<Region>_R01C01.map` *(or 24-char BSC300)* | `<Country2><Region4><YYMMDD><Geo12>.map` *(24 chars)* | `<QuadkeyZ5>.map` *(e.g., `21013.map`)* |
| **Highways & Main Roads** | Visible from **`800 m`** *(with labels)* | Visible from **`800 m`** *(with link labels)* | Visible from **`1.6 km`** *(with labels)* |
| **Local & Residential Streets** | Visible from **`400 m`** *(optional `800 m` rural)* | `unclassified` from **`400 m`**; streets from **`200 m`** | Visible from **`400 m`** *(with labels)* |
| **Trails, Dirt & Cycleways** | Visible from **`200 m`** *(differentiated)* | `track` from **`400 m`**; trails/cycleways from **`200 m`** | Visible from **`100 m`** *(with labels)* |
| **Linear Rivers & Streams** | Visible in **blue** from **`400 m`–`200 m`** | Visible in **royal blue** from **`800 m`** | Native **blue** from **`1.6 km`** *(with labels)* |
| **Lakes & Wide Riverbanks** | Solid **blue** from **`800 m`** | Solid **cyan/blue** from **`800 m`** | Solid/outlined **blue** from **`1.6 km`** |
| **Woods, Parks & Green Areas** | Solid **green** from **`800 m`** | Solid **green** from **`800 m`** | Solid **green** from **`800 m`** |
| **Railways (`railway=rail`)** | Thin white line from **`400 m`** *(Zoom 13)* | Disabled *(ignored by firmware)* | Disabled *(ignored by firmware)* |

> 📂 **Want the full scale-by-scale tag matrix and exact tag translation rules?** Grab the detailed profile files directly from this repository: [`maping_tags_coospo_cs600.md`](maping_tags_coospo_cs600.md), [`maping_tags_igpsport_bsc300.md`](maping_tags_igpsport_bsc300.md), and [`maping_tags_xoss_nav_pro.md`](maping_tags_xoss_nav_pro.md).

---

### 🚀 Step-by-Step Guide (EN)

1. **Prerequisites:** Install **Python 3.10+** (with `tkinter`) and **Java 17+** (Eclipse Temurin / OpenJDK). On macOS: `brew install python-tk openjdk@17`.
2. **Download Map Data (`.osm.pbf`):** Download a regional extract from [Geofabrik](https://download.geofabrik.de/) or a custom bounding box from [BBBike](https://extract.bbbike.org/).
3. **Configure & Build:**
   * Open `GPS_map_studio.py` and select your cycling computer profile.
   * Browse your `.osm.pbf` file (bounds are detected automatically) or paste a `lat, lon` center + radius.
   * Choose a layer preset or adjust individual layers, then click **▶ Build Maps**.
4. **Transfer via USB:** Plug in your cycling computer, open **Tab 5 (USB Sync)**, click **🔄 Detect USB GPS**, check the new maps, and click **📲 Send Checked Maps with Backup (Maps_BKP)**.

---

### 🤝 Feedback & Adding New Devices (Forks Welcome!)

* **Suggestions & Field Reports:** Tested a map on your ride or want to share feedback on any device profile? Open an **Issue** or **Discussion** here in the repository!
* **Add Your Own Cycling Computer Profile:** Device profiles live in `core/devices/` (`cs600.py`, `bsc300.py`, `navpro.py`) as clean, short Python dataclasses defining zoom intervals, default layers, and writer options. Feel free to **fork the repository**, duplicate a profile in `core/devices/` for your GPS unit (e.g., Magene, Bryton, Wahoo, Garmin), and submit a Pull Request!

### References & Prior Community Work
Although this tool was built from scratch around empirical on-device calibration grids, it builds upon the foundational open-source ecosystem and earlier community research on Mapsforge cycling computers:
* **Hagensieker — Coospo CS600 Custom Maps Guide:** [https://hagensieker.com/2026/06/08/coospo-cs600-maps-building-a-custom-map/](https://hagensieker.com/2026/06/08/coospo-cs600-maps-building-a-custom-map/)
* **Se7enLC — Coospo Map Generation:** [https://github.com/Se7enLC/coospo-map-generation](https://github.com/Se7enLC/coospo-map-generation)
* **manujedi — BSC300-Maps:** [https://github.com/manujedi/BSC300-Maps](https://github.com/manujedi/BSC300-Maps)
* **adrianf0 — bsc300_maps:** [https://github.com/adrianf0/bsc300_maps](https://github.com/adrianf0/bsc300_maps)
* **OpenStreetMap, Mapsforge & Osmosis:** Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), compiled via [Osmosis](https://github.com/openstreetmap/osmosis) and [Mapsforge Map-Writer](https://github.com/mapsforge/mapsforge).

---
---

## 🇧🇷 Português — GPS Map Studio

O **GPS Map Studio** é um estúdio desktop multiplataforma (**Windows, macOS e Linux**) para gerar mapas vetoriais offline leves e calibrados **`.map` (Mapsforge)** prontos para ciclocomputadores:

* **Coospo CS600** *(totalmente calibrado em todas as escalas: `800 m` até `50 m`)*
* **iGPSPORT BSC300 / BSC300T** *(totalmente calibrado em todas as escalas: `800 m` até `50 m`)*
* **XOSS NAV Pro** *(totalmente calibrado em todas as escalas: `1.6 km` até `25 m`)*

### ⚡ TL;DR (Baixou $\rightarrow$ Executou $\rightarrow$ Compilou)

1. **Baixe e Extraia:** Baixe o `.zip` na aba *Releases* (que já inclui o **Osmosis** e o plugin Mapsforge prontos para uso) e garanta que **Python 3.10+** e **Java 17+** estejam instalados.
2. **Execute:** Dê duplo clique ou rode `python GPS_map_studio.py` *(ou use os atalhos dedicados `cs600_studio.py`, `bsc300_studio.py`, `navpro_studio.py`)*.
3. **Compile e Envie:** Selecione o arquivo `.osm.pbf` da sua região, clique em **▶ Gerar Mapas** e transfira com segurança para o GPS pela **Aba 5 (Sincronizar USB)**.

👉 Quer mais detalhes? Veja o [Passo a Passo Completo](#-passo-a-passo-detalhado-pt-br) ou consulte os levantamentos completos por escala disponíveis no repositório:
* [`maping_tags_coospo_cs600.md`](maping_tags_coospo_cs600.md)
* [`maping_tags_igpsport_bsc300.md`](maping_tags_igpsport_bsc300.md)
* [`maping_tags_xoss_nav_pro.md`](maping_tags_xoss_nav_pro.md)

---

### ✨ Principais Recursos

* **Estúdio Unificado Multi-Dispositivo (`GPS_map_studio.py`):** Alterne livremente entre os perfis de hardware em um único aplicativo, ou abra direto no perfil travado do seu aparelho (`cs600_studio.py`, `bsc300_studio.py`, `navpro_studio.py`).
* **Auto-Divisão Inteligente (`< 95 MB`):** Calcula automaticamente linhas e colunas com sobreposição nas bordas para que cada `.map` permaneça leve e fluido no ciclocomputador.
* **Grade & Prévia Espacial (Aba 2):** Visualize os quadrantes, nomes gerados e estimativa de tamanho em MB antes de iniciar a compilação.
* **Presets Compartilháveis & Ajuda Contextual (`?`):** Perfis prontos (*Calibrado*, *MTB & Gravel*, *Estrada / Speed*, *Ultra-Leve*), exportação/importação `.json`/`.txt` e botões `?` individuais em cada categoria explicando tags incluídas e escalas reais no visor.
* **⚡ Teste Rápido & Gabarito Visual 3:4:** Crie micro-mapas (`50 KB – 2 MB`) a partir de um recorte real do `.osm.pbf` ou de uma grade sintética de 43 tags com prévia `3:4` e gerador de rota `.gpx` aleatória.
* **Inspetor Binário `.MAP` & Renomeação em Lote (Aba 4):** Lê cabeçalhos binários, identifica país/região/ilha (249 países e territórios) e valida/renomeia pastas inteiras no padrão de 24 caracteres do BSC300.
* **Sincronização USB Segura & Deduplicação (Aba 5):** Reconhece o aparelho conectado pelo nome/rótulo USB, alerta em caso de divergência com o perfil alvo, ignora mapas idênticos já presentes no GPS, faz backup automático em `Maps_BKP/` e permite restaurar backups em 1 clique.
* **Modo Assistente Guiado (`🧭`):** Fluxo opcional em 5 passos para iniciantes, alternável a qualquer momento com o modo completo de 5 abas.

---

### 📊 Perfis de Calibração dos Dispositivos & Regras de Exibição

Os firmwares de ciclocomputadores ignoram diversas tags padrão do OpenStreetMap quando elas não seguem o tema interno do aparelho. O **GPS Map Studio** aplica regras calibradas automaticamente para garantir que tudo apareça na escala certa:

| Parâmetro / Camada | Coospo CS600 | iGPSPORT BSC300 / T | XOSS NAV Pro |
| :--- | :--- | :--- | :--- |
| **Status da Calibração** | ✅ **Completa (`800 m` $\rightarrow$ `50 m`)** | ✅ **Completa (`800 m` $\rightarrow$ `50 m`)** | ✅ **Completa (`1.6 km` $\rightarrow$ `25 m`)** |
| **Intervalo de Zoom** | `12,12,13,14,14,14` | `13,13,13,14,14,14` | `12,0,16` |
| **Tipo de Gravação** | `ram` | `hd` *(obrigatório)* | `ram` |
| **Padrão de Nomenclatura** | `<Regiao>_R01C01.map` *(ou 24 chars BSC300)* | `<Pais2><Regiao4><AAMMDD><Geo12>.map` *(24 chars)* | `<QuadkeyZ5>.map` *(ex.: `21013.map`)* |
| **Rodovias & Vias Principais** | Visíveis desde **`800 m`** *(com rótulos)* | Visíveis desde **`800 m`** *(com rótulos)* | Visíveis desde **`1.6 km`** *(com rótulos)* |
| **Ruas Locais & Residenciais** | Visíveis a partir de **`400 m`** *(opcional `800 m` rural)* | `unclassified` desde **`400 m`**; ruas desde **`200 m`** | Visíveis a partir de **`400 m`** *(com rótulos)* |
| **Trilhas, Terra & Ciclovias** | Visíveis a partir de **`200 m`** *(diferenciadas)* | `track` desde **`400 m`**; trilhas/ciclovias desde **`200 m`** | Visíveis a partir de **`100 m`** *(com rótulos)* |
| **Rios & Córregos Lineares** | Visíveis em **azul** a partir de **`400 m`–`200 m`** | Visíveis em **azul royal** desde **`800 m`** | Nativos em **azul** desde **`1.6 km`** *(com rótulos)* |
| **Lagos, Represas & Rios Largos** | Bloco **azul** sólido desde **`800 m`** | Bloco **ciano/azul** sólido desde **`800 m`** | **Azul** sólido/contorno desde **`1.6 km`** |
| **Matas, Parques & Áreas Verdes** | Bloco **verde** sólido desde **`800 m`** | Bloco **verde** sólido desde **`800 m`** | Bloco **verde** sólido desde **`800 m`** |
| **Ferrovias (`railway=rail`)** | Linha branca fina a partir de **`400 m`** *(Zoom 13)* | Desativada *(ignorada pelo firmware)* | Desativada *(ignorada pelo firmware)* |

> 📂 **Quer consultar a matriz completa escala por escala e todas as traduções de tags aplicadas?** Pegue os arquivos detalhados diretamente aqui no repositório: [`maping_tags_coospo_cs600.md`](maping_tags_coospo_cs600.md), [`maping_tags_igpsport_bsc300.md`](maping_tags_igpsport_bsc300.md) e [`maping_tags_xoss_nav_pro.md`](maping_tags_xoss_nav_pro.md).

---

### 🚀 Passo a Passo Detalhado (PT-BR)

1. **Pré-requisitos:** Instale **Python 3.10+** (com `tkinter`) e **Java 17+** (Eclipse Temurin / OpenJDK). No macOS: `brew install python-tk openjdk@17`.
2. **Baixe os Dados do Mapa (`.osm.pbf`):** Baixe o recorte do seu estado/país no [Geofabrik](https://download.geofabrik.de/) ou uma área personalizada no [BBBike](https://extract.bbbike.org/).
3. **Configure e Compile:**
   * Abra o `GPS_map_studio.py` e escolha o perfil do seu ciclocomputador.
   * Carregue o arquivo `.osm.pbf` (as coordenadas são lidas automaticamente) ou cole um ponto central + raio em km.
   * Selecione um preset ou ajuste as camadas desejadas e clique em **▶ Gerar Mapas**.
4. **Envie via USB:** Conecte o ciclocomputador no cabo USB, abra a **Aba 5 (Sincronizar USB)**, clique em **🔄 Detectar GPS USB**, marque os mapas desejados e clique em **📲 Enviar Mapas Marcados com Backup (Maps_BKP)**.

---

### 🤝 Sugestões, Feedback & Novos Perfis (Forks Bem-Vindos!)

* **Opiniões e Testes em Campo:** Usou os mapas no seu pedal ou quer compartilhar impressões sobre algum perfil? Abra uma **Issue** ou **Discussion** aqui no repositório!
* **Adicione o Perfil do Seu Próprio GPS:** Os perfis ficam organizados em `core/devices/` (`cs600.py`, `bsc300.py`, `navpro.py`) como estruturas curtas em Python (`@dataclass`) definindo intervalos de zoom, camadas padrão e tipo de gravação. Sinta-se à vontade para fazer um **fork do repositório**, duplicar um perfil em `core/devices/` para o seu aparelho (ex.: Magene, Bryton, Wahoo, Garmin) e enviar um *Pull Request*!

### Referências e Trabalhos Anteriores da Comunidade
Embora esta ferramenta tenha sido desenvolvida de forma independente a partir de testes próprios de calibração, reconhecemos e referenciamos as iniciativas pioneiras da comunidade sobre mapas Mapsforge em ciclocomputadores:
* **Hagensieker — Coospo CS600 Custom Maps Guide:** [https://hagensieker.com/2026/06/08/coospo-cs600-maps-building-a-custom-map/](https://hagensieker.com/2026/06/08/coospo-cs600-maps-building-a-custom-map/)
* **Se7enLC — Coospo Map Generation:** [https://github.com/Se7enLC/coospo-map-generation](https://github.com/Se7enLC/coospo-map-generation)
* **manujedi — BSC300-Maps:** [https://github.com/manujedi/BSC300-Maps](https://github.com/manujedi/BSC300-Maps)
* **adrianf0 — bsc300_maps:** [https://github.com/adrianf0/bsc300_maps](https://github.com/adrianf0/bsc300_maps)
* **OpenStreetMap, Mapsforge & Osmosis:** Dados de mapa © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), compilados com [Osmosis](https://github.com/openstreetmap/osmosis) e [Mapsforge Map-Writer](https://github.com/mapsforge/mapsforge).
