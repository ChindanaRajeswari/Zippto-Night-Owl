
import pandas as pd
import numpy as np
import json
from pathlib import Path
from scipy import stats

data_folder = Path("data")

# ---------------------------------------
# 1. Load data
# ---------------------------------------

assignment = pd.read_csv(
    data_folder / "experiment_assignment.csv"
)

orders = pd.read_csv(
    data_folder / "orders_classified.csv"
)

stores = pd.read_csv(data_folder / "stores.csv")

rider_cost = pd.read_csv(
    data_folder / "cost_rider_by_hour.csv"
)

with open(data_folder / "cost_sheet.json", "r") as f:
    costs = json.load(f)

assignment["assigned_at"] = pd.to_datetime(
    assignment["assigned_at"]
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

# ---------------------------------------
# 2. Filter experiment-period orders
# ---------------------------------------

orders = orders[
    orders["created_at_ist"] >=
    pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
].copy()

# Only customers assigned to the experiment
experiment_orders = orders.merge(
    assignment,
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

# Keep orders after each customer's assignment date
experiment_orders = experiment_orders[
    experiment_orders["created_at_ist"].dt.date
    >= experiment_orders["assigned_at"].dt.date
].copy()

experiment_orders["hour"] = (
    experiment_orders["created_at_ist"].dt.hour
)

experiment_orders["order_date"] = (
    experiment_orders["created_at_ist"].dt.date
)

experiment_orders["week"] = (
    (
        experiment_orders["created_at_ist"].dt.date
        - experiment_orders["assigned_at"].dt.date
    ).apply(lambda x: x.days // 7 + 1)
)

experiment_orders["is_night"] = (
    experiment_orders["hour_band"] == "Night"
)

# ---------------------------------------
# 3. Calculate contribution margin
# ---------------------------------------

experiment_orders["net_revenue"] = (
    costs["gross_margin_on_goods"]
    * (
        experiment_orders["gmv"]
        - experiment_orders["discount"]
    )
    + experiment_orders["delivery_fee"]
)

experiment_orders = experiment_orders.merge(
    rider_cost,
    on="hour",
    how="left",
    validate="many_to_one"
)

experiment_orders["packaging_cost"] = (
    costs["packaging_cost_per_order"]
)

stores["night_enabled"] = (
    stores["night_enabled"]
    .astype(str).str.lower().eq("true")
)

experiment_orders = experiment_orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left",
    validate="many_to_one"
)

# Allocate night store cost across ALL night orders
# (not only experiment users)
all_night_orders = orders[
    orders["hour_band"] == "Night"
].copy()

all_night_orders["order_date"] = (
    all_night_orders["created_at_ist"].dt.date
)

night_store_counts = (
    all_night_orders.groupby(["store_id", "order_date"])
    .size()
    .reset_index(name="night_order_count")
)

experiment_orders = experiment_orders.merge(
    night_store_counts,
    on=["store_id", "order_date"],
    how="left"
)

experiment_orders["night_order_count"] = (
    experiment_orders["night_order_count"].fillna(0)
)

experiment_orders["allocated_store_cost"] = 0.0

night_enabled_order = (
    experiment_orders["is_night"]
    & experiment_orders["night_enabled"].fillna(False)
    & (experiment_orders["night_order_count"] > 0)
)

experiment_orders.loc[
    night_enabled_order, "allocated_store_cost"
] = (
    costs["night_store_cost_per_store_per_night_inr"]
    / experiment_orders.loc[
        night_enabled_order, "night_order_count"
    ]
)

experiment_orders["contribution_margin"] = (
    experiment_orders["net_revenue"]
    - experiment_orders["rider_cost_per_order"]
    - experiment_orders["packaging_cost"]
    - experiment_orders["allocated_store_cost"]
)

# ---------------------------------------
# 4. Create one row per assigned user
# ---------------------------------------

user_metrics = (
    experiment_orders.groupby("customer_id")
    .agg(
        total_orders=("order_id", "count"),
        night_orders=("is_night", "sum"),
        total_gmv=("gmv", "sum"),
        total_night_gmv=(
            "gmv",
            lambda x: x[
                experiment_orders.loc[x.index, "is_night"]
            ].sum()
        ),
        total_contribution_margin=(
            "contribution_margin", "sum"
        )
    )
    .reset_index()
)

# Include users with zero orders
users = assignment.merge(
    user_metrics,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

metric_columns = [
    "total_orders",
    "night_orders",
    "total_gmv",
    "total_night_gmv",
    "total_contribution_margin"
]

users[metric_columns] = users[metric_columns].fillna(0)

users["converted"] = (
    users["total_orders"] > 0
).astype(int)

users["night_converted"] = (
    users["night_orders"] > 0
).astype(int)

# ---------------------------------------
# 5. Group-level metrics
# ---------------------------------------

summary = (
    users.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "nunique"),
        converted_users=("converted", "sum"),
        night_converted_users=("night_converted", "sum"),
        total_orders=("total_orders", "sum"),
        total_night_orders=("night_orders", "sum"),
        total_gmv=("total_gmv", "sum"),
        night_gmv=("total_night_gmv", "sum"),
        total_cm=("total_contribution_margin", "sum")
    )
    .reset_index()
)

summary["conversion_rate_pct"] = (
    summary["converted_users"]
    / summary["assigned_users"] * 100
)

summary["night_conversion_rate_pct"] = (
    summary["night_converted_users"]
    / summary["assigned_users"] * 100
)

summary["orders_per_user"] = (
    summary["total_orders"] / summary["assigned_users"]
)

summary["night_orders_per_user"] = (
    summary["total_night_orders"]
    / summary["assigned_users"]
)

summary["night_aov"] = (
    summary["night_gmv"]
    / summary["total_night_orders"].replace(0, np.nan)
)

summary["cm_per_assigned_user"] = (
    summary["total_cm"] / summary["assigned_users"]
)

print("\n========== Q12: EXPERIMENT GROUP SUMMARY ==========")
print(summary.round(4).to_string(index=False))

# ---------------------------------------
# 6. Statistical significance and 95% CI
# ---------------------------------------

def compare_groups(metric):
    free = users.loc[
        users["experiment_group"] == "free_delivery",
        metric
    ].astype(float)

    control = users.loc[
        users["experiment_group"] == "control",
        metric
    ].astype(float)

    difference = free.mean() - control.mean()

    test = stats.ttest_ind(
        free, control, equal_var=False
    )

    se = np.sqrt(
        free.var(ddof=1) / len(free)
        + control.var(ddof=1) / len(control)
    )

    df_num = (
        free.var(ddof=1) / len(free)
        + control.var(ddof=1) / len(control)
    ) ** 2

    df_den = (
        (free.var(ddof=1) / len(free)) ** 2
        / (len(free) - 1)
        +
        (control.var(ddof=1) / len(control)) ** 2
        / (len(control) - 1)
    )

    degrees_freedom = df_num / df_den

    critical = stats.t.ppf(
        0.975, degrees_freedom
    )

    lower = difference - critical * se
    upper = difference + critical * se

    return {
        "metric": metric,
        "free_delivery_mean": free.mean(),
        "control_mean": control.mean(),
        "difference": difference,
        "95%_CI_lower": lower,
        "95%_CI_upper": upper,
        "p_value": test.pvalue
    }

metrics_to_test = [
    "night_orders",
    "total_orders",
    "converted",
    "night_converted",
    "total_contribution_margin"
]

test_results = pd.DataFrame([
    compare_groups(metric)
    for metric in metrics_to_test
])

print("\n========== STATISTICAL TEST RESULTS ==========")
print(test_results.round(5).to_string(index=False))

# Night orders per assigned user percentage lift
group_means = summary.set_index("experiment_group")

control_mean = group_means.loc[
    "control", "night_orders_per_user"
]

free_mean = group_means.loc[
    "free_delivery", "night_orders_per_user"
]

lift = (
    (free_mean - control_mean) / control_mean * 100
    if control_mean != 0 else np.nan
)

print("\nNight orders per assigned user lift:",
      round(lift, 2), "%")

# ---------------------------------------
# 7. Weekly novelty analysis
# ---------------------------------------

weekly = (
    experiment_orders.groupby(
        ["week", "experiment_group"]
    )
    .agg(
        night_orders=("is_night", "sum"),
        all_orders=("order_id", "count")
    )
    .reset_index()
)

# Add all assigned users as denominator each week
weekly_user_counts = (
    assignment.groupby("experiment_group")["customer_id"]
    .nunique()
)

weekly["assigned_users"] = (
    weekly["experiment_group"].map(weekly_user_counts)
)

weekly["night_orders_per_user"] = (
    weekly["night_orders"] / weekly["assigned_users"]
)

weekly_pivot = weekly.pivot(
    index="week",
    columns="experiment_group",
    values="night_orders_per_user"
).reset_index()

weekly_pivot["free_delivery_lift_pct"] = (
    (
        weekly_pivot["free_delivery"]
        - weekly_pivot["control"]
    )
    / weekly_pivot["control"] * 100
)

print("\n========== WEEKLY NOVELTY ANALYSIS ==========")
print(weekly_pivot.round(4).to_string(index=False))

# ---------------------------------------
# 8. Save results
# ---------------------------------------

users.to_csv(
    data_folder / "q12_user_level_metrics.csv",
    index=False
)

summary.to_csv(
    data_folder / "q12_experiment_summary.csv",
    index=False
)

test_results.to_csv(
    data_folder / "q12_statistical_tests.csv",
    index=False
)

weekly_pivot.to_csv(
    data_folder / "q12_weekly_novelty.csv",
    index=False
)

print("\nQ12 experiment analysis completed!")
