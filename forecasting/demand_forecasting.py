# ======================================================================
# MODULE 5: Simple Demand Forecasting  -  "Aurelia Jewels"
#
# What this script does:
#   1. Adds up the clean sales data by month (36 months): revenue AND units
#   2. Tests 3 simple forecasting methods on the LAST 6 months (a "backtest")
#      and measures their error with MAE and RMSE
#   3. Forecasts the next 3 months (Jan-Mar 2026)
#   4. Makes a rough category-level stock estimate for Jan 2026
#   5. Saves charts (reports/charts) and CSV files (data/processed)
#
# How to run (from the project root folder, Retail-Sales-Analytics):
#   py forecasting/demand_forecasting.py
#
# NOTE: these are SIMPLE methods, not an advanced model.
# ======================================================================

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ----------------------------------------------------------------------
# SECTION 1: SETTINGS AND FOLDERS
# ----------------------------------------------------------------------
MA_WINDOW = 3          # moving average uses the last 3 months
TEST_MONTHS = 6        # the last 6 months are kept aside to test the methods
FORECAST_MONTHS = 3    # we forecast 3 months into the future

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED = PROJECT_ROOT / "data" / "processed"
CHARTS = PROJECT_ROOT / "reports" / "charts"
CHARTS.mkdir(parents=True, exist_ok=True)

# ----------------------------------------------------------------------
# SECTION 2: MONTHLY TOTALS (the history we learn from)
# ----------------------------------------------------------------------
df = pd.read_csv(PROCESSED / "retail_sales_clean.csv", parse_dates=["Order_Date"])

monthly = df.groupby("Year_Month").agg(
    Revenue=("Revenue", "sum"),
    Units=("Quantity", "sum"),
)
print("Months of history:", len(monthly))
print("From", monthly.index[0], "to", monthly.index[-1])

# Names of the 3 future months: 2026-01, 2026-02, 2026-03
last_period = pd.Period(monthly.index[-1], freq="M")
future_months = [str(last_period + i) for i in range(1, FORECAST_MONTHS + 1)]
print("Months to forecast:", future_months)


# ----------------------------------------------------------------------
# SECTION 3: THE FORECASTING METHODS AND THE ERROR MEASURES
# ----------------------------------------------------------------------
def moving_average_forecast(history, n_steps, window=MA_WINDOW):
    """Average of the last `window` values. For months further ahead, the
    forecast itself is added to the history and used again."""
    values = list(history)
    forecasts = []
    for _ in range(n_steps):
        next_value = np.mean(values[-window:])
        forecasts.append(next_value)
        values.append(next_value)
    return np.array(forecasts)


def seasonal_forecast(history, n_steps, use_growth):
    """Same month LAST YEAR. If use_growth is True, multiply by the growth
    between the last 12 months and the 12 months before them."""
    history = np.asarray(history, dtype=float)
    growth = 1.0
    if use_growth:
        growth = history[-12:].sum() / history[-24:-12].sum()
    start = len(history) - 12
    return history[start:start + n_steps] * growth


def one_month_ahead_ma(series, first_index, window=MA_WINDOW):
    """Moving average that is allowed to use the REAL previous months each time
    (the easiest possible case for a moving average)."""
    values = np.asarray(series, dtype=float)
    return np.array([values[i - window:i].mean() for i in range(first_index, len(values))])


def mae(actual, forecast):
    """Mean Absolute Error: the average size of the mistake."""
    return float(np.mean(np.abs(np.asarray(actual) - np.asarray(forecast))))


def rmse(actual, forecast):
    """Root Mean Squared Error: like MAE, but big mistakes count extra."""
    return float(np.sqrt(np.mean((np.asarray(actual) - np.asarray(forecast)) ** 2)))


# ----------------------------------------------------------------------
# SECTION 4: BACKTEST  (train on the early months, test on the latest months)
# ----------------------------------------------------------------------
n_train = len(monthly) - TEST_MONTHS
test_months = list(monthly.index[n_train:])
print("\nTrain months:", n_train, "(", monthly.index[0], "to", monthly.index[n_train - 1], ")")
print("Test months :", TEST_MONTHS, "(", test_months[0], "to", test_months[-1], ")")

backtest = {}          # backtest["Revenue"]["Moving average (3 months)"] = forecasts
evaluation_rows = []

for metric in ["Revenue", "Units"]:
    series = monthly[metric].to_numpy(dtype=float)
    train, actual = series[:n_train], series[n_train:]

    forecasts = {
        "Moving average (3 months)": moving_average_forecast(train, TEST_MONTHS),
        "Seasonal naive (same month last year)": seasonal_forecast(train, TEST_MONTHS, use_growth=False),
        "Seasonal naive x growth": seasonal_forecast(train, TEST_MONTHS, use_growth=True),
        "Moving average, 1 month ahead (uses real data)": one_month_ahead_ma(series, n_train),
    }
    backtest[metric] = forecasts

    for method, f in forecasts.items():
        evaluation_rows.append(
            {"Metric": metric, "Method": method,
             "MAE": round(mae(actual, f), 2), "RMSE": round(rmse(actual, f), 2)}
        )

evaluation = pd.DataFrame(evaluation_rows)
print("\n=== BACKTEST RESULTS (lower is better) ===")
print(evaluation.to_string(index=False))
evaluation.to_csv(PROCESSED / "forecast_evaluation.csv", index=False)

# ----------------------------------------------------------------------
# SECTION 5: FORECAST THE NEXT 3 MONTHS (Jan - Mar 2026)
# Now we use ALL 36 months of history.
# ----------------------------------------------------------------------
future = {}
for metric in ["Revenue", "Units"]:
    series = monthly[metric].to_numpy(dtype=float)
    future[metric] = {
        "MA": moving_average_forecast(series, FORECAST_MONTHS),
        "Seasonal": seasonal_forecast(series, FORECAST_MONTHS, use_growth=True),
    }

future_table = pd.DataFrame(
    {
        "Year_Month": future_months,
        "Revenue_MovingAvg": future["Revenue"]["MA"].round(0),
        "Revenue_SeasonalGrowth": future["Revenue"]["Seasonal"].round(0),
        "Units_MovingAvg": future["Units"]["MA"].round(0),
        "Units_SeasonalGrowth": future["Units"]["Seasonal"].round(0),
    }
)
print("\n=== FORECAST FOR THE NEXT 3 MONTHS ===")
print(future_table.to_string(index=False))

# ----------------------------------------------------------------------
# SECTION 6: SAVE ONE CSV (actual vs forecast) FOR POWER BI
# ----------------------------------------------------------------------
all_months = list(monthly.index) + future_months
out = pd.DataFrame({"Year_Month": all_months})
out["Period"] = ["Train"] * n_train + ["Test"] * TEST_MONTHS + ["Future"] * FORECAST_MONTHS

for metric in ["Revenue", "Units"]:
    out["Actual_" + metric] = list(monthly[metric]) + [np.nan] * FORECAST_MONTHS
    for label, key, bt_name in [("MA", "MA", "Moving average (3 months)"),
                                ("Seasonal", "Seasonal", "Seasonal naive x growth")]:
        column = [np.nan] * n_train + list(backtest[metric][bt_name]) + list(future[metric][key])
        out[f"{label}_Forecast_{metric}"] = column

out = out.round(2)
out.to_csv(PROCESSED / "forecast_monthly.csv", index=False)
print("\nSaved: data/processed/forecast_monthly.csv", out.shape)

# ----------------------------------------------------------------------
# SECTION 7: ROUGH STOCK ESTIMATE PER CATEGORY FOR NEXT MONTH
# Idea: forecast units for next month, then split them using each category's
# share of units sold in the last 12 months.
# This is a ROUGH estimate, not an exact order quantity.
# ----------------------------------------------------------------------
next_month = future_months[0]
next_month_units = future["Units"]["Seasonal"][0]

last_12_months = monthly.index[-12:]
recent = df[df["Year_Month"].isin(last_12_months)]
units_by_category = recent.groupby("Category")["Quantity"].sum().sort_values(ascending=False)
share = units_by_category / units_by_category.sum()

inventory = pd.DataFrame(
    {
        "Category": share.index,
        "Share_of_Units_%": (share.values * 100).round(1),
        "Estimated_Units_Needed": np.ceil(share.values * next_month_units).astype(int),
    }
)
print(f"\n=== ROUGH STOCK ESTIMATE FOR {next_month} (total forecast: {next_month_units:.0f} units) ===")
print(inventory.to_string(index=False))
inventory.to_csv(PROCESSED / "category_inventory_estimate.csv", index=False)
print("Saved: data/processed/category_inventory_estimate.csv")


# ----------------------------------------------------------------------
# SECTION 8: CHARTS (history + backtest + forecast)
# ----------------------------------------------------------------------
def draw_chart(metric, y_label, divisor, file_name):
    n_hist = len(monthly)
    x_hist = np.arange(n_hist)
    x_test = np.arange(n_train, n_hist)
    x_future = np.arange(n_hist, n_hist + FORECAST_MONTHS)

    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.axvspan(n_train - 0.5, n_hist - 0.5, color="#dddddd", alpha=0.5, label="Test months")
    ax.axvspan(n_hist - 0.5, n_hist + FORECAST_MONTHS - 0.5, color="#f3e6c8", alpha=0.6, label="Future months")

    ax.plot(x_hist, monthly[metric] / divisor, color="#8B5E3C", marker="o", label="Actual")
    ax.plot(x_test, backtest[metric]["Moving average (3 months)"] / divisor,
            color="#d9534f", linestyle="--", marker="s", label="Moving average (test)")
    ax.plot(x_test, backtest[metric]["Seasonal naive x growth"] / divisor,
            color="#2e8b57", linestyle="--", marker="^", label="Seasonal x growth (test)")
    ax.plot(x_future, future[metric]["MA"] / divisor,
            color="#d9534f", marker="s", label="Moving average (future)")
    ax.plot(x_future, future[metric]["Seasonal"] / divisor,
            color="#2e8b57", marker="^", label="Seasonal x growth (future)")

    labels = list(monthly.index) + future_months
    ax.set_xticks(range(0, len(labels), 3))
    ax.set_xticklabels(labels[::3], rotation=45)
    ax.set_title(f"Monthly {metric}: history, test and forecast")
    ax.set_xlabel("Month")
    ax.set_ylabel(y_label)
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", fontsize=8)
    plt.tight_layout()
    plt.savefig(CHARTS / file_name, dpi=150)
    plt.close(fig)


draw_chart("Revenue", "Revenue (Rs thousand)", 1000, "06_forecast_revenue.png")
draw_chart("Units", "Units sold", 1, "07_forecast_units.png")
print("Saved charts: reports/charts/06_forecast_revenue.png and 07_forecast_units.png")
print("\nDONE")