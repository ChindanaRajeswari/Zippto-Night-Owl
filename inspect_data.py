import pandas as pd
from pathlib import Path

data_folder = Path("data")

print("ZIP PTO NIGHT OWL PROJECT")
print("-------------------------")

for file in data_folder.iterdir():
    print(file.name)

orders = pd.read_csv(data_folder / "orders.csv")

print("\nOrders dataset loaded successfully!")
print("Total rows:", len(orders))

print("\nColumn names:")
print(orders.columns.tolist())

print("\nFirst 5 rows:")
print(orders.head())

print("\nDATASET SHAPE:")
print(orders.shape)

print("\nALL COLUMN NAMES:")
for col in orders.columns:
    print(col)

print("\nDATA TYPES:")
print(orders.dtypes)

print("\nMISSING VALUES:")
print(orders.isnull().sum())

print("\nDUPLICATE ROWS:")
print(orders.duplicated().sum())

print("\nDATASET INFORMATION:")
orders.info()
print("\nDUPLICATE ORDER IDs:")
print(orders["order_id"].duplicated().sum())

print("\nORDER STATUS:")
print(orders["status"].value_counts())

print("\nCITY SPELLINGS:")
print(orders["city"].value_counts())

print("\nTEST ORDERS:")
print(orders["is_test"].value_counts())

print("\nSOURCE SYSTEM:")
print(orders["source_system"].value_counts())
print("\n1. DUPLICATE ORDER IDs")
print(orders["order_id"].duplicated().sum())

print("\n2. DUPLICATE ORDER ID DETAILS")
print(
    orders[orders["order_id"].duplicated(keep=False)]
    [["order_id", "status", "gmv", "created_at"]]
    .head(10)
)

print("\n3. TIMESTAMP SAMPLE")
print(orders["created_at"].head(20).to_string(index=False))

print("\n4. GMV NEGATIVE ROWS")
print((orders["gmv"] < 0).sum())

print("\n5. REFUNDED ORDER GMV")
print(
    orders.groupby("status")["gmv"]
    .agg(["count", "min", "max", "sum"])
)

print("\n6. TEST ORDER DETAILS")
print(orders[orders["is_test"] == True].head())

print("\n========== DATA QUALITY CHECK ==========")

print("\n1. Total raw rows:")
print(len(orders))

print("\n2. Duplicate order IDs:")
print(orders["order_id"].duplicated().sum())

print("\n3. Unique order IDs:")
print(orders["order_id"].nunique())

print("\n4. Negative GMV rows:")
print((orders["gmv"] < 0).sum())

print("\n5. Zero GMV rows:")
print((orders["gmv"] == 0).sum())

print("\n6. Timestamp examples:")
print(orders["created_at"].head(15).to_string(index=False))

print("\n7. Duplicate order examples:")
print(
    orders[orders["order_id"].duplicated(keep=False)]
    [["order_id", "created_at", "status", "gmv"]]
    .head(15).to_string(index=False)
)
print("\n========== TIMESTAMP ANALYSIS ==========")

timestamp = orders["created_at"].astype(str)

utc_rows = timestamp.str.endswith("Z").sum()

print("UTC timestamp rows:", utc_rows)
print("Non-UTC timestamp rows:", len(orders) - utc_rows)

print("\nUTC examples:")
print(timestamp[timestamp.str.endswith("Z")].head(10))

print("\nNon-UTC examples:")
print(timestamp[~timestamp.str.endswith("Z")].head(10))
print("\n========== DUPLICATE ANALYSIS ==========")

print("Total rows:", len(orders))

print("Duplicate full rows:",
      orders.duplicated().sum())

print("Duplicate order IDs:",
      orders["order_id"].duplicated().sum())

print("Unique order IDs:",
      orders["order_id"].nunique())

print("\nDuplicate order ID frequency:")
print(
    orders["order_id"]
    .value_counts()
    .loc[lambda x: x > 1]
    .head(10)
)

# STEP 1: STANDARDIZE CITY NAMES

city_mapping = {
    "Bengaluru": "Bengaluru",
    "bengaluru": "Bengaluru",
    "Bangalore": "Bengaluru",
    "BLR": "Bengaluru",
    "Mumbai": "Mumbai",
    "mumbai": "Mumbai",
    "Bombay": "Mumbai",
    "Gurugram": "Gurugram",
    "Gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "Hyderabad": "Hyderabad",
    "hyderabad": "Hyderabad",
    "Hyd": "Hyderabad"
}

orders["city"] = orders["city"].replace(city_mapping)

print("\nCLEANED CITY NAMES:")
print(orders["city"].value_counts())

# FINAL CITY NAME CLEANING

orders["city"] = orders["city"].str.strip().str.lower()

orders["city"] = orders["city"].replace({
    "bangalore": "bengaluru",
    "blr": "bengaluru",
    "bombay": "mumbai",
    "gurgaon": "gurugram",
    "hyd": "hyderabad"
})

orders["city"] = orders["city"].str.title()

print("\nFINAL CITY NAMES:")
print(orders["city"].value_counts())

# STEP 2: MISSING VALUES ANALYSIS

print("\nMISSING VALUES ANALYSIS:")

missing_values = orders.isnull().sum()

print(missing_values)

print("\nTOTAL MISSING VALUES:")
print(missing_values.sum())

print("\nMISSING VALUE PERCENTAGE:")
print((missing_values / len(orders)) * 100)

print("\n========== MISSING VALUES ANALYSIS ==========")

missing_values = orders.isnull().sum()

print(missing_values)

print("\nTotal missing values:")
print(missing_values.sum())

print("\nMissing percentage:")
print((missing_values / len(orders) * 100).round(2))

# STEP 3: CLEAN PROMO CODE

orders["promo_code"] = orders["promo_code"].fillna("No Promo")

print("\nPROMO CODE CLEANING:")
print(orders["promo_code"].value_counts())

print("\nREMAINING MISSING VALUES:")
print(orders.isnull().sum())

# STEP 4: INVESTIGATE MISSING DELIVERY TIMES

print("\n========== MISSING DELIVERY TIME ANALYSIS ==========")

missing_delivery = orders[orders["delivered_minutes"].isnull()]

print("\nMissing delivery records by status:")
print(missing_delivery["status"].value_counts())

print("\nMissing delivery records by city:")
print(missing_delivery["city"].value_counts())

print("\nMissing delivery records by source:")
print(missing_delivery["source_system"].value_counts())

print("\nSample missing delivery records:")
print(missing_delivery.head(10))

# STEP 5: CREATE CLEANED DATASET

# Keep original data unchanged
cleaned_orders = orders.copy()

# Remove test orders
cleaned_orders = cleaned_orders[
    cleaned_orders["is_test"] == False
].copy()

print("\n========== TEST ORDER CLEANING ==========")

print("Original rows:", len(orders))
print("Test orders removed:", 
      (orders["is_test"] == True).sum())

print("Rows after test removal:", 
      len(cleaned_orders))

print("\nTest orders remaining:",
      cleaned_orders["is_test"].sum())

# STEP 6: DUPLICATE CLEANING

# Reload original data to preserve raw records
raw_orders = pd.read_csv(data_folder / "orders.csv")

# Count exact duplicate rows
exact_duplicates = raw_orders.duplicated().sum()

# Remove only exact duplicate rows
cleaned_orders = raw_orders.drop_duplicates().copy()

# Remove test orders
cleaned_orders = cleaned_orders[
    cleaned_orders["is_test"] == False
].copy()

print("\n========== DUPLICATE CLEANING ==========")
print("Original raw rows:", len(raw_orders))
print("Exact duplicate rows removed:", exact_duplicates)
print("Rows after duplicate removal:", len(raw_orders.drop_duplicates()))
print("Test orders removed:", raw_orders["is_test"].sum())
print("Final rows after duplicate and test removal:", len(cleaned_orders))

# Check repeated order IDs (do not remove these yet)
print("\nRepeated order ID rows remaining:")
print(cleaned_orders["order_id"].duplicated().sum())

# STEP 7: VERIFY TIMESTAMP FORMAT BY SOURCE

raw_orders = pd.read_csv(data_folder / "orders.csv")

raw_orders["is_utc"] = (
    raw_orders["created_at"].astype(str).str.endswith("Z")
)

print("\n========== TIMESTAMP SOURCE CHECK ==========")

print(pd.crosstab(
    raw_orders["source_system"],
    raw_orders["is_utc"],
    margins=True
))
