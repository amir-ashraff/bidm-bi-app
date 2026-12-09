# 📊 Egypt Retail Executive BI Dashboard

Interactive Streamlit + Plotly dashboard for sales and profitability analysis (BIDM - Assignment 3).

🔗 **Live app:** https://amir-bidm-assignment3.streamlit.app

## Features
- 4 sidebar filters (date, category, city, segment) with empty-state handling
- 5 KPI cards with deltas vs. the previous period
- 4 interactive Plotly visuals: trend, category comparison, sunburst drilldown, discount-vs-margin
- Automated insight callout and filtered CSV download

## Run locally
pip install -r requirements.txt
streamlit run app.py

## Dataset
Sample retail dataset of 6,000 orders (Jan 2024 - Dec 2025) across 5 categories, 8 Egyptian cities and 3 customer segments. The data is synthetic, generated with scripts/generate_sample_data.py.

## Business recommendations
1. Prioritize Electronics: it is the most profitable category, so protect its stock and marketing budget.
2. Limit deep discounts: discount level and profit margin are negatively correlated (about -0.44), so cap discounts on low-margin items.
3. Plan campaigns and inventory around the March peak and the year-end season, when sales are highest.
