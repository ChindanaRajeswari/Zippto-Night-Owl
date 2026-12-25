import sqlite3

# Connect to SQLite database
connection = sqlite3.connect("zippto_night_owl.db")
cursor = connection.cursor()

queries = {
    "Q1 - Total Delivered Orders": """
        SELECT COUNT(*)
        FROM orders_classified
        WHERE status = 'DELIVERED';
    """,

    "Q2 - Day vs Night Orders": """
        SELECT hour_band, COUNT(*)
        FROM orders_classified
        WHERE status = 'DELIVERED'
        GROUP BY hour_band;
    """,

    "Q3 - City-wise Delivered Orders": """
        SELECT city, COUNT(*)
        FROM orders_classified
        WHERE status = 'DELIVERED'
        GROUP BY city
        ORDER BY COUNT(*) DESC;
    """,

    "Q4 - Day vs Night AOV": """
        SELECT hour_band, ROUND(AVG(gmv), 2)
        FROM orders_classified
        WHERE status = 'DELIVERED'
        GROUP BY hour_band;
    """,

    "Q5 - City-wise Day vs Night Orders": """
        SELECT city, hour_band, COUNT(*), ROUND(AVG(gmv), 2)
        FROM orders_classified
        WHERE status = 'DELIVERED'
        GROUP BY city, hour_band
        ORDER BY city, hour_band;
    """,

    "Q6 - Hour-wise Delivered Orders": """
        SELECT order_hour, COUNT(*)
        FROM orders_classified
        WHERE status = 'DELIVERED'
        GROUP BY order_hour
        ORDER BY order_hour;
    """,

    "Q7 - City-wise Refunds and Cancellations": """
        SELECT city, status, COUNT(*)
        FROM orders_all_cleaned
        WHERE status IN ('REFUNDED', 'CANCELLED')
        GROUP BY city, status
        ORDER BY city, status;
    """,

    "Q8 - Average Delivery Time by City": """
        SELECT city, ROUND(AVG(delivered_minutes), 2)
        FROM orders_classified
        WHERE status = 'DELIVERED'
          AND delivered_minutes IS NOT NULL
        GROUP BY city;
    """,

    "Q9 - Promotion-wise Orders": """
        SELECT promo_code, COUNT(*), ROUND(AVG(gmv), 2)
        FROM orders_classified
        WHERE status = 'DELIVERED'
        GROUP BY promo_code
        ORDER BY COUNT(*) DESC;
    """,

    "Q10 - City-wise Gross GMV": """
        SELECT city, ROUND(SUM(gmv), 2)
        FROM orders_classified
        WHERE status = 'DELIVERED'
        GROUP BY city
        ORDER BY SUM(gmv) DESC;
    """
}

# Execute all SQL queries
for title, query in queries.items():
    print("\n" + title)
    print("-" * 40)

    cursor.execute(query)

    for row in cursor.fetchall():
        print(row)

connection.close()

print("\nSQL analysis completed successfully!")