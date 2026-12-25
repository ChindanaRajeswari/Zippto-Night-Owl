
import pandas as pd
import json
from pathlib import Path

data_folder = Path("data")

# Load data
orders = pd.read_csv(data_folder / "orders_classified.csv")
all_orders = pd.read_csv(
    data_folder / "orders_cleaned_intermediate.csv"
)
stores = pd.read_csv(data_folder / "stores.csv")
rider_cost = pd.read_csv(
    data_folder / "cost_rider_by_hour.csv"
)

with open(data_folder / "cost_sheet.json", "r") as f:
    costs = json.load(f)

# Convert timestamps to IST
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

all_orders["created_at_ist"] = pd.to_datetime(
    all_orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch_date = pd.Timestamp(
    "2026-09-28", tz="Asia/Kolkata"
)

# Filter delivered orders since launch
orders = orders[
    orders["created_at_ist"] >= launch_date
].copy()

orders["hour"] = orders["created_at_ist"].dt.hour
orders["order_date"] = (
    orders["created_at_ist"].dt.date
)

# Load cost values
gross_margin = costs["gross_margin_on_goods"]
packaging_cost = costs["packaging_cost_per_order"]
night_store_cost = (
    costs["night_store_cost_per_store_per_night_inr"]
)

# Calculate net revenue
orders["net_revenue"] = (
    gross_margin * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

# Add rider cost based on order hour
orders = orders.merge(
    rider_cost,
    on="hour",
    how="left",
    validate="many_to_one"
)

if orders["rider_cost_per_order"].isna().any():
    raise ValueError("Some order hours have no rider cost!")

orders["packaging_cost"] = packaging_cost

# Add store information
stores["night_enabled"] = (
    stores["night_enabled"]
    .astype(str)
    .str.lower()
    .eq("true")
)

orders = orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left",
    validate="many_to_one"
)

if orders["night_enabled"].isna().any():
    raise ValueError("Some orders have unmatched store IDs!")

# Identify analysis end date
analysis_end = all_orders["created_at_ist"].max().normalize()

# Create every calendar night from launch to dataset end
dates = pd.date_range(
    start=launch_date.normalize(),
    end=analysis_end,
    freq="D"
)

night_stores = stores[
    stores["night_enabled"] == True
][["store_id", "city"]].copy()

# Create all possible store-night combinations
night_stores["key"] = 1
date_df = pd.DataFrame({"date": dates.date})
date_df["key"] = 1

store_nights = night_stores.merge(
    date_df,
    on="key"
).drop(columns="key")

# Count delivered night orders for each store-night
night_orders = orders[
    orders["hour_band"] == "Night"
]

store_night_counts = (
    night_orders.groupby(
        ["store_id", "order_date"]
    )
    .size()
    .reset_index(name="order_count")
)

store_nights = store_nights.merge(
    store_night_counts,
    left_on=["store_id", "date"],
    right_on=["store_id", "order_date"],
    how="left"
)

store_nights["order_count"] = (
    store_nights["order_count"].fillna(0)
)

# Every enabled store incurs this cost every night
store_nights["fixed_cost"] = night_store_cost

# Spread cost across orders in each active store-night
store_nights["cost_per_order"] = 0.0

active = store_nights["order_count"] > 0

store_nights.loc[active, "cost_per_order"] = (
    night_store_cost
    / store_nights.loc[active, "order_count"]
)

# Zero-order store-nights still incur the full cost
zero_order_cost = (
    store_nights[
        store_nights["order_count"] == 0
    ]
    .groupby("city")["fixed_cost"]
    .sum()
)

# Attach store-night allocated cost to night orders
orders = orders.merge(
    store_nights[
        ["store_id", "date", "cost_per_order"]
    ],
    left_on=["store_id", "order_date"],
    right_on=["store_id", "date"],
    how="left"
)

orders["cost_per_order"] = (
    orders["cost_per_order"].fillna(0)
)

# Day orders do not have night store costs
orders.loc[
    orders["hour_band"] == "Day",
    "cost_per_order"
] = 0

# Variable contribution before fixed store costs
orders["contribution_before_store_cost"] = (
    orders["net_revenue"]
    - orders["rider_cost_per_order"]
    - orders["packaging_cost"]
    - orders["cost_per_order"]
)

# City and hour-band summary
summary = (
    orders.groupby(["city", "hour_band"])
    .agg(
        orders=("order_id", "count"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost_per_order", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        allocated_store_cost=("cost_per_order", "sum"),
        contribution_before_zero_order_cost=(
            "contribution_before_store_cost", "sum"
        )
    )
    .reset_index()
)

# Add zero-order store-night costs to Night results
summary["zero_order_store_cost"] = 0.0

for i, row in summary.iterrows():
    if row["hour_band"] == "Night":
        summary.loc[i, "zero_order_store_cost"] = (
            zero_order_cost.get(row["city"], 0)
        )

summary["total_store_cost"] = (
    summary["allocated_store_cost"]
    + summary["zero_order_store_cost"]
)

summary["total_contribution_margin"] = (
    summary["contribution_before_zero_order_cost"]
    - summary["zero_order_store_cost"]
)

summary["contribution_margin_per_order"] = (
    summary["total_contribution_margin"]
    / summary["orders"]
)

# Overall Night vs Day summary
overall = (
    summary.groupby("hour_band")
    .agg(
        orders=("orders", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        store_cost=("total_store_cost", "sum"),
        contribution_margin=("total_contribution_margin", "sum")
    )
    .reset_index()
)

overall["cm_per_order"] = (
    overall["contribution_margin"] / overall["orders"]
)

print("\n========== Q6: CITY-WISE CONTRIBUTION MARGIN ==========")
print(summary.round(2).to_string(index=False))

print("\n========== NIGHT VS DAY OVERALL ==========")
print(overall.round(2).to_string(index=False))

print("\n========== STORE-NIGHT COST CHECK ==========")
print("Night-enabled stores:", len(night_stores["store_id"].unique()))
print("Number of calendar nights:", len(dates))
print("Total store-night combinations:", len(store_nights))
print(
    "Zero-order store-nights:",
    (store_nights["order_count"] == 0).sum()
)
print(
    "Total zero-order store-night cost:",
    round(store_nights.loc[
        store_nights["order_count"] == 0,
        "fixed_cost"
    ].sum(), 2)
)

# Save results
summary.to_csv(
    data_folder / "q6_city_contribution_margin.csv",
    index=False
)

overall.to_csv(
    data_folder / "q6_night_day_contribution_margin.csv",
    index=False
)

print("\nQ6 analysis completed successfully!")
