"""
AQI City Comparator -- an interactive website for comparing air quality
across Indian cities.

Run locally:    streamlit run app.py
Deploy live:    push to GitHub, then deploy free at share.streamlit.io
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

DATA_PATH = Path(__file__).parent / "data" / "processed" / "aqi_clean.csv"

st.set_page_config(
    page_title="VayuLens",
    page_icon="🌬️",
    layout="wide",
    initial_sidebar_state="expanded",
)

CATEGORY_COLORS = {
    "Good": "#4ade80",
    "Satisfactory": "#a3e635",
    "Moderate": "#facc15",
    "Poor": "#fb923c",
    "Very Poor": "#f87171",
    "Severe": "#991b1b",
}

CATEGORY_ORDER = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]


def inject_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Overall app background */
    .stApp {
        background: linear-gradient(180deg, #0d1017 0%, #12151f 100%);
    }

    /* Headings use the display face */
    h1, h2, h3 {
        font-family: 'Space Grotesk', sans-serif !important;
        letter-spacing: -0.01em;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #0a0c12;
        border-right: 1px solid #1f2430;
    }

    /* Hero banner */
    .hero-banner {
        border-radius: 14px;
        padding: 2rem 2.2rem;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(255,255,255,0.08);
        position: relative;
        overflow: hidden;
    }
    .hero-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2.1rem;
        font-weight: 700;
        color: #f5f5f5;
        margin: 0 0 0.3rem 0;
        display: flex;
        align-items: center;
        gap: 0.7rem;
    }
    .logo-mark {
        flex-shrink: 0;
    }
    .hero-subtitle {
        color: rgba(255,255,255,0.75);
        font-size: 0.98rem;
        max-width: 640px;
        line-height: 1.5;
    }
    .hero-badge {
        display: inline-block;
        margin-top: 0.9rem;
        padding: 0.35rem 0.85rem;
        border-radius: 999px;
        background: rgba(255,255,255,0.12);
        font-size: 0.82rem;
        font-weight: 600;
        color: #fff;
        letter-spacing: 0.02em;
    }

    /* City metric cards */
    .city-card {
        border-radius: 12px;
        padding: 1.1rem 1.2rem;
        border: 1px solid rgba(255,255,255,0.07);
        background: #171b26;
        height: 100%;
    }
    .city-card-name {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 600;
        font-size: 1.05rem;
        color: #f0f0f0;
        margin-bottom: 0.2rem;
    }
    .city-card-aqi {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        font-size: 2.1rem;
        line-height: 1.1;
        margin: 0.3rem 0;
    }
    .city-card-label {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        font-weight: 600;
        padding: 0.15rem 0.55rem;
        border-radius: 6px;
        display: inline-block;
        margin-bottom: 0.4rem;
    }
    .city-card-meta {
        color: rgba(255,255,255,0.55);
        font-size: 0.82rem;
        margin-top: 0.5rem;
    }

    /* Section headers */
    .section-label {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: rgba(255,255,255,0.4);
        margin: 1.8rem 0 0.3rem 0;
        font-weight: 600;
    }

    /* Kill default streamlit top padding a bit */
    .block-container {
        padding-top: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)


def logo_svg(size: int = 40) -> str:
    """VayuLens mark: a lens ring using the real AQI severity gradient
    (green -> yellow -> orange -> red -> maroon), with a wind-swirl core.
    The identity IS the data scale, not a decorative icon."""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 100 100" class="logo-mark">
        <defs>
            <linearGradient id="aqiRing" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#4ade80"/>
                <stop offset="25%" stop-color="#facc15"/>
                <stop offset="50%" stop-color="#fb923c"/>
                <stop offset="75%" stop-color="#f87171"/>
                <stop offset="100%" stop-color="#991b1b"/>
            </linearGradient>
        </defs>
        <circle cx="50" cy="50" r="42" fill="none" stroke="url(#aqiRing)" stroke-width="7"/>
        <circle cx="50" cy="50" r="26" fill="#12151f" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
        <path d="M 32 46 Q 50 34, 68 46" fill="none" stroke="#e5e5e5" stroke-width="3.5" stroke-linecap="round"/>
        <path d="M 36 58 Q 50 50, 64 58" fill="none" stroke="#e5e5e5" stroke-width="3.5" stroke-linecap="round" opacity="0.6"/>
    </svg>
    """


def hero_gradient_style(avg_aqi: float) -> str:
    """Returns a CSS gradient string that reflects real pollution severity --
    the design itself responds to the data, not just decoration."""
    if avg_aqi <= 50:
        return "linear-gradient(120deg, #14321f 0%, #1c4a2b 100%)"
    elif avg_aqi <= 100:
        return "linear-gradient(120deg, #2f3a14 0%, #47571d 100%)"
    elif avg_aqi <= 200:
        return "linear-gradient(120deg, #4a3a0d 0%, #6b5412 100%)"
    elif avg_aqi <= 300:
        return "linear-gradient(120deg, #4a2a0d 0%, #6b3d12 100%)"
    elif avg_aqi <= 400:
        return "linear-gradient(120deg, #3f1414 0%, #5c1c1c 100%)"
    else:
        return "linear-gradient(120deg, #2e0a0a 0%, #4a0f0f 100%)"


def category_badge_color(category: str) -> str:
    return CATEGORY_COLORS.get(category, "#888")


@st.cache_data
def load_data():
    if not DATA_PATH.exists():
        return None
    df = pd.read_csv(DATA_PATH, parse_dates=["date"])
    return df


def main():
    inject_css()

    df = load_data()

    if df is None:
        st.error(
            "No data found yet. Run `scripts/01_collect_data.py` (or the "
            "Kaggle fallback in `scripts/01b_kaggle_fallback.py`), then "
            "`scripts/02_clean_data.py`, before launching this app."
        )
        st.stop()

    cities_available = sorted(df["city"].unique())

    # --- Sidebar controls ---
    st.sidebar.markdown(f"{logo_svg(28)} **VayuLens**", unsafe_allow_html=True)
    st.sidebar.markdown("### 🎛️ Controls")
    selected_cities = st.sidebar.multiselect(
        "Compare cities",
        options=cities_available,
        default=cities_available[:4] if len(cities_available) >= 4 else cities_available,
    )

    year_options = sorted(df["year"].unique())
    selected_years = st.sidebar.multiselect(
        "Year(s)",
        options=year_options,
        default=year_options,
    )

    st.sidebar.markdown("---")
    st.sidebar.caption(
        "Data: Central Pollution Control Board (CPCB), Government of India."
    )

    if not selected_cities:
        st.info("Select at least one city from the sidebar to see results.")
        st.stop()

    filtered = df[df["city"].isin(selected_cities) & df["year"].isin(selected_years)]

    if filtered.empty:
        st.warning("No data for that combination of cities/years.")
        st.stop()

    overall_avg = filtered["aqi"].mean()

    # --- Hero banner, gradient reflects actual selected data ---
    st.markdown(
        f"""
        <div class="hero-banner" style="background: {hero_gradient_style(overall_avg)};">
            <div class="hero-title">{logo_svg(40)} VayuLens</div>
            <div class="hero-subtitle">
                Comparing air quality across {len(selected_cities)} Indian
                {'city' if len(selected_cities) == 1 else 'cities'} —
                trends, seasonality, and health risk, from real CPCB station data.
            </div>
            <div class="hero-badge">Selection average AQI: {overall_avg:.0f}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- City snapshot cards ---
    st.markdown('<div class="section-label">Snapshot</div>', unsafe_allow_html=True)
    cols = st.columns(len(selected_cities))
    for i, city in enumerate(selected_cities):
        city_df = filtered[filtered["city"] == city]
        if city_df.empty:
            continue
        avg_aqi = city_df["aqi"].mean()
        dominant_category = city_df["category"].mode().iloc[0] if not city_df["category"].mode().empty else "Unknown"
        badge_color = category_badge_color(dominant_category)
        worst_month_num = city_df.groupby("month")["aqi"].mean().idxmax()
        worst_month = pd.Timestamp(2024, worst_month_num, 1).strftime('%B')

        with cols[i]:
            st.markdown(
                f"""
                <div class="city-card">
                    <div class="city-card-name">{city}</div>
                    <div class="city-card-label" style="background:{badge_color}22; color:{badge_color};">
                        {dominant_category}
                    </div>
                    <div class="city-card-aqi" style="color:{badge_color};">{avg_aqi:.0f}</div>
                    <div class="city-card-meta">avg AQI · worst month: {worst_month}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # --- Trend over time ---
    st.markdown('<div class="section-label">AQI Trend Over Time</div>', unsafe_allow_html=True)
    daily_avg = filtered.groupby(["city", "date"], as_index=False)["aqi"].mean()
    fig_trend = px.line(
        daily_avg, x="date", y="aqi", color="city",
        labels={"aqi": "AQI", "date": "Date"},
    )
    fig_trend.update_layout(
        hovermode="x unified",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#e5e5e5",
        legend_title_text="",
        margin=dict(t=10, b=10),
    )
    fig_trend.update_xaxes(gridcolor="rgba(255,255,255,0.06)")
    fig_trend.update_yaxes(gridcolor="rgba(255,255,255,0.06)")
    st.plotly_chart(fig_trend, use_container_width=True)

    # --- Seasonal pattern ---
    st.markdown('<div class="section-label">Seasonal Pattern (Average AQI by Month)</div>', unsafe_allow_html=True)
    monthly_avg = filtered.groupby(["city", "month"], as_index=False)["aqi"].mean()
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    monthly_avg["month_name"] = monthly_avg["month"].apply(lambda m: month_names[m - 1])
    fig_seasonal = px.line(
        monthly_avg.sort_values("month"), x="month_name", y="aqi", color="city",
        markers=True,
        labels={"aqi": "Average AQI", "month_name": "Month"},
    )
    fig_seasonal.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#e5e5e5",
        legend_title_text="",
        margin=dict(t=10, b=10),
    )
    fig_seasonal.update_xaxes(gridcolor="rgba(255,255,255,0.06)")
    fig_seasonal.update_yaxes(gridcolor="rgba(255,255,255,0.06)")
    st.plotly_chart(fig_seasonal, use_container_width=True)

    # --- Health category breakdown ---
    st.markdown('<div class="section-label">Health Category Breakdown (% of days)</div>', unsafe_allow_html=True)
    counts = filtered.groupby(["city", "category"]).size().reset_index(name="count")
    city_totals = counts.groupby("city")["count"].transform("sum")
    counts["pct"] = 100 * counts["count"] / city_totals
    category_pct = counts
    fig_category = px.bar(
        category_pct, x="city", y="pct", color="category",
        color_discrete_map=CATEGORY_COLORS,
        labels={"pct": "% of days", "city": ""},
        category_orders={"category": CATEGORY_ORDER},
    )
    fig_category.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#e5e5e5",
        legend_title_text="",
        margin=dict(t=10, b=10),
    )
    fig_category.update_xaxes(gridcolor="rgba(255,255,255,0.06)")
    fig_category.update_yaxes(gridcolor="rgba(255,255,255,0.06)")
    st.plotly_chart(fig_category, use_container_width=True)

    # --- City ranking ---
    st.markdown('<div class="section-label">City Ranking (all cities in dataset, by average AQI)</div>', unsafe_allow_html=True)
    ranking = df.groupby("city", as_index=False)["aqi"].mean().sort_values("aqi")
    fig_rank = px.bar(
        ranking, x="aqi", y="city", orientation="h",
        color="aqi", color_continuous_scale=["#4ade80", "#facc15", "#fb923c", "#f87171", "#991b1b"],
        labels={"aqi": "Average AQI", "city": ""},
    )
    fig_rank.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#e5e5e5",
        margin=dict(t=10, b=10),
        height=max(400, len(ranking) * 24),
    )
    fig_rank.update_xaxes(gridcolor="rgba(255,255,255,0.06)")
    fig_rank.update_yaxes(gridcolor="rgba(255,255,255,0.06)")
    st.plotly_chart(fig_rank, use_container_width=True)

    st.markdown("---")
    st.caption(
        "Data source: CPCB (Central Pollution Control Board) via public "
        "datasets. Built as a data science portfolio project."
    )


if __name__ == "__main__":
    main()

