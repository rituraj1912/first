"""
FALLBACK / SUPPLEMENT: If vayuayan's live API gives limited history
(often just the past year) or is flaky, use a Kaggle dataset for
longer historical AQI data instead of/alongside it.

This script doesn't auto-download (Kaggle needs your personal API
credentials) -- it tells you exactly what to do.
"""

INSTRUCTIONS = """
KAGGLE FALLBACK -- MANUAL STEPS (5 minutes)

1. Go to Kaggle and search for one of these datasets:
   - "Air Quality Data in India" (rohanrao) -- city-wise, multi-year,
     very widely used for exactly this kind of project
   - "Day wise State wise AQI of Major Cities" (search this exact phrase)

2. Download the CSV (you'll need a free Kaggle account).

3. Save it as: data/raw/aqi_kaggle.csv

4. Run scripts/02_clean_data.py -- it automatically checks for BOTH
   aqi_raw.csv (from vayuayan) and aqi_kaggle.csv, and merges whichever
   ones exist.

WHY USE BOTH:
- Kaggle data: longer history (multiple years), good for seasonal/
  yearly trend analysis
- vayuayan/live CPCB data: more current, good for "what's the AQI
  right now" style features on your dashboard

You don't need both to get started -- Kaggle alone is enough to build
the full website. Add live data later as a bonus feature.
"""

if __name__ == "__main__":
    print(INSTRUCTIONS)
