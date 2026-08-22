# AQI City Comparator

An interactive website comparing air quality across Indian cities —
trends, seasonal patterns, health risk categories, and rankings.

**Live demo:** _(add your deployed URL here once live)_

---

## What's in this repo
```
aqi-city-comparator/
├── app.py                          # The Streamlit website
├── requirements.txt
├── data/
│   ├── raw/                        # Raw downloaded data goes here
│   │   └── aqi_kaggle.csv          # Sample data included so app.py runs immediately
│   └── processed/
│       └── aqi_clean.csv           # Cleaned dataset (already generated from sample data)
└── scripts/
    ├── 01_collect_data.py          # Live CPCB data via vayuayan (run on your machine)
    ├── 01b_kaggle_fallback.py      # Instructions for Kaggle historical data
    └── 02_clean_data.py            # Cleans + merges whatever raw data you have
```

**Important:** the `data/raw/aqi_kaggle.csv` and `data/processed/aqi_clean.csv`
included in this repo are **synthetic sample data** (randomly generated
with realistic seasonal patterns), so you can run the website immediately
and see it work. **Replace this with real data before treating it as a
finished project** — see Step 2 below.

---

## Step 1: Run it right now with sample data (2 minutes)
```bash
pip install -r requirements.txt
streamlit run app.py
```
This opens the website in your browser using the included sample data,
so you can see the whole thing working before doing any real data
collection.

---

## Step 2: Replace sample data with real CPCB data

### Option A — Live data via vayuayan (run this on your own computer,
### not a restricted/sandboxed environment)
```bash
python scripts/01_collect_data.py
```
This pulls real historical AQI data city-by-city from CPCB's official
repository. If it fails or only returns ~1 year of data, use Option B
for a longer history.

### Option B — Kaggle historical dataset (recommended for longer history)
```bash
python scripts/01b_kaggle_fallback.py   # prints step-by-step instructions
```
Search Kaggle for **"Air Quality Data in India"** (by rohanrao) or
**"Day wise State wise AQI of Major Cities"**, download the CSV, save it
as `data/raw/aqi_kaggle.csv` (overwriting the sample file).

### Then clean it:
```bash
python scripts/02_clean_data.py
```
This checks for both `aqi_raw.csv` (from Option A) and `aqi_kaggle.csv`
(from Option B) and merges whichever exist. **Check the printed column
names against the `rename_map` inside `02_clean_data.py`** — real-world
CSVs almost never match exactly, so you'll likely need to tweak a couple
of column name mappings the first time.

### Then re-run the app:
```bash
streamlit run app.py
```

---

## Step 3: Deploy live (free, ~10 minutes)

1. **Push to GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial AQI comparator project"
   git remote add origin https://github.com/YOUR_USERNAME/aqi-city-comparator.git
   git push -u origin main
   ```

2. **Deploy on Streamlit Community Cloud (free):**
   - Go to https://share.streamlit.io
   - Sign in with GitHub
   - Click "New app" → select your repo → set main file path to `app.py`
   - Click Deploy

3. You'll get a public URL like `https://your-app-name.streamlit.app` —
   this is what you put on your resume/portfolio.

**Note on data size:** Streamlit Community Cloud has repo size limits
(free tier is fine for a CSV of a few MB, which this should be). If your
real dataset gets large, consider only including 2-3 years of data
rather than the full history, or compressing it.

---

## What to add next (optional, for extra polish)
- An "About / Methodology" page explaining data sources and AQI category
  definitions (CPCB's official breakpoints are already coded into
  `02_clean_data.py`'s `aqi_category()` function — reuse that logic in
  your writeup)
- A map view (city markers colored by current AQI) using Plotly's
  `scatter_geo` or `choropleth`
- Correlation with weather data (temperature, wind speed) if you want to
  go a level deeper analytically

---

## Data source
Central Pollution Control Board (CPCB), Ministry of Environment, Forest
and Climate Change, Government of India — accessed via the `vayuayan`
open-source Python package and/or Kaggle mirrors of the same official data.
