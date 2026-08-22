"""
STEP 2: Clean and standardize AQI data from whichever source(s) you
collected -- vayuayan live data, Kaggle historical data, or both.

Run: python scripts/02_clean_data.py
"""

import pandas as pd
from pathlib import Path

RAW_DIR = Path(__file__).parent.parent / "data" / "raw"
PROCESSED_DIR = Path(__file__).parent.parent / "data" / "processed"

# AQI health categories, per CPCB's official breakpoints
def aqi_category(aqi: float) -> str:
    if pd.isna(aqi):
        return "Unknown"
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Satisfactory"
    elif aqi <= 200:
        return "Moderate"
    elif aqi <= 300:
        return "Poor"
    elif aqi <= 400:
        return "Very Poor"
    else:
        return "Severe"


def load_and_standardize(path: Path, source_name: str) -> pd.DataFrame:
    df = pd.read_csv(path)

    # Standardize likely column name variants -- inspect your actual
    # file first (print df.columns) and adjust this map if needed.
    rename_map = {
        "City": "city",
        "Date": "date",
        "AQI": "aqi",
        "AQI_Value": "aqi",
        "Air_Quality_Index": "aqi",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})

    required = {"city", "date", "aqi"}
    missing = required - set(df.columns)
    if missing:
        print(f"[WARNING] {path.name} is missing columns {missing} -- "
              f"actual columns are: {list(df.columns)}")
        print("Open this file and update the rename_map in this script "
              "to match its real column names.")
        return pd.DataFrame()

    df = df[["city", "date", "aqi"]].copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce", dayfirst=True)
    df["aqi"] = pd.to_numeric(df["aqi"], errors="coerce")
    df["city"] = df["city"].str.strip().str.title()
    df["source"] = source_name

    before = len(df)
    df = df.dropna(subset=["date", "aqi"])
    after = len(df)
    if before != after:
        print(f"  Dropped {before - after} rows with invalid date/AQI from {path.name}")

    return df


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    sources = []
    live_path = RAW_DIR / "aqi_raw.csv"
    kaggle_path = RAW_DIR / "aqi_kaggle.csv"

    if live_path.exists():
        print(f"Loading {live_path.name}...")
        sources.append(load_and_standardize(live_path, "cpcb_live"))
    if kaggle_path.exists():
        print(f"Loading {kaggle_path.name}...")
        sources.append(load_and_standardize(kaggle_path, "kaggle_historical"))

    sources = [s for s in sources if not s.empty]

    if not sources:
        print("\n[ERROR] No usable data found in data/raw/.")
        print("Run scripts/01_collect_data.py or follow scripts/01b_kaggle_fallback.py first.")
        return

    combined = pd.concat(sources, ignore_index=True)
    combined = combined.drop_duplicates(subset=["city", "date"])
    combined["category"] = combined["aqi"].apply(aqi_category)
    combined["year"] = combined["date"].dt.year
    combined["month"] = combined["date"].dt.month

    out_path = PROCESSED_DIR / "aqi_clean.csv"
    combined.to_csv(out_path, index=False)

    print(f"\n[DONE] Cleaned dataset saved: {out_path}")
    print(f"Rows: {len(combined)}")
    print(f"Cities: {sorted(combined['city'].unique())}")
    print(f"Date range: {combined['date'].min()} to {combined['date'].max()}")


if __name__ == "__main__":
    main()
