import pandas as pd
import sqlite3

connection = sqlite3.connect("zippto_night_owl.db")

# Import delivered orders
orders = pd.read_csv("data/orders_classified.csv")
orders.to_sql(
    "orders_classified",
    connection,
    if_exists="replace",
    index=False
)

# Import all cleaned orders for refunds and cancellations
all_orders = pd.read_csv("data/orders_cleaned_intermediate.csv")
all_orders.to_sql(
    "orders_all_cleaned",
    connection,
    if_exists="replace",
    index=False
)

print("Database created successfully!")
print("Delivered orders:", len(orders))
print("All cleaned orders:", len(all_orders))

connection.close()