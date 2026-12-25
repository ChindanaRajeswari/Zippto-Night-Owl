
import pandas as pd
from pathlib import Path

# STEP 1: Load raw data
data_folder = Path("data")
raw_orders = pd.read_csv(data_folder / "orders.csv")

print("Original raw rows:", len(raw_orders))

# STEP 2: Count UTC rows BEFORE cleaning
raw_utc_mask = raw_orders["created_at"].astype(str).str.endswith("Z")
print("Raw UTC timestamp rows:", raw_utc_mask.sum())

# STEP 3: Remove exact duplicate rows
orders = raw_orders.drop_duplicates().copy()
print("Exact duplicate rows removed:", len(raw_orders) - len(orders))

# STEP 4: Remove test orders
orders = orders[orders["is_test"] == False].copy()
print("Rows after test removal:", len(orders))

# STEP 5: Standardize city names
city_mapping = {
    "bangalore": "bengaluru",
    "blr": "bengaluru",
    "bombay": "mumbai",
    "gurgaon": "gurugram",
    "hyd": "hyderabad"
}

orders["city"] = (
    orders["city"]
    .str.strip()
    .str.lower()
    .replace(city_mapping)
    .str.title()
)

# STEP 6: Fill missing promo codes
orders["promo_code"] = orders["promo_code"].fillna("No Promo")

# STEP 7: Convert timestamps correctly to IST
timestamp_text = orders["created_at"].astype(str).str.strip()

utc_mask = timestamp_text.str.endswith("Z")
ist_mask = ~utc_mask

orders["created_at_ist"] = pd.Series(
    pd.NaT,
    index=orders.index,
    dtype="datetime64[ns, Asia/Kolkata]"
)

# UTC timestamps: convert to IST
orders.loc[utc_mask, "created_at_ist"] = (
    pd.to_datetime(timestamp_text[utc_mask], utc=True)
    .dt.tz_convert("Asia/Kolkata")
)

# App timestamps: already IST, so localize without changing clock time
orders.loc[ist_mask, "created_at_ist"] = (
    pd.to_datetime(timestamp_text[ist_mask])
    .dt.tz_localize("Asia/Kolkata")
)

# STEP 8: Check timestamp conversion
print("\n========== IST CONVERSION CHECK ==========")
print("UTC rows converted:", utc_mask.sum())
print("IST rows retained:", ist_mask.sum())
print(orders[["source_system", "created_at",
              "created_at_ist"]].head(10))

# STEP 9: Create delivered orders dataset
delivered_orders = orders[
    orders["status"] == "DELIVERED"
].copy()

print("\n========== DELIVERED ORDERS ==========")
print("Delivered rows:", len(delivered_orders))
print("Repeated order ID rows in delivered data:",
      delivered_orders["order_id"].duplicated().sum())

# STEP 10: Save cleaned intermediate dataset
orders.to_csv(
    data_folder / "orders_cleaned_intermediate.csv",
    index=False
)

print("\nCleaned intermediate file saved successfully!")

# STEP 11: INVESTIGATE REPEATED DELIVERED ORDER IDs

repeated_ids = delivered_orders.loc[
    delivered_orders["order_id"].duplicated(keep=False),
    "order_id"
].unique()

repeated_records = delivered_orders[
    delivered_orders["order_id"].isin(repeated_ids)
].copy()

print("\n========== REPEATED ORDER ID ANALYSIS ==========")

print("Unique repeated order IDs:", len(repeated_ids))
print("Total rows with repeated IDs:", len(repeated_records))

print("\nRepeated ID group sizes:")
print(
    repeated_records.groupby("order_id")
    .size()
    .value_counts()
    .sort_index()
)

print("\nSample repeated order records:")
print(
    repeated_records[
        [
            "order_id",
            "customer_id",
            "store_id",
            "city",
            "created_at",
            "source_system",
            "status",
            "gmv",
            "discount",
            "delivery_fee"
        ]
    ].sort_values("order_id").head(30).to_string(index=False)
)
# STEP 12: CHECK WHETHER REPEATED IDS ARE THE SAME ORDER

check_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "city",
    "created_at_ist",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes",
    "promo_code"
]

repeated_check = (
    repeated_records
    .groupby("order_id")[check_columns]
    .nunique(dropna=False)
)

same_order = repeated_check.eq(1).all(axis=1)

print("\n========== REPEATED ORDER VERIFICATION ==========")
print("Repeated IDs checked:", len(repeated_check))
print("Pairs matching in all checked fields:", same_order.sum())
print("Pairs with differences:", (~same_order).sum())

print("\nSample pairs with differences:")
different_ids = same_order[~same_order].index

print(
    repeated_records[
        repeated_records["order_id"].isin(different_ids)
    ][
        ["order_id", "customer_id", "store_id", "city",
         "created_at", "created_at_ist", "source_system",
         "gmv", "discount", "delivery_fee"]
    ].sort_values("order_id").head(20).to_string(index=False)
)
# STEP 13: FINAL DUPLICATE CHECK AND REMOVAL

compare_columns = [
    col for col in delivered_orders.columns
    if col not in ["order_id", "source_system", "created_at"]
]

full_check = (
    repeated_records
    .groupby("order_id")[compare_columns]
    .nunique(dropna=False)
)

fully_matching = full_check.eq(1).all(axis=1)

print("\n========== FINAL DUPLICATE CHECK ==========")
print("Fully matching repeated IDs:", fully_matching.sum())
print("IDs with other differences:", (~fully_matching).sum())

if fully_matching.all():
    final_delivered = delivered_orders.drop_duplicates(
        subset="order_id",
        keep="first"
    ).copy()

    print("\nDuplicate rows removed:", len(delivered_orders) - len(final_delivered))
    print("Final delivered orders:", len(final_delivered))

    final_delivered.to_csv(
        data_folder / "orders_final_cleaned.csv",
        index=False
    )

    print("Final cleaned file saved successfully!")
else:
    print("STOP: Some repeated IDs have differences. Do not remove them yet.")
    # STEP 9: NIGHT VS DAY CLASSIFICATION

import pandas as pd
from pathlib import Path

data_folder = Path("data")

df = pd.read_csv(data_folder / "orders_final_cleaned.csv")

# Convert timestamp into datetime
df["created_at_ist"] = pd.to_datetime(df["created_at_ist"])

# Extract hour
df["order_hour"] = df["created_at_ist"].dt.hour

# Classify Night and Day
df["hour_band"] = df["order_hour"].apply(
    lambda hour: "Night" if 0 <= hour < 4 else "Day"
)

print("\n========== NIGHT VS DAY ANALYSIS ==========")
print(df["hour_band"].value_counts())

print("\nNight and Day order percentages:")
print(
    (df["hour_band"].value_counts(normalize=True) * 100).round(2)
)

# Save classified data
df.to_csv(data_folder / "orders_classified.csv", index=False)

print("\nClassified dataset saved successfully!")
# STEP 10: SINCE-LAUNCH ANALYSIS

import pandas as pd
from pathlib import Path

data_folder = Path("data")

df = pd.read_csv(data_folder / "orders_classified.csv")

df["created_at_ist"] = pd.to_datetime(df["created_at_ist"])

launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

# Filter orders from launch date onwards
since_launch = df[df["created_at_ist"] >= launch_date].copy()

print("\n========== SINCE-LAUNCH ANALYSIS ==========")

print("Total delivered orders since launch:", len(since_launch))

print("\nCity-wise delivered orders:")
print(since_launch["city"].value_counts())

print("\nNight vs Day orders since launch:")
print(since_launch["hour_band"].value_counts())

print("\nNight vs Day percentage since launch:")
print(
    (since_launch["hour_band"].value_counts(normalize=True) * 100).round(2)
)

# Save since-launch data
since_launch.to_csv(
    data_folder / "orders_since_launch.csv",
    index=False
)

print("\nSince-launch dataset saved successfully!")