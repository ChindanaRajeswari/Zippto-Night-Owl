
import pandas as pd
from pathlib import Path

data_folder = Path("data")

# Experiment assignment
assignment = pd.read_csv(
    data_folder / "experiment_assignment.csv"
)

print("\n========== EXPERIMENT ASSIGNMENT ==========")
print("Columns:", assignment.columns.tolist())
print("Rows:", len(assignment))
print(assignment.head(10).to_string(index=False))

print("\nAssignment value counts:")
for col in assignment.columns:
    if assignment[col].nunique() < 20:
        print("\n", col)
        print(assignment[col].value_counts(dropna=False))

# Customers
customers = pd.read_csv(
    data_folder / "customers.csv"
)

print("\n========== CUSTOMERS ==========")
print("Columns:", customers.columns.tolist())
print("Rows:", len(customers))
print(customers.head(10).to_string(index=False))

# Stores and order data
orders = pd.read_csv(
    data_folder / "orders_classified.csv"
)

print("\n========== CLEANED ORDERS ==========")
print("Columns:", orders.columns.tolist())
print("Rows:", len(orders))

print("\nExperiment file inspection completed!")
