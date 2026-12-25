
import pandas as pd
from pathlib import Path

data_folder = Path("data")

# Load files
since_launch = pd.read_csv(
    data_folder / "orders_since_launch.csv"
)

all_cleaned = pd.read_csv(
    data_folder / "orders_cleaned_intermediate.csv"
)

raw = pd.read_csv(
    data_folder / "orders.csv",
    usecols=["created_at"]
)

# ---------------------------------------
# Q7: City with most negative Night CM/order
# ---------------------------------------

cm = pd.read_csv(
    data_folder / "q6_city_contribution_margin.csv"
)

night_cm = cm[cm["hour_band"] == "Night"].copy()

worst_city = night_cm.sort_values(
    "contribution_margin_per_order"
).iloc[0]

print("\n========== Q7: WORST NIGHT CM CITY ==========")
print("City:", worst_city["city"])
print(
    "Night CM per order:",
    round(worst_city["contribution_margin_per_order"], 2)
)

# ---------------------------------------
# Q8: Night repeat rate
# ---------------------------------------

night_orders = since_launch[
    since_launch["hour_band"] == "Night"
].copy()

customer_night_counts = (
    night_orders.groupby("customer_id")
    .size()
)

customers_with_night_orders = len(customer_night_counts)

repeat_customers = (
    customer_night_counts >= 2
).sum()

repeat_rate = (
    repeat_customers / customers_with_night_orders * 100
    if customers_with_night_orders > 0 else 0
)

print("\n========== Q8: NIGHT REPEAT RATE ==========")
print("Customers with at least 1 night order:",
      customers_with_night_orders)
print("Customers with 2 or more night orders:",
      repeat_customers)
print("Night repeat rate:", round(repeat_rate, 2), "%")

# ---------------------------------------
# Q9: Refund rate by Night vs Day
# ---------------------------------------

all_cleaned["created_at_ist"] = pd.to_datetime(
    all_cleaned["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch_date = pd.Timestamp(
    "2026-09-28", tz="Asia/Kolkata"
)

delivered = all_cleaned[
    all_cleaned["status"] == "DELIVERED"
].copy()

# Remove verified duplicate delivered order IDs
delivered = delivered.drop_duplicates(
    subset=["order_id"], keep="first"
)

delivered = delivered[
    delivered["created_at_ist"] >= launch_date
].copy()

delivered["hour"] = delivered["created_at_ist"].dt.hour

delivered["hour_band"] = delivered["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

refunds = all_cleaned[
    all_cleaned["status"] == "REFUNDED"
].copy()

refunds["original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

# Link refund records to original delivered orders
refunds_linked = refunds.merge(
    delivered[["order_id", "hour_band"]],
    left_on="original_order_id",
    right_on="order_id",
    how="inner"
)

refund_summary = (
    refunds_linked.groupby("hour_band")["gmv"]
    .sum()
    .reset_index(name="refund_gmv")
)

gross_summary = (
    delivered.groupby("hour_band")["gmv"]
    .sum()
    .reset_index(name="gross_gmv")
)

refund_rate_summary = gross_summary.merge(
    refund_summary,
    on="hour_band",
    how="left"
)

refund_rate_summary["refund_gmv"] = (
    refund_rate_summary["refund_gmv"].fillna(0)
)

refund_rate_summary["refund_rate_pct"] = (
    refund_rate_summary["refund_gmv"].abs()
    / refund_rate_summary["gross_gmv"] * 100
)

print("\n========== Q9: REFUND RATE ==========")
print(refund_rate_summary.round(2).to_string(index=False))

# ---------------------------------------
# Q10: Duplicate order rows removed
# ---------------------------------------

exact_duplicates_removed = 1133
repeated_delivered_rows_removed = 2413

total_duplicate_rows_removed = (
    exact_duplicates_removed
    + repeated_delivered_rows_removed
)

print("\n========== Q10: DUPLICATE ROWS REMOVED ==========")
print("Exact duplicate rows removed:",
      exact_duplicates_removed)
print("Repeated delivered order rows removed:",
      repeated_delivered_rows_removed)
print("Total duplicate rows removed:",
      total_duplicate_rows_removed)

# ---------------------------------------
# Q11: Raw UTC timestamp rows
# ---------------------------------------

raw_utc_count = (
    raw["created_at"].astype(str).str.endswith("Z").sum()
)

print("\n========== Q11: RAW UTC TIMESTAMPS ==========")
print("Raw rows with UTC timestamps:", raw_utc_count)

# Save Q8 and Q9 results
refund_rate_summary.to_csv(
    data_folder / "q9_refund_rate.csv",
    index=False
)

customer_night_counts.rename(
    "night_order_count"
).reset_index().to_csv(
    data_folder / "q8_night_customer_counts.csv",
    index=False
)

print("\nQ7 to Q11 analysis completed!")
