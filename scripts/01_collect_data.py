"""
STEP 1: Collect AQI data for major Indian cities using the `vayuayan`
package, which wraps CPCB's official data repository.

⚠️ RUN THIS ON YOUR OWN COMPUTER, NOT IN A SANDBOX/RESTRICTED NETWORK.
CPCB's servers must be directly reachable.

SETUP:
    pip install vayuayan pandas

USAGE:
    python scripts/01_collect_data.py
"""

from vayuayan import CPCBHistorical
import pandas as pd
from pathlib import Path
import time

RAW_DIR = Path(__file__).parent.parent / "data" / "raw"

# Pick your comparison cities here. Start with a manageable list --
# you can always add more later once the pipeline works end to end.
CITIES = [
    "Delhi",
    "Mumbai",
    "Bengaluru",
    "Chennai",
    "Kolkata",
    "Hyderabad",
    "Pune",
    "Ahmedabad",
]


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    client = CPCBHistorical()

    print("Fetching available states...")
    states = client.get_state_list()
    print(f"Found {len(states)} states.\n")

    all_data = []

    for city in CITIES:
        print(f"Fetching data for {city}...")
        try:
            # download_past_year_aqi_data_city_level pulls the last
            # ~1 year of daily city-level AQI -- run this periodically
            # over time to build up a longer history, or check the
            # package docs (github.com -- search "vayuayan") for a
            # date-range parameter if one exists in your installed version.
            df = client.download_past_year_aqi_data_city_level(city=city)
            if df is not None and len(df) > 0:
                df["city"] = city
                all_data.append(df)
                print(f"  -> got {len(df)} rows")
            else:
                print(f"  -> no data returned for {city}")
        except Exception as e:
            print(f"  -> FAILED for {city}: {e}")
        time.sleep(1)  # be polite to the server, avoid rate limiting

    if not all_data:
        print("\nNo data collected. See docs/troubleshooting.md")
        return

    combined = pd.concat(all_data, ignore_index=True)
    out_path = RAW_DIR / "aqi_raw.csv"
    combined.to_csv(out_path, index=False)
    print(f"\n[DONE] Saved {len(combined)} rows -> {out_path}")


if __name__ == "__main__":
    main()
