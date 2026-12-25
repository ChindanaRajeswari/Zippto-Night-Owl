
import pandas as pd
import json
from pathlib import Path

data_folder = Path("data")

print("\n========== COST SHEET JSON ==========")

with open(data_folder / "cost_sheet.json", "r") as file:
    cost_data = json.load(file)

print(json.dumps(cost_data, indent=4))

print("\n========== RIDER COST BY HOUR ==========")

rider_cost = pd.read_csv(
    data_folder / "cost_rider_by_hour.csv"
)

print("Columns:")
print(rider_cost.columns.tolist())

print("\nFirst 15 rows:")
print(rider_cost.head(15).to_string(index=False))

print("\n========== STORES DATA ==========")

stores = pd.read_csv(data_folder / "stores.csv")

print("Columns:")
print(stores.columns.tolist())

print("\nFirst 10 rows:")
print(stores.head(10).to_string(index=False))

print("\nCost file inspection completed!")
