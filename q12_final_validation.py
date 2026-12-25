import pandas as pd

# Load datasets
orders = orders = pd.read_csv("data/orders_classified.csv")
assignment = pd.read_csv("data/experiment_assignment.csv")
customers = pd.read_csv("data/customers.csv")

# Clean column names
orders.columns = orders.columns.str.strip()
assignment.columns = assignment.columns.str.strip()
customers.columns = customers.columns.str.strip()

# Convert dates
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], errors="coerce"
)

assignment["assigned_at"] = pd.to_datetime(
    assignment["assigned_at"], errors="coerce"
)

# Merge experiment assignment with customer city
users = assignment.merge(
    customers[["customer_id", "city"]],
    on="customer_id",
    how="left"
)

print("\n========== VALIDATION 1: RANDOMIZATION BALANCE ==========")

print("\nUsers by experiment group:")
print(users["experiment_group"].value_counts())

print("\nCity distribution by experiment group (%):")
city_balance = pd.crosstab(
    users["city"],
    users["experiment_group"],
    normalize="columns"
) * 100

print(city_balance.round(2))

print("\n========== VALIDATION 2: DELIVERY FEE ==========")

experiment_orders = orders.merge(
    assignment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

experiment_orders = experiment_orders[
    (experiment_orders["status"] == "DELIVERED") &
    (experiment_orders["created_at_ist"] >= "2026-09-28")
].copy()

print("\nAverage delivery fee by experiment group:")
print(
    experiment_orders.groupby("experiment_group")["delivery_fee"]
    .agg(["count", "mean", "median", "sum"])
    .round(2)
)

print("\nZero delivery fee percentage by group:")
zero_fee = experiment_orders.assign(
    zero_fee=experiment_orders["delivery_fee"].eq(0)
).groupby("experiment_group")["zero_fee"].mean() * 100

print(zero_fee.round(2))

print("\n========== VALIDATION 3: NIGHT AOV ==========")

experiment_orders["hour"] = (
    experiment_orders["created_at_ist"].dt.hour
)

night_orders = experiment_orders[
    (experiment_orders["hour"] >= 0) &
    (experiment_orders["hour"] < 4)
]

print("\nNight AOV by experiment group:")
print(
    night_orders.groupby("experiment_group")["gmv"]
    .agg(["count", "mean", "median"])
    .round(2)
)

print("\nQ12 final validation checks completed!")
