"""Generates a sample Egyptian retail dataset (SYNTHETIC - replace with a real dataset if required)."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 6000

catalog = {
    "Electronics": {"Laptops": (22000, 0.14), "Phones": (14000, 0.16), "Accessories": (700, 0.32)},
    "Furniture": {"Chairs": (3500, 0.22), "Tables": (6500, 0.20), "Storage": (4200, 0.24)},
    "Clothing": {"Men": (900, 0.38), "Women": (1100, 0.40), "Kids": (600, 0.36)},
    "Groceries": {"Snacks": (90, 0.18), "Beverages": (70, 0.20), "Staples": (260, 0.12)},
    "Home Appliances": {"Kitchen": (5200, 0.21), "Cleaning": (2800, 0.19), "Cooling": (9500, 0.17)},
}
cities = ["Cairo", "Alexandria", "Giza", "Mansoura", "Tanta", "Aswan", "Luxor", "Port Said"]
city_w = np.array([0.28, 0.20, 0.17, 0.08, 0.07, 0.06, 0.06, 0.08])
segments = ["Consumer", "Corporate", "Small Business"]

days = pd.date_range("2024-01-01", "2025-12-31")
season = 1 + 0.35 * np.isin(days.month, [3, 4, 11, 12]) + 0.002 * np.arange(len(days))
dates = rng.choice(days, size=N, p=season / season.sum())

rows = []
for i in range(N):
    cat = rng.choice(list(catalog))
    sub = rng.choice(list(catalog[cat]))
    price, margin = catalog[cat][sub]
    unit = price * rng.lognormal(0, 0.15)
    qty = int(rng.integers(1, 6))
    disc = float(rng.choice([0, 0.05, 0.10, 0.15, 0.20, 0.30], p=[0.35, 0.2, 0.2, 0.12, 0.08, 0.05]))
    sales = unit * qty * (1 - disc)
    profit = sales * (margin - 0.55 * disc + rng.normal(0, 0.03))
    rows.append((f"ORD-{i+1:05d}", dates[i], cat, sub, rng.choice(cities, p=city_w),
                 rng.choice(segments, p=[0.6, 0.25, 0.15]), qty, disc, round(sales, 2), round(profit, 2)))

df = pd.DataFrame(rows, columns=["order_id", "order_date", "category", "sub_category", "city",
                                 "segment", "quantity", "discount", "sales", "profit"]).sort_values("order_date")
out = Path(__file__).resolve().parent.parent / "data" / "egypt_retail_sales.csv"
df.to_csv(out, index=False)
print(f"Saved {len(df)} rows -> {out}")
