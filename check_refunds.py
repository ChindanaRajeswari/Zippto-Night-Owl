
import pandas as pd
from pathlib import Path

data_folder = Path("data")

df = pd.read_csv(data_folder / "orders_cleaned_intermediate.csv")

print("\n========== REFUND DATA CHECK ==========")

print("\nStatus counts:")
print(df["status"].value_counts())

refunds = df[df["status"] == "REFUNDED"].copy()

print("\nTotal refund rows:", len(refunds))
print("Total refund GMV:", refunds["gmv"].sum())

print("\nRefund GMV sample:")
print(
    refunds[
        ["order_id", "city", "created_at_ist", "gmv"]
    ].head(10).to_string(index=False)
)

print("\nRefund rows with positive GMV:")
print((refunds["gmv"] > 0).sum())

print("\nRefund rows with negative GMV:")
print((refunds["gmv"] < 0).sum())

print("\nUnique refund order IDs:", refunds["order_id"].nunique())

print("\n========== FILE CHECK COMPLETED ==========")
