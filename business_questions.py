
import pandas as pd
from pathlib import Path

data_folder = Path("data")

# Load cleaned datasets
all_orders = pd.read_csv(data_folder / "orders_classified.csv")
since_launch = pd.read_csv(data_folder / "orders_since_launch.csv")

print("\n========== BUSINESS QUESTIONS ==========")

# Q1: Total delivered orders across all 16 weeks
print("\nQ1. Total delivered orders:")
print(len(all_orders))

# Q3: Night order share since launch
print("\nQ3. Night order share since launch:")
night_count = (since_launch["hour_band"] == "Night").sum()
total_count = len(since_launch)

print("Night orders:", night_count)
print("Total orders:", total_count)
print("Night order share:", round(night_count / total_count * 100, 2), "%")

# Q4: Average Order Value (AOV), Night vs Day
print("\nQ4. Average Order Value (AOV):")
aov = since_launch.groupby("hour_band")["gmv"].mean()
print(aov.round(2))

# Q5: On-time delivery percentage, Night vs Day
print("\nQ5. On-time delivery percentage:")

since_launch["on_time"] = (
    since_launch["delivered_minutes"]
    <= since_launch["promised_minutes"]
)

on_time = since_launch.groupby("hour_band")["on_time"].mean() * 100
print(on_time.round(2))

# Save results
since_launch.to_csv(
    data_folder / "orders_since_launch.csv",
    index=False
)

print("\nFirst business questions analysis completed!")
