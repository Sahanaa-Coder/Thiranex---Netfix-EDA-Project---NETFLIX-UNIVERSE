# 🛰️ Netflix Universe – Sci-Fi Analytics Command Center

An interactive, portfolio-grade Exploratory Data Analysis (EDA) dashboard for the Netflix Titles dataset (~8,800 titles). The interface is designed as a futuristic cinematic command center—combining **Netflix core colors, Marvel (Jarvis) HUD graphics, spaceship telemetry panels, and AAA gaming HUDs**.

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.20+-FF7F0E?style=flat-square&logo=plotly&logoColor=white)

---

## 📌 Features & Sectors

### 📡 Hero Command Center (Stats & Status)
- **Flashing Pulse Telemetry** – Real-time status display: `● Mission Status: Netflix Intelligence Online`
- **Stat Modules** – Glowing glassmorphic cards displaying Movies, TV Shows, Countries, and temporal range. Cards float slightly on hover.

### 🪐 Sector 1: Content Galaxy
- **Interactive Orbit HUD** – Custom SVG visualization where genre planet nodes orbit a central glowing Netflix Core sun.
- **Sensor Readout Terminal** – Hovering a planet highlights the orbit path and feeds dynamic metrics (Titles Count, Dominance Index, Briefing) into a monospaced tactical readout panel.

### 📈 Sector 2: Temporal Timeline
- **Ingestion Matrix** – Plotly scatter line plot with glowing hexagon markers charting Movie vs TV additions.
- **Production Era Density** – Overlay histogram mapping content release years.
- **Expansion Telemetry** – Automated narrative cards highlighting peak acquisition years.

### 🌍 Sector 3: Global Stream Map
- **ISO-3 Choropleth** – Global content volume maps using ISO-3 codes for high geographic accuracy, rendered in a custom space gradient sequence.
- **Top 20 Stacked Telemetry** – Horizontal production splits mapping content share.

### 🔬 Sector 4: Content DNA Lab
- **Structural DNA** – Sunburst hierarchies (Type → Rating) and Treemaps showing country vs type composition.
- **Temporal Ingestion Heatmaps** – Ingestion updates grid plotted by Year × Month.
- **Personnel Diagnostics** – Leaderboard bars showing top directors and cast members, alongside a text query search.
- **Semantic Frequencies** – Word frequency bars mapping popular synopsis vocabulary.

### 🤖 Sector 5: Recommender Core
- **Node Matching Engine** – Generates recommendations by scoring genre overlaps, release eras, types, and country origins against a seed title.

### 📋 Sector 6: Database Terminal
- **Table Browser** – Access raw matching grids.
- **CSV Data Exporter** – Download active telemetry slices as CSV.

---

## ⚙️ Design System (Palette)

- **Main Starfield Background:** `#060912` (Deep space black)
- **Secondary HUD Background:** `#0B1020` (Glass panels)
- **Card Fill Background:** `#111827` (Telemetry wrappers)
- **Primary Accent:** `#E50914` (Netflix Red)
- **Secondary Accent:** `#7C3AED` (Cosmic Purple)
- **Highlight Accent:** `#06B6D4` (Neon Cyan)
- **Success Accent:** `#10B981` (Neon Green)
- **Typography:** Inter, sans-serif

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the dashboard
python -m streamlit run app.py
```

Opens at **http://localhost:8501** (or port printed by Streamlit).

---

## 🗂️ Project Structure

```
Netflix EDA Project/
├── app.py                 # Main Streamlit application with templates & routing
├── netflix_titles.csv     # Dataset (~8,800 titles)
├── .streamlit/
│   └── config.toml        # Native theme overrides (accent colors, backgrounds)
├── assets/                # Frontend assets
│   ├── style.css          # CSS glassmorphism, glowing card classes, and animations
│   └── galaxy_hud.html    # SVG orbit system layout template
├── requirements.txt       # Python dependencies
└── README.md              # This documentation
```

---

## 📊 Dataset

- **Source:** [Netflix Shows – Kaggle](https://www.kaggle.com/datasets/shivamb/netflix-shows)
- **Records:** ~8,800 titles
- **Fields:** show_id, type, title, director, cast, country, date_added, release_year, rating, duration, listed_in, description

---

## 📜 License

MIT License – free for personal and educational use.
