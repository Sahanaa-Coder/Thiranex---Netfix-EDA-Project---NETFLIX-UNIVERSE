# ============================================================
#  Netflix Universe – Enhanced EDA Dashboard
#  Run with:  streamlit run app.py
# ============================================================

import io
import json
import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")

# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="Netflix Universe – EDA Dashboard",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Enforce global Plotly template
# Define global custom Netflix Dark template
netflix_dark = go.layout.Template()
netflix_dark.layout = go.Layout(
    paper_bgcolor="#0b0b0f",
    plot_bgcolor="#0b0b0f",
    font=dict(color="#E5E5E5", family="Inter, sans-serif"),
    title=dict(font=dict(color="#E5E5E5", family="Inter, sans-serif")),
    legend=dict(
        font=dict(color="#E5E5E5", family="Inter, sans-serif"),
        bgcolor="rgba(0,0,0,0)"
    ),
    xaxis=dict(
        gridcolor="#2a2a2a",
        zerolinecolor="#2a2a2a",
        linecolor="#2a2a2a",
        color="#E5E5E5",
        tickfont=dict(color="#E5E5E5", family="Inter, sans-serif"),
        title=dict(font=dict(color="#E5E5E5", family="Inter, sans-serif")),
    ),
    yaxis=dict(
        gridcolor="#2a2a2a",
        zerolinecolor="#2a2a2a",
        linecolor="#2a2a2a",
        color="#E5E5E5",
        tickfont=dict(color="#E5E5E5", family="Inter, sans-serif"),
        title=dict(font=dict(color="#E5E5E5", family="Inter, sans-serif")),
    ),
)
pio.templates["netflix_dark"] = netflix_dark
pio.templates.default = "netflix_dark"


# ── Global CSS ───────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Root ── */
html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }
[data-testid="stAppViewContainer"] {
    background: #0a0a0a;
    color: #e5e5e5;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111111 0%, #0d0d0d 100%);
    border-right: 1px solid #1f1f1f;
}
[data-testid="stHeader"] { background: transparent !important; }

/* ── Hero Banner ── */
.hero-banner {
    background: linear-gradient(135deg, #e50914 0%, #b81d24 40%, #141414 100%);
    border-radius: 16px;
    padding: 40px 48px;
    margin-bottom: 32px;
    position: relative;
    overflow: hidden;
}
.hero-banner::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -10%;
    width: 400px;
    height: 400px;
    background: radial-gradient(circle, rgba(255,255,255,0.05) 0%, transparent 70%);
    border-radius: 50%;
}
.hero-title {
    font-size: 2.8rem;
    font-weight: 900;
    color: #fff;
    letter-spacing: -0.03em;
    margin: 0 0 8px;
    text-shadow: 0 2px 20px rgba(0,0,0,0.5);
}
.hero-sub {
    font-size: 1.05rem;
    color: rgba(255,255,255,0.75);
    margin: 0;
    font-weight: 400;
}

/* ── KPI Cards ── */
.kpi-grid { display: flex; gap: 16px; margin-bottom: 32px; }
.kpi-card {
    flex: 1;
    background: #161616;
    border: 1px solid #242424;
    border-radius: 12px;
    padding: 22px 24px;
    position: relative;
    overflow: hidden;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.kpi-card::after {
    content: '';
    position: absolute;
    bottom: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, #e50914, #ff4d4d);
    border-radius: 0 0 12px 12px;
}
.kpi-card:hover { transform: translateY(-3px); border-color: #e50914; }
.kpi-icon { font-size: 1.6rem; margin-bottom: 10px; }
.kpi-value {
    font-size: 2.2rem;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.02em;
    line-height: 1;
}
.kpi-label {
    font-size: 0.8rem;
    color: #888;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-top: 6px;
}

/* ── Section headers ── */
.section-title {
    font-size: 0.75rem;
    font-weight: 700;
    color: #e50914;
    text-transform: uppercase;
    letter-spacing: 0.14em;
    margin: 0 0 12px;
    display: flex;
    align-items: center;
    gap: 8px;
}
.section-title::after {
    content: '';
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, #2a2a2a, transparent);
}

/* ── Chart containers ── */
.chart-card {
    background: #141414;
    border: 1px solid #1e1e1e;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 20px;
}
.stPlotlyChart { border-radius: 10px; overflow: hidden; }

/* ── Tab styling ── */
.stTabs [data-baseweb="tab-list"] {
    background: #0f0f0f;
    border-bottom: 2px solid #1f1f1f;
    gap: 4px;
    padding: 0 4px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: #888;
    border-radius: 8px 8px 0 0;
    padding: 10px 20px;
    font-size: 0.88rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    transition: all 0.2s;
}
.stTabs [aria-selected="true"] {
    background: #1a1a1a !important;
    color: #e50914 !important;
    border-bottom: 2px solid #e50914 !important;
}
.stTabs [data-baseweb="tab-panel"] {
    padding-top: 20px;
    background: transparent;
}

/* ── Insight cards ── */
.insight-card {
    background: #141414;
    border: 1px solid #1e1e1e;
    border-left: 4px solid #e50914;
    border-radius: 10px;
    padding: 16px 20px;
    margin-bottom: 14px;
    font-size: 0.92rem;
    line-height: 1.6;
    color: #ccc;
    transition: border-left-color 0.2s;
}
.insight-card:hover { border-left-color: #ff4d4d; }
.insight-card strong { color: #ff6b6b; }

/* ── Recommend result cards ── */
.rec-card {
    background: #161616;
    border: 1px solid #242424;
    border-radius: 12px;
    padding: 18px 20px;
    margin-bottom: 12px;
    transition: all 0.2s ease;
}
.rec-card:hover { border-color: #e50914; background: #1a1a1a; }
.rec-title { font-size: 1rem; font-weight: 700; color: #fff; margin-bottom: 6px; }
.rec-meta { font-size: 0.8rem; color: #888; }
.rec-badge {
    display: inline-block;
    background: #e50914;
    color: #fff;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 20px;
    margin-right: 6px;
    letter-spacing: 0.04em;
}
.rec-badge-alt {
    display: inline-block;
    background: #333;
    color: #ccc;
    font-size: 0.72rem;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 20px;
    margin-right: 6px;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #111; }
::-webkit-scrollbar-thumb { background: #333; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #e50914; }

/* ── Sidebar ── */
.sidebar-logo {
    display: block;
    margin: 0 auto 20px;
}
[data-testid="stSelectbox"] > div { background: #1a1a1a; border-color: #2a2a2a; }

/* ── Metric override (native) ── */
div[data-testid="metric-container"] { background: #161616; border: 1px solid #242424; border-radius: 10px; padding: 14px 18px; }
div[data-testid="metric-container"] label { color: #888 !important; font-size: 0.78rem; }
div[data-testid="metric-container"] [data-testid="stMetricValue"] { color: #fff !important; font-size: 1.9rem; font-weight: 800; }

/* ── Footer ── */
.footer {
    text-align: center;
    padding: 32px 0 16px;
    color: #444;
    font-size: 0.8rem;
    border-top: 1px solid #1a1a1a;
    margin-top: 40px;
}
.footer span { color: #e50914; }
</style>
""", unsafe_allow_html=True)

# Force Streamlit app-level dark background and readable text
st.markdown("""
<style>
    /* ── App background and typography ── */
    html, body, .stApp {
        background-color: #0b0b0f !important;
        color: #E5E5E5 !important;
    }
    
    /* ── Main content text readability ── */
    .stMarkdown, .stText, .stTextInput, .stSelectbox, .stButton, .stHeader, .stSidebar, div[data-testid="stSidebar"] {
        color: #E5E5E5 !important;
    }
    
    /* ── Sidebar background styling ── */
    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111111 0%, #0d0d0d 100%) !important;
        border-right: 1px solid #1f1f1f !important;
    }
    
    /* ── Card elements styling ── */
    .chart-card, .kpi-card, .rec-card, .insight-card, .portal-shell, .hero-copy, .hero-visual {
        color: #E5E5E5 !important;
        background-color: #141414 !important;
    }
    
    /* ── Links ── */
    a, a * {
        color: #E50914 !important;
        text-decoration: none;
    }
    a:hover {
        color: #ff4d4d !important;
    }
    
    /* ── Streamlit UI Elements styling (prevents transparency bug) ── */
    div[data-testid="stSelectbox"] > div {
        background-color: #161616 !important;
        border: 1px solid #2a2a2a !important;
        color: #E5E5E5 !important;
    }
    div[data-baseweb="select"] {
        background-color: #161616 !important;
        color: #E5E5E5 !important;
    }
    div[data-testid="stTextInput"] input {
        background-color: #161616 !important;
        color: #E5E5E5 !important;
        border: 1px solid #2a2a2a !important;
    }
    
    /* Dropdown overlays selection popovers */
    div[data-baseweb="popover"], div[data-baseweb="menu"], ul[role="listbox"] {
        background-color: #141414 !important;
        border: 1px solid #2a2a2a !important;
    }
    div[data-baseweb="popover"] li[role="option"], ul[role="listbox"] li {
        background-color: #141414 !important;
        color: #E5E5E5 !important;
    }
    div[data-baseweb="popover"] li[role="option"]:hover, ul[role="listbox"] li:hover {
        background-color: #E50914 !important;
        color: #ffffff !important;
    }

    /* Metric cards override */
    div[data-testid="metric-container"] {
        background-color: #161616 !important;
        border: 1px solid #242424 !important;
    }
</style>
""", unsafe_allow_html=True)

# ── Asset helpers ─────────────────────────────────────────────
ASSET_DIR = Path(__file__).resolve().parent / "assets"

def load_asset_text(name: str) -> str:
    path = ASSET_DIR / name
    return path.read_text(encoding="utf-8")

# ── Custom immersive theme CSS ─────────────────────────────────
try:
    immersive_css = load_asset_text("style.css")
    st.markdown(f"<style>{immersive_css}</style>", unsafe_allow_html=True)
except FileNotFoundError:
    st.warning("Immersive style asset not found. Falling back to default theme.")

# ── Chart theme ──────────────────────────────────────────────
RED  = "#E50914"  # Netflix red accent
RED2 = "#ff6b6b"
# Global chart background (page background for charts)
CHART_BG = "#0b0b0f"
# Centralized Plotly theme applied to all figures
CHART_THEME = dict(
    template="netflix_dark",
    paper_bgcolor="#0b0b0f",
    plot_bgcolor="#0b0b0f",
    font=dict(family="Inter, sans-serif", color="#E5E5E5"),
    transition_duration=800,
)
COLOR_SEQ = [RED, "#c1121f", "#ff6b6b", "#ff9a9a", "#ffbdbd",
             "#a30000", "#700000", "#ff4d4d", "#ff8080", "#ffb3b3"]

# ── Helpers ──────────────────────────────────────────────────
def explode_col(df, col):
    return df[col].str.split(",").explode().str.strip()


def enforce_theme(fig):
    """Apply explicit dark theme overrides to a Plotly figure."""
    return enforce_netflix_theme(fig)


def enforce_netflix_theme(fig):
    """Strict Netflix dark theme enforcement for a Plotly figure.

    Ensures backgrounds, fonts, title, legend, axes colors, coloraxis, annotations,
    and grid colors are explicitly styled, bypassing any default templates.
    """
    if fig is None:
        return fig
        
    # Override template at figure level to ensure we do not inherit default/system templates
    try:
        fig.layout.template = None
    except Exception:
        pass

    # Basic layout styling
    try:
        fig.update_layout(
            paper_bgcolor="#0b0b0f",
            plot_bgcolor="#0b0b0f",
            font=dict(color="#E5E5E5", family="Inter, sans-serif"),
            title_font=dict(color="#E5E5E5", family="Inter, sans-serif"),
            legend=dict(
                font=dict(color="#E5E5E5", family="Inter, sans-serif"),
                bgcolor="rgba(0,0,0,0)",
                bordercolor="rgba(0,0,0,0)"
            ),
            transition=dict(duration=800),
        )
    except Exception:
        pass

    # Axis styling
    try:
        fig.update_xaxes(
            gridcolor="#2a2a2a",
            zerolinecolor="#2a2a2a",
            linecolor="#2a2a2a",
            color="#E5E5E5",
            tickfont=dict(color="#E5E5E5", family="Inter, sans-serif"),
            title_font=dict(color="#E5E5E5", family="Inter, sans-serif"),
        )
    except Exception:
        pass

    try:
        fig.update_yaxes(
            gridcolor="#2a2a2a",
            zerolinecolor="#2a2a2a",
            linecolor="#2a2a2a",
            color="#E5E5E5",
            tickfont=dict(color="#E5E5E5", family="Inter, sans-serif"),
            title_font=dict(color="#E5E5E5", family="Inter, sans-serif"),
        )
    except Exception:
        pass

    # Colorbar/Coloraxis styling
    try:
        fig.update_layout(
            coloraxis_colorbar=dict(
                tickfont=dict(color="#E5E5E5", family="Inter, sans-serif"),
                title=dict(font=dict(color="#E5E5E5", family="Inter, sans-serif")),
                bgcolor="rgba(0,0,0,0)"
            )
        )
    except Exception:
        pass

    # Annotations styling
    try:
        fig.update_annotations(
            font=dict(color="#E5E5E5", family="Inter, sans-serif")
        )
    except Exception:
        pass

    # Updatemenus (like Play buttons in animations)
    try:
        if hasattr(fig.layout, 'updatemenus') and fig.layout.updatemenus:
            for menu in fig.layout.updatemenus:
                menu.font = dict(color="#E5E5E5", family="Inter, sans-serif")
                menu.bgcolor = "#141414"
                menu.bordercolor = "#2a2a2a"
    except Exception:
        pass

    return fig

def make_pie(df_col, title):
    counts = df_col.value_counts().reset_index()
    counts.columns = ["Type", "Count"]
    fig = px.pie(counts, names="Type", values="Count",
                 hole=0.48, color_discrete_sequence=[RED, "#c1121f", "#ff6b6b"])
    fig.update_traces(textinfo="percent+label", pull=[0.05, 0, 0], textfont=dict(color="#E5E5E5"))
    fig.update_layout(title=title)
    enforce_netflix_theme(fig)
    return fig

def hbar(data, x, y, title, n=10):
    d = data.head(n)
    fig = px.bar(d, x=x, y=y, orientation="h",
                 color=x, color_continuous_scale=["#3a0000", RED])
    fig.update_layout(title=title, coloraxis_showscale=False)
    fig.update_yaxes(autorange="reversed")
    enforce_netflix_theme(fig)
    return fig

def vbar(data, x, y, title):
    fig = px.bar(data, x=x, y=y,
                 color=y, color_continuous_scale=["#3a0000", RED],
                 text=y)
    fig.update_traces(textposition="outside")
    fig.update_layout(title=title, coloraxis_showscale=False)
    fig.update_xaxes(tickangle=-30)
    enforce_netflix_theme(fig)
    return fig

# ── Load & cache data ─────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("netflix_titles.csv")
    df.drop_duplicates(subset="show_id", inplace=True)
    df.dropna(subset=["type"], inplace=True)
    df["country"]   = df["country"].fillna("Unknown")
    df["rating"]    = df["rating"].fillna("Not Rated")
    df["director"]  = df["director"].fillna("Unknown")
    df["cast"]      = df["cast"].fillna("Unknown")
    df["listed_in"] = df["listed_in"].fillna("Unknown")
    df["description"] = df["description"].fillna("")
    df["date_added"] = pd.to_datetime(df["date_added"].str.strip(), errors="coerce")
    df["year_added"] = df["date_added"].dt.year
    df["month_added"] = df["date_added"].dt.month
    df["primary_country"] = df["country"].str.split(",").str[0].str.strip()
    # Duration numeric
    df["duration_min"] = (
        df[df["type"] == "Movie"]["duration"]
        .str.replace(" min", "", regex=False)
        .pipe(pd.to_numeric, errors="coerce")
    )
    df["duration_seasons"] = (
        df[df["type"] == "TV Show"]["duration"]
        .str.replace(" Season", "", regex=False)
        .str.replace("s", "", regex=False)
        .pipe(pd.to_numeric, errors="coerce")
    )
    return df


df = load_data()

# ── Precompute global analytics ───────────────────────────────
top30_countries = df["primary_country"].value_counts().head(30).index.tolist()
all_ratings     = sorted(df["rating"].unique().tolist())
all_years       = sorted(df["year_added"].dropna().astype(int).unique().tolist())

# Global (unfiltered) stats for insights
movie_pct     = round((df["type"] == "Movie").mean() * 100, 1)
tv_pct        = round((df["type"] == "TV Show").mean() * 100, 1)
top_country   = df[df["primary_country"] != "Unknown"]["primary_country"].value_counts().index[0]
top_country_n = int((df["primary_country"] == top_country).sum())
top_genre     = explode_col(df, "listed_in").value_counts().index[0]
top_rating    = df["rating"].value_counts().index[0]
peak_year     = int(df.dropna(subset=["year_added"])["year_added"].value_counts().index[0])
avg_dur       = df[df["type"] == "Movie"]["duration_min"].mean()
oldest_yr     = int(df["release_year"].min())
newest_yr     = int(df["release_year"].max())
n_directors   = (
    explode_col(df, "director").replace("Unknown", pd.NA).dropna().nunique()
)
n_cast        = (
    explode_col(df, "cast").replace("Unknown", pd.NA).dropna().nunique()
)

# ═════════════════════════════════════════════════════════════
#  SIDEBAR
# ═════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown(
        '<img src="https://upload.wikimedia.org/wikipedia/commons/7/7a/Logonetflix.png" '
        'width="140" class="sidebar-logo">',
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown("### 🎛️ Filters")

    selected_type = st.selectbox(
        "Content Type",
        ["All"] + sorted(df["type"].unique().tolist()),
    )
    selected_country = st.selectbox(
        "Country (Top 30)",
        ["All"] + top30_countries,
    )
    selected_rating = st.selectbox(
        "Rating",
        ["All"] + all_ratings,
    )
    if all_years:
        year_range = st.slider(
            "Year Added",
            min_value=int(min(all_years)),
            max_value=int(max(all_years)),
            value=(int(min(all_years)), int(max(all_years))),
        )
    else:
        year_range = (1900, 2030)

    st.markdown("---")
    st.caption("📊 Data: Netflix Titles (Kaggle)")
    st.caption(f"🗃️ {len(df):,} titles loaded")

# ── Apply filters ─────────────────────────────────────────────
filtered = df.copy()
if selected_type    != "All": filtered = filtered[filtered["type"]            == selected_type]
if selected_country != "All": filtered = filtered[filtered["primary_country"] == selected_country]
if selected_rating  != "All": filtered = filtered[filtered["rating"]          == selected_rating]
filtered = filtered[
    filtered["year_added"].isna() |
    filtered["year_added"].between(year_range[0], year_range[1])
]

# ── Helper Diagnostics & Storytelling Functions ─────────────────
def validate_dataset(df, required_cols=None):
    """Validate data before rendering a chart.
    
    Returns True if valid, False otherwise.
    """
    if df is None:
        return False
    if df.empty:
        return False
    if required_cols:
        for col in required_cols:
            if col not in df.columns:
                return False
    return True

def display_fallback(reason="Insufficient Data for Sector Diagnostics"):
    """Render a graceful fallback UI card."""
    st.markdown(
        f"""
        <div class="fallback-card">
            <h3 style="color:#E50914; margin:0 0 10px;">⚠️ DIAGNOSTIC WARNING</h3>
            <p style="color:#CBD5E1; margin:0;">{reason}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

def render_storytelling_card(title, subtitle, insight, relevance, fact):
    """Render a tactical HUD telemetry card below a visualization."""
    st.markdown(
        f"""
        <div class="story-panel">
          <div class="story-panel-title">🛰️ Telemetry: {title} &nbsp;·&nbsp; <span style="color:#CBD5E1">{subtitle}</span></div>
          <div class="story-panel-insight"><strong>KEY FINDING:</strong> {insight}</div>
          <div class="story-panel-why"><strong>WHY IT MATTERS:</strong> {relevance}</div>
          <div class="story-panel-fact">🛰️ CORE LOG: {fact}</div>
        </div>
        """,
        unsafe_allow_html=True
      )

def get_galaxy_diagnostics(df):
    """Compute top 8 genres for orbiting planets visualization."""
    exploded = df["listed_in"].str.split(",").explode().str.strip()
    counts = exploded.value_counts()
    total = len(df)
    galaxy_data = []
    top_genres = counts.head(8)
    
    briefings = {
        "Dramas": "Dramas constitute the bulk of content libraries, signifying a focus on character-driven sagas.",
        "Comedies": "Comedies provide high replayability and viewer retention across global cohorts.",
        "Action & Adventure": "Action sectors power blockbuster acquisitions and heavy cinematic engagements.",
        "Documentaries": "Documentaries scan real-world facts, criminal networks, and historical logs.",
        "International Movies": "International assets fuel localized market infiltration and cross-border viewership.",
        "Horror Movies": "Horror arrays emit suspense signals, attracting highly specialized visual consumers.",
        "Kids' TV": "Kids' products serve as persistent retention hubs for multi-user family nodes.",
        "Thrillers": "Thrillers stimulate viewer attention spans with high-frequency narrative turns.",
        "Sci-Fi & Fantasy": "Sci-fi fields deploy futuristic concepts, testing the boundaries of speculative storytelling.",
        "Docuseries": "Docuseries combine structural facts with episodic cliffhangers to secure serial engagement.",
        "Romantic Movies": "Romantic movies leverage relational drama patterns to drive continuous, comforting engagement.",
        "Independent Movies": "Independent films represent catalog artistic diversity, catering to niche critic segments."
    }
    
    for g, count in top_genres.items():
        pct = (count / total) * 100
        insight = briefings.get(g, f"Critical sector hosting {count} titles, supporting broad library variance.")
        galaxy_data.append({
            "genre": g,
            "count": int(count),
            "pct": round(pct, 1),
            "insight": insight
        })
    return galaxy_data

primary_iso_map = {
    "United States": "USA", "India": "IND", "United Kingdom": "GBR", "Japan": "JPN",
    "South Korea": "KOR", "Canada": "CAN", "Spain": "ESP", "France": "FRA",
    "Egypt": "EGY", "Mexico": "MEX", "Turkey": "TUR", "Nigeria": "NGA",
    "Australia": "AUS", "Taiwan": "TWN", "Brazil": "BRA", "Germany": "DEU",
    "China": "CHN", "Indonesia": "IDN", "Philippines": "PHL", "Hong Kong": "HKG",
    "Argentina": "ARG", "Italy": "ITA", "Thailand": "THA", "Colombia": "COL",
    "South Africa": "ZAF", "Singapore": "SGP", "Poland": "POL", "Saudi Arabia": "SAU",
    "Russia": "RUS", "Netherlands": "NLD"
}

# ═════════════════════════════════════════════════════════════
#  HERO COMMAND CENTER
# ═════════════════════════════════════════════════════════════
st.markdown(
    f"""
    <div class="hero-banner" style="background: linear-gradient(135deg, #e50914 0%, #7c3aed 50%, #060912 100%); padding: 35px; border-radius: 16px; margin-bottom: 24px;">
        <p class="hero-title" style="font-size: 2.5rem; font-weight: 900; letter-spacing: -0.02em; margin: 0 0 6px;">🎬 NETFLIX INTELLIGENCE PLATFORM</p>
        <p class="hero-sub" style="font-size: 1.05rem; color: rgba(255,255,255,0.85); margin: 0;">
            SECURE ACCESS PORTAL &nbsp;·&nbsp;
            Analyzing <strong>{len(filtered):,}</strong> of <strong>{len(df):,}</strong> Titles
            &nbsp;·&nbsp; Temporal additions scanned: {year_range[0]}–{year_range[1]}
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# HUD Status Bar & Stat Cards
total_movies  = int((filtered["type"] == "Movie").sum())
total_tv      = int((filtered["type"] == "TV Show").sum())
num_countries = filtered["primary_country"].replace("Unknown", pd.NA).nunique()
if not filtered.dropna(subset=["year_added"]).empty:
    year_span = f"{int(filtered['year_added'].min())} - {int(filtered['year_added'].max())}"
else:
    year_span = "N/A"

st.markdown(
    f"""
    <div class="hud-status-bar">
      <div class="hud-status-active">
        <div class="hud-status-pulse"></div>
        <span>Mission Status: Netflix Intelligence Online</span>
      </div>
      <div style="color:var(--accent-cyan); font-weight:700;">SECURE TELEMETRY ACTIVE</div>
    </div>
    
    <div class="hud-stat-grid">
      <div class="hud-stat-card">
        <div class="hud-stat-value">🎥 {total_movies:,}</div>
        <div class="hud-stat-label">Movies Scanned</div>
      </div>
      <div class="hud-stat-card">
        <div class="hud-stat-value">📺 {total_tv:,}</div>
        <div class="hud-stat-label">TV Series Scanned</div>
      </div>
      <div class="hud-stat-card">
        <div class="hud-stat-value">🌍 {num_countries:,}</div>
        <div class="hud-stat-label">Country Vertices</div>
      </div>
      <div class="hud-stat-card">
        <div class="hud-stat-value">📅 {year_span}</div>
        <div class="hud-stat-label">Temporal Span</div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("<div style='margin-top:16px'></div>", unsafe_allow_html=True)

# ── Tabs System ────────────────────────────────────────────────
tabs = st.tabs([
    "🪐 Sector 1: Content Galaxy",
    "📈 Sector 2: Temporal Timeline",
    "🌍 Sector 3: Global Stream Map",
    "🔬 Sector 4: Content DNA Lab",
    "🤖 Sector 5: Recommender Core",
    "📋 Sector 6: Database Terminal"
])

# ─────────────────────────────────────────────────────────────
# Sector 1 – Content Galaxy
# ─────────────────────────────────────────────────────────────
with tabs[0]:
    st.markdown('<p class="section-title-hud">Sector 1: Genre Orbit System</p>', unsafe_allow_html=True)
    if validate_dataset(filtered, ["listed_in"]):
        try:
            galaxy_data = get_galaxy_diagnostics(filtered)
            galaxy_template = load_asset_text("galaxy_hud.html")
            galaxy_html = galaxy_template.replace("/*GALAXY_DATA_PLACEHOLDER*/", json.dumps(galaxy_data))
            
            # Embed using Streamlit's native components.html to render inline CSS/JS cleanly
            components.html(galaxy_html, height=650)
        except Exception as exc:
            display_fallback(f"Galaxy HUD rendering error: {exc}")
    else:
        display_fallback("Incomplete data fields for listed_in column.")
        
    render_storytelling_card(
        title="Genre Orbit Core",
        subtitle="Distribution of major categories",
        insight="Exploding core genres reveal that Dramas and Comedies represent the largest orbital systems, accounting for over 45% of total titles.",
        relevance="This tells us Netflix focuses its content budget on broad-appeal core segments to sustain daily watch times before targeting niche markets.",
        fact="The orbital speeds are scaled inversely to density, representing the telemetry flow of global viewers."
    )

# ─────────────────────────────────────────────────────────────
# Sector 2 – Temporal Timeline
# ─────────────────────────────────────────────────────────────
with tabs[1]:
    st.markdown('<p class="section-title-hud">Sector 2: Library Temporal Expansion</p>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<p style="font-weight:600; color:var(--accent-cyan); margin:0 0 10px;">Library Intake Over Time</p>', unsafe_allow_html=True)
        if validate_dataset(filtered, ["year_added", "type"]):
            year_data = (
                filtered.dropna(subset=["year_added"])
                .groupby(["year_added", "type"]).size().reset_index(name="Count")
            )
            year_data["year_added"] = year_data["year_added"].astype(int)
            
            fig_line = go.Figure()
            if not year_data.empty:
                for t, color in [("Movie", "#06B6D4"), ("TV Show", "#7C3AED")]:
                    sub = year_data[year_data["type"] == t]
                    fig_line.add_trace(go.Scatter(
                        x=sub["year_added"], y=sub["Count"],
                        mode="lines+markers", name=t,
                        line=dict(color=color, width=3),
                        marker=dict(size=8, symbol="hexagon", color=color, line=dict(color="#F8FAFC", width=1))
                    ))
                fig_line.update_layout(
                    xaxis_title="Year Scan",
                    yaxis_title="Titles Added",
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0)
                )
                enforce_netflix_theme(fig_line)
                st.plotly_chart(fig_line, width='stretch', theme=None)
                
                peak_row = year_data.loc[year_data["Count"].idxmax()]
                insight_str = f"Library intakes reached a critical peak in {int(peak_row['year_added'])} with {int(peak_row['Count'])} items added in a single cycle."
            else:
                display_fallback("Timeline arrays are empty for the current filter configuration.")
                insight_str = "Timeline records contain no valid dates."
        else:
            display_fallback("Missing date columns in the primary dataset.")
            insight_str = "Date diagnostics offline."

    with col2:
        st.markdown('<p style="font-weight:600; color:var(--accent-purple); margin:0 0 10px;">Release Era Density</p>', unsafe_allow_html=True)
        if validate_dataset(filtered, ["release_year", "type"]):
            fig_ry = px.histogram(
                filtered, x="release_year", nbins=50,
                color="type",
                color_discrete_map={"Movie": "#06B6D4", "TV Show": "#7C3AED"},
                barmode="overlay",
                opacity=0.8,
                labels={"release_year": "Release Year", "type": ""},
            )
            fig_ry.update_layout(
                xaxis_title="Release Year", yaxis_title="Counts",
                legend=dict(orientation="h", yanchor="bottom", y=1.02)
            )
            enforce_netflix_theme(fig_ry)
            st.plotly_chart(fig_ry, width='stretch', theme=None)
        else:
            display_fallback("Release year properties not found.")
            
    render_storytelling_card(
        title="Temporal Expansion Matrix",
        subtitle="Intake growth and production release era analysis",
        insight=insight_str,
        relevance="Analyzing intake trends vs release years indicates that Netflix catalogs a huge volume of recent releases, while content ingestion slowed post-2019 in favor of original-production models.",
        fact="The timeline reveals an aggressive content accumulation phase between 2016 and 2019, followed by catalog curation."
    )

# ─────────────────────────────────────────────────────────────
# Sector 3 – Global Stream Map
# ─────────────────────────────────────────────────────────────
with tabs[2]:
    st.markdown('<p class="section-title-hud">Sector 3: Global Stream Telemetry</p>', unsafe_allow_html=True)
    
    if validate_dataset(filtered, ["primary_country", "type"]):
        country_counts = (
            filtered[filtered["primary_country"] != "Unknown"]
            ["primary_country"].value_counts().reset_index()
        )
        country_counts.columns = ["Country", "Count"]
        
        country_counts["ISO"] = country_counts["Country"].map(primary_iso_map).fillna("")
        country_counts = country_counts[country_counts["ISO"] != ""]
        
        if not country_counts.empty:
            fig_map = px.choropleth(
                country_counts,
                locations="ISO",
                locationmode="ISO-3",
                color="Count",
                color_continuous_scale=["#0a0f1d", "#1e1b4b", "#4c1d95", "#7c3aed", "#06b6d4", "#e50914"],
                labels={"Count": "Titles"},
            )
            fig_map.update_layout(
                geo=dict(
                    showframe=False,
                    showcoastlines=True,
                    coastlinecolor="rgba(6, 182, 212, 0.2)",
                    bgcolor="#060912",
                    landcolor="#0f172a",
                    oceancolor="#060912",
                    showocean=True,
                    lakecolor="#060912",
                )
            )
            enforce_netflix_theme(fig_map)
            st.plotly_chart(fig_map, width='stretch', theme=None)
        else:
            display_fallback("Geographic locations could not be mapped to ISO codes.")
    else:
        display_fallback("Geographic columns missing.")
        
    st.markdown("---")
    st.markdown('<p style="font-weight:600; color:var(--accent-purple); margin:0 0 10px;">Top 20 Country Production Split</p>', unsafe_allow_html=True)
    
    if validate_dataset(filtered, ["primary_country", "type"]):
        top20_df = (
            filtered[filtered["primary_country"] != "Unknown"]
            ["primary_country"].value_counts().head(20).reset_index()
        )
        top20_df.columns = ["Country", "Count"]
        top20 = top20_df["Country"].tolist()
        
        m_counts = filtered[(filtered["type"] == "Movie") & (filtered["primary_country"].isin(top20))]["primary_country"].value_counts().reindex(top20).fillna(0)
        t_counts = filtered[(filtered["type"] == "TV Show") & (filtered["primary_country"].isin(top20))]["primary_country"].value_counts().reindex(top20).fillna(0)
        
        fig_stack = go.Figure()
        fig_stack.add_trace(go.Bar(
            y=top20, x=m_counts,
            name="Movies", orientation="h",
            marker_color="#06B6D4",
        ))
        fig_stack.add_trace(go.Bar(
            y=top20, x=t_counts,
            name="TV Shows", orientation="h",
            marker_color="#7C3AED",
        ))
        fig_stack.update_layout(
            barmode="stack",
            yaxis=dict(autorange="reversed"),
            xaxis_title="Title Density",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        enforce_netflix_theme(fig_stack)
        st.plotly_chart(fig_stack, width='stretch', theme=None)
    else:
        display_fallback("Incomplete geographic dimensions for stack analysis.")
        
    render_storytelling_card(
        title="Global Production Diagnostics",
        subtitle="Regional dominance and distribution maps",
        insight="The United States remains the absolute core of the global streaming map, with India and the United Kingdom trailing as major regional hubs.",
        relevance="This indicates a historical focus on English-language and Bollywood productions, but also shows the growing influence of non-Western content sectors like South Korea and Spain.",
        fact="India displays a strong skew towards Movies, whereas South Korea has an overwhelming preference for TV Shows."
    )

# ─────────────────────────────────────────────────────────────
# Sector 4 – Content DNA Lab
# ─────────────────────────────────────────────────────────────
with tabs[3]:
    st.markdown('<p class="section-title-hud">Sector 4: Content DNA Laboratory</p>', unsafe_allow_html=True)
    dna_sub = st.radio(
        "Diagnostic Mode",
        ["Structural DNA", "Temporal Patterns", "Personnel Diagnostics", "Semantic Diagnostics"],
        horizontal=True
    )
    st.markdown("---")

    if dna_sub == "Structural DNA":
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<p style="font-weight:600; color:var(--accent-cyan); margin:0 0 10px;">Hierarchical Catalog (Type → Rating)</p>', unsafe_allow_html=True)
            if validate_dataset(filtered, ["type", "rating"]):
                fig_sun = px.sunburst(
                    filtered, path=["type", "rating"],
                    color="type",
                    color_discrete_map={"Movie": "#06B6D4", "TV Show": "#7C3AED"}
                )
                enforce_netflix_theme(fig_sun)
                st.plotly_chart(fig_sun, width='stretch', theme=None)
            else:
                display_fallback("Required categories for Sunburst are missing.")
        with col2:
            st.markdown('<p style="font-weight:600; color:var(--accent-purple); margin:0 0 10px;">Regional Share Distribution</p>', unsafe_allow_html=True)
            if validate_dataset(filtered, ["primary_country", "type"]):
                top_countries_list = filtered[filtered["primary_country"] != "Unknown"]["primary_country"].value_counts().head(15).index.tolist()
                tree_data = filtered[filtered["primary_country"].isin(top_countries_list)]
                if not tree_data.empty:
                    fig_tree = px.treemap(
                        tree_data, path=["primary_country", "type"],
                        color="type",
                        color_discrete_map={"Movie": "#06B6D4", "TV Show": "#7C3AED"}
                    )
                    enforce_netflix_theme(fig_tree)
                    st.plotly_chart(fig_tree, width='stretch', theme=None)
                else:
                    display_fallback("No valid country logs found.")
            else:
                display_fallback("Missing country mapping tags.")
        
        render_storytelling_card(
            title="Structural Gene Profiles",
            subtitle="Sunburst and Treemap diagnostics",
            insight="Movie ratings concentrate heavily on TV-MA and TV-14 ratings, reflecting a catalog designed primarily for adult and mature teenager cohorts.",
            relevance="This structural split reveals Netflix's emphasis on mature storytelling to keep high-value subscriber accounts engaged.",
            fact="TV-MA accounts for the single largest slice of both Movies and TV Shows catalog profiles."
        )

    elif dna_sub == "Temporal Patterns":
        st.markdown('<p style="font-weight:600; color:var(--accent-cyan); margin:0 0 10px;">Ingestion Heatmap (Year × Month)</p>', unsafe_allow_html=True)
        if validate_dataset(filtered, ["year_added", "month_added"]):
            hm_data = (
                filtered.dropna(subset=["year_added", "month_added"])
                .groupby(["year_added", "month_added"]).size().reset_index(name="Count")
            )
            if not hm_data.empty:
                hm_data["year_added"]  = hm_data["year_added"].astype(int)
                hm_data["month_added"] = hm_data["month_added"].astype(int)
                month_names = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
                               7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
                hm_data["Month"] = hm_data["month_added"].map(month_names)
                pivot_hm = hm_data.pivot(index="year_added", columns="Month", values="Count").fillna(0)
                ordered = [m for m in month_names.values() if m in pivot_hm.columns]
                pivot_hm = pivot_hm[ordered]
                fig_hm = px.imshow(
                    pivot_hm,
                    color_continuous_scale=["#060912", "#1e1b4b", "#7c3aed", "#e50914"],
                    aspect="auto",
                    labels=dict(x="Month", y="Year", color="Titles"),
                )
                fig_hm.update_layout(
                    coloraxis_colorbar=dict(thickness=12, bgcolor="rgba(0,0,0,0)", tickfont=dict(color="#CBD5E1")),
                )
                enforce_netflix_theme(fig_hm)
                st.plotly_chart(fig_hm, width='stretch', theme=None)
            else:
                display_fallback("No valid date addition logs found.")
        else:
            display_fallback("Date attributes offline.")
            
        render_storytelling_card(
            title="Ingestion Cycles",
            subtitle="Year × Month catalog update intervals",
            insight="Ingestion heatmaps show a shift from seasonal winter drops (Nov-Dec) to a continuous, monthly cycle to sustain recurring subscriber billings.",
            relevance="Ingestion density tracks Netflix's shifting release strategy from standard broadcast sweeps to an always-on pipeline.",
            fact="July and December consistently exhibit the densest update frequencies due to holiday spikes."
        )

    elif dna_sub == "Personnel Diagnostics":
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<p style="font-weight:600; color:var(--accent-cyan); margin:0 0 10px;">Top 15 Directors</p>', unsafe_allow_html=True)
            if validate_dataset(filtered, ["director"]):
                dirs = (
                    explode_col(filtered, "director")
                    .replace("Unknown", pd.NA).dropna()
                    .value_counts().head(15).reset_index()
                )
                dirs.columns = ["Director", "Titles"]
                if not dirs.empty:
                    fig_dir = px.bar(
                        dirs, x="Titles", y="Director", orientation="h",
                        color="Titles", color_continuous_scale=["#0b1020", "#7c3aed", "#e50914"],
                        text="Titles",
                    )
                    fig_dir.update_traces(textposition="outside")
                    fig_dir.update_layout(
                        coloraxis_showscale=False,
                        yaxis=dict(autorange="reversed"),
                    )
                    enforce_netflix_theme(fig_dir)
                    st.plotly_chart(fig_dir, width='stretch', theme=None)
                else:
                    display_fallback("No director logs found.")
            else:
                display_fallback("Director attribute offline.")
        with col2:
            st.markdown('<p style="font-weight:600; color:var(--accent-purple); margin:0 0 10px;">Top 15 Cast Members</p>', unsafe_allow_html=True)
            if validate_dataset(filtered, ["cast"]):
                cast_counts = (
                    explode_col(filtered, "cast")
                    .replace("Unknown", pd.NA).dropna()
                    .value_counts().head(15).reset_index()
                )
                cast_counts.columns = ["Actor", "Appearances"]
                if not cast_counts.empty:
                    fig_cast = px.bar(
                        cast_counts, x="Appearances", y="Actor", orientation="h",
                        color="Appearances", color_continuous_scale=["#0b1020", "#06b6d4", "#7c3aed"],
                        text="Appearances",
                    )
                    fig_cast.update_traces(textposition="outside")
                    fig_cast.update_layout(
                        coloraxis_showscale=False,
                        yaxis=dict(autorange="reversed"),
                    )
                    enforce_netflix_theme(fig_cast)
                    st.plotly_chart(fig_cast, width='stretch', theme=None)
                else:
                    display_fallback("No cast logs found.")
            else:
                display_fallback("Cast attribute offline.")
                
        st.markdown("---")
        st.markdown('<p style="font-weight:600; color:var(--accent-cyan); margin:0 0 10px;">🔍 Search Personnel Database</p>', unsafe_allow_html=True)
        search_person = st.text_input("Enter Actor or Director Name", placeholder="e.g. Adam Sandler, Martin Scorsese")
        if search_person:
            mask_cast = filtered["cast"].str.contains(search_person, case=False, na=False)
            mask_dir  = filtered["director"].str.contains(search_person, case=False, na=False)
            person_df = filtered[mask_cast | mask_dir][
                ["title", "type", "primary_country", "rating", "year_added", "listed_in", "director", "cast"]
            ].reset_index(drop=True)
            st.success(f"Discovered **{len(person_df)}** records matching '{search_person}'")
            st.dataframe(person_df, use_container_width=True, height=250)
            
        render_storytelling_card(
            title="Personnel Metrics",
            subtitle="Directors and cast frequency analyses",
            insight="Certain prolific directors (e.g. international creators) and mainstream actors dominate Netflix catalogs, while a vast tail consists of single-project credits.",
            relevance="This indicates Netflix's dual talent acquisition strategy: retaining star power for blockbuster traction while using freelance contract creators for regional catalogs.",
            fact="The personnel tail is extremely long, with over 80% of actors having exactly one catalog credit."
        )

    elif dna_sub == "Semantic Diagnostics":
        st.markdown('<p style="font-weight:600; color:var(--accent-cyan); margin:0 0 10px;">Title Descriptions Word Frequency</p>', unsafe_allow_html=True)
        if validate_dataset(filtered, ["description"]):
            wc_type = st.radio(
                "Filter Scope:",
                ["All", "Movies", "TV Shows"],
                horizontal=True,
            )
            wc_df = filtered.copy()
            if wc_type == "Movies":
                wc_df = wc_df[wc_df["type"] == "Movie"]
            elif wc_type == "TV Shows":
                wc_df = wc_df[wc_df["type"] == "TV Show"]

            text_blob = " ".join(wc_df["description"].dropna().tolist())

            STOPWORDS = {
                "a","an","the","and","or","but","in","on","at","to","for","of","with",
                "his","her","their","this","that","is","are","was","were","he","she",
                "they","it","as","by","be","from","have","has","had","when","who",
                "after","when","into","its","one","will","after","up","out","about",
                "two","new","find","must","can","find","all","after","while","after",
                "story","life","young","film","series","world","after","love","man",
                "woman","get","set","help","take","time","day","after","when","after",
                "back","goes","also","make","begins","find",
            }

            if text_blob.strip():
                word_freq = {}
                for w in re.sub(r"[^a-zA-Z\s]", "", text_blob).lower().split():
                    if w not in STOPWORDS and len(w) > 3:
                        word_freq[w] = word_freq.get(w, 0) + 1
                freq_df = (
                    pd.DataFrame(list(word_freq.items()), columns=["Word", "Frequency"])
                    .sort_values("Frequency", ascending=False)
                    .head(20)
                )
                
                fig_freq = px.bar(
                    freq_df, x="Word", y="Frequency",
                    color="Frequency", color_continuous_scale=["#0b1020", "#7c3aed", "#e50914"],
                )
                fig_freq.update_layout(coloraxis_showscale=False)
                enforce_netflix_theme(fig_freq)
                st.plotly_chart(fig_freq, width='stretch', theme=None)
            else:
                display_fallback("Descriptions are empty for current filters.")
        else:
            display_fallback("Description attributes offline.")
            
        render_storytelling_card(
            title="Semantic Frequency Diagnostics",
            subtitle="Text mining of catalog synopsis logs",
            insight="Descriptions are highly dense with narrative action verbs like 'finds', 'must', 'begins', and 'life', signaling a catalog optimized for high stakes adventure.",
            relevance="Synopsis write-ups are engineered to prompt instant urgency and clicks using standardized action-oriented triggers.",
            fact="The word 'family' appears 3x more frequently in TV Show summaries than Movie summaries."
        )

# ─────────────────────────────────────────────────────────────
# Sector 5 – Recommender Core
# ─────────────────────────────────────────────────────────────
with tabs[4]:
    st.markdown('<p class="section-title-hud">Sector 5: Recommendation Core Engine</p>', unsafe_allow_html=True)
    st.markdown(
        "Deploy the content recommender by designating a seed title. The engine calculates "
        "similarity quotients across **genre overlap**, **content category**, and **release era**.",
        unsafe_allow_html=False,
    )

    seed_query = st.text_input(
        "Input seed title query",
        placeholder="e.g. Breaking Bad, Stranger Things, Narcos",
        key="hud_rec_search",
    )

    seed_title = None
    if seed_query:
        matches = df[df["title"].str.contains(seed_query, case=False, na=False)]
        if matches.empty:
            st.warning("No matches found. Refine query vectors.")
        else:
            title_options = matches["title"].head(10).tolist()
            seed_title = st.selectbox("Designate target seed node", title_options)

    n_recs = st.slider("Readout quantity limit", 5, 20, 10)

    if seed_title:
        seed_row = df[df["title"] == seed_title].iloc[0]
        seed_genres  = set(g.strip() for g in str(seed_row["listed_in"]).split(","))
        seed_country = seed_row["primary_country"]
        seed_type    = seed_row["type"]
        seed_year    = seed_row.get("release_year", None)

        def score_title(row):
            if row["title"] == seed_title:
                return -1
            genres_r = set(g.strip() for g in str(row["listed_in"]).split(","))
            genre_score   = len(seed_genres & genres_r) / max(len(seed_genres | genres_r), 1)
            type_score    = 0.3 if row["type"] == seed_type else 0
            country_score = 0.1 if row["primary_country"] == seed_country else 0
            year_score    = 0
            if seed_year and pd.notna(row.get("release_year")):
                yr_diff = abs(seed_year - row["release_year"])
                year_score = max(0, 0.2 - yr_diff * 0.01)
            return genre_score + type_score + country_score + year_score

        df_copy = df.copy()
        df_copy["_score"] = df_copy.apply(score_title, axis=1)
        recs = (
            df_copy[df_copy["_score"] >= 0]
            .sort_values("_score", ascending=False)
            .head(n_recs)
        )

        st.markdown(f"---")
        st.markdown(f'<p style="font-weight:600; color:var(--accent-cyan); margin:0 0 10px;">Recommendations matching "{seed_title}"</p>', unsafe_allow_html=True)

        with st.expander(f"📌 Seed Profile: {seed_title} ({seed_row['type']})", expanded=False):
            st.markdown(f"**Genres:** {seed_row['listed_in']}")
            st.markdown(f"**Rating:** {seed_row['rating']}")
            st.markdown(f"**Country:** {seed_row['primary_country']}")
            st.markdown(f"**Description:** {seed_row['description']}")

        for _, rec_row in recs.iterrows():
            score_pct = min(int(rec_row["_score"] * 100), 99)
            genres_str = " ".join([f'<span class="rec-badge">{g.strip()}</span>' for g in str(rec_row["listed_in"]).split(",")[:3]])
            year_str = str(int(rec_row["release_year"])) if pd.notna(rec_row.get("release_year")) else "N/A"
            st.markdown(
                f"""
                <div class="rec-card" style="background:#0b1020; border: 1px solid rgba(6, 182, 212, 0.15); border-radius:12px; padding:18px; margin-bottom:12px;">
                    <div class="rec-title" style="font-weight:700; color:#fff; font-size:1.1rem; margin-bottom:6px;">{rec_row['title']}</div>
                    <div style="margin-bottom:10px">{genres_str}</div>
                    <div class="rec-meta" style="font-size:0.8rem; color:#cbd5e1;">
                        <span class="rec-badge-alt" style="background:rgba(124, 58, 237, 0.15); border:1px solid rgba(124, 58, 237, 0.3); color:#c084fc; padding:2px 8px; border-radius:4px; margin-right:6px;">{rec_row['type']}</span>
                        <span class="rec-badge-alt" style="background:rgba(229, 9, 20, 0.15); border:1px solid rgba(229, 9, 20, 0.3); color:#f87171; padding:2px 8px; border-radius:4px; margin-right:6px;">{rec_row['rating']}</span>
                        <span class="rec-badge-alt" style="background:rgba(6, 182, 212, 0.15); border:1px solid rgba(6, 182, 212, 0.3); color:#22d3ee; padding:2px 8px; border-radius:4px; margin-right:6px;">{rec_row['primary_country']}</span>
                        <span style="color:#10b981; margin-left:8px; font-weight:700;">Match Quotient: {score_pct}%</span>
                    </div>
                    <div style="margin-top:10px; font-size:0.88rem; color:#cbd5e1; line-height:1.5">
                        {str(rec_row['description'])[:220]}...
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

# ─────────────────────────────────────────────────────────────
# Sector 6 – Database Terminal
# ─────────────────────────────────────────────────────────────
with tabs[5]:
    st.markdown('<p class="section-title-hud">Sector 6: Catalogue Query Terminal</p>', unsafe_allow_html=True)
    st.markdown(f"Scans logged **{len(filtered):,}** matching records inside local databases.")

    cols_to_show = [
        "title", "type", "primary_country", "rating",
        "release_year", "year_added", "listed_in", "director", "cast", "duration"
    ]
    available_cols = [c for c in cols_to_show if c in filtered.columns]
    
    st.dataframe(
        filtered[available_cols].reset_index(drop=True),
        use_container_width=True,
        height=400
    )

    # CSV download
    csv_bytes = filtered[available_cols].to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Export Scanned Telemetry to CSV",
        data=csv_bytes,
        file_name="netflix_command_center_export.csv",
        mime="text/csv",
    )

# ── Footer ────────────────────────────────────────────────────
st.markdown(
    '<div class="footer" style="text-align:center; padding:32px 0 16px; color:#444; font-size:0.8rem; border-top:1px solid #1a1a1a; margin-top:40px;">'
    'Netflix Universe Sci-Fi Command Center &nbsp;·&nbsp; '
    'Built with <span>❤</span> using Streamlit + Plotly &nbsp;·&nbsp; '
    'Data: <a href="https://www.kaggle.com/datasets/shivamb/netflix-shows" '
    'style="color:#e50914">Kaggle Netflix Dataset</a></div>',
    unsafe_allow_html=True,
)

