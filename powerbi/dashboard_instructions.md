# Aurelia Jewels Dashboard: Instructions

Power BI file: `powerbi/Aurelia_Jewels_Dashboard.pbix`
All data is **synthetic** (randomly generated). No real customers.

## What the dashboard shows
| Page | Content |
|---|---|
| Sales Overview | KPI cards, monthly revenue trend, revenue by category, top 10 products, revenue by city, year-over-year table, festive share |
| Product & Customer Analytics | Revenue by age group and gender, top 10 products by units, units by category, discount analysis, category revenue share |
| Demand & Forecasting | Forecast vs actual (revenue and units), forecast error table (MAE, RMSE), Jan 2026 stock estimate by category |

## Data sources (all in `data/processed/`)
| File | Used for |
|---|---|
| retail_sales_clean.csv | `sales` table (8,000 orders, 7 columns kept) |
| products.csv | `products` table (39 products) |
| customers.csv | `customers` table (1,500 customers) |
| forecast_monthly.csv | actual and forecast values by month |
| forecast_evaluation.csv | MAE and RMSE for each method |
| category_inventory_estimate.csv | rough stock estimate per category |

## Data model
- `Dates` (calendar table, 2023-2025) connects to `sales[Order_Date]`
- `products[Product_ID]` connects to `sales[Product_ID]`
- `customers[Customer_ID]` connects to `sales[Customer_ID]`
- All three are one-to-many, single direction.
- The three forecast tables have no relationships.

## Main measures
Total Revenue, Total Orders, Total Quantity, Average Order Value, Average Quantity,
Revenue Last Year, YoY Growth %, Revenue Share %, Festive Revenue %,
Forecast Revenue Jan 2026, Forecast Units Jan 2026, Forecast Revenue Q1 2026.

## Slicers
Year, Category and City filter pages 1 and 2. They do not filter page 3,
because the forecast tables are not linked to the sales data.

## How to refresh
1. Re-run the Python scripts if the data changed (see the project README).
2. In Power BI: Home > Refresh.
3. If files were moved: Home > Transform data > Data source settings > Change source.

## Checks (dashboard must match SQL and Pandas)
Total revenue 13,222,508.15, orders 8,000, units 11,979, average order value 1,652.81.

## Notes
- Forecast numbers come from `forecasting/demand_forecasting.py`; Power BI only displays them.
- Forecast methods are simple (moving average, seasonal naive x growth), not an advanced model.
- Synthetic data has built-in seasonality and growth, so results do not describe a real market.