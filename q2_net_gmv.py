import pandas as pd
from pathlib import Path

data_folder = Path("data")

df = pd.read_csv(data_folder / "orders_cleaned_intermediate.csv")

df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

# Separate delivered and refund records
delivered = df[df["status"] == "DELIVERED"].copy()
refunds = df[df["status"] == "REFUNDED"].copy()

# Remove verified duplicate delivered order IDs
delivered = delivered.drop_duplicates(
    subset=["order_id"], keep="first"
)

# Select delivered orders since launch
since_launch = delivered[
    delivered["created_at_ist"] >= launch_date
].copy()

# Refund IDs end with -R.
# Link each refund to its original order ID.
refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

# Keep refunds belonging to since-launch orders
refunds_since_launch = refunds[
    refunds["original_order_id"].isin(since_launch["order_id"])
].copy()

# Add refund amounts for each original order
refund_summary = (
    refunds_since_launch
    .groupby("original_order_id")["gmv"]
    .sum()
    .reset_index()
    .rename(columns={"gmv": "refund_gmv"})
)

# Join refund amounts to delivered orders
result = since_launch.merge(
    refund_summary,
    left_on="order_id",
    right_on="original_order_id",
    how="left"
)

result["refund_gmv"] = result["refund_gmv"].fillna(0)

# Net GMV = Delivered GMV + Negative Refund GMV
city_summary = (
    result.groupby("city")
    .agg(
        delivered_orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        refund_gmv=("refund_gmv", "sum")
    )
    .reset_index()
)

city_summary["net_gmv"] = (
    city_summary["gross_gmv"] + city_summary["refund_gmv"]
)

city_summary = city_summary.sort_values(
    "net_gmv", ascending=False
)

print("\n========== Q2: CITY-WISE NET GMV ==========")
print(city_summary.round(2).to_string(index=False))

print("\nTotal Gross GMV:", round(city_summary["gross_gmv"].sum(), 2))
print("Total Refund GMV:", round(city_summary["refund_gmv"].sum(), 2))
print("Total Net GMV:", round(city_summary["net_gmv"].sum(), 2))

city_summary.to_csv(
    data_folder / "q2_city_net_gmv.csv",
    index=False
)

print("\nQ2 analysis completed and saved!")
