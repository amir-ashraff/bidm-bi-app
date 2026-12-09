# 📊 Egypt Retail Executive BI Dashboard

Interactive Streamlit + Plotly dashboard for sales and profitability analysis (BIDM - Assignment 3).

🔗 **Live app:** <PASTE-YOUR-STREAMLIT-URL-HERE>

## Screenshots
<!-- Add 1-2 screenshots: ![Dashboard](docs/screenshot.png) -->

## Features
- 4 sidebar filters (date, category, city, segment) with empty-state handling
- 5 KPI cards with deltas vs. the previous period of equal length
- 4 interactive Plotly visuals: monthly trend, category comparison, sunburst drilldown, discount-vs-margin relationship
- Automated insight callout and filtered CSV download

## Run locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1      # Windows PowerShell
pip install -r requirements.txt
streamlit run app.py
```

## Project structure
```
app.py                      # Dashboard
data/egypt_retail_sales.csv # Dataset
scripts/                    # Data generation script
.streamlit/config.toml      # Theme
requirements.txt
```

## Dataset
<DESCRIBE YOUR DATA SOURCE HERE: name, link, number of rows, date range>

## Business recommendations
1. <Recommendation 1 based on what the dashboard shows>
2. <Recommendation 2>
3. <Recommendation 3>
