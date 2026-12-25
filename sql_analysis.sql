-- =====================================================
-- ZIPTTO NIGHT OWL PROJECT
-- SQL ANALYSIS
-- =====================================================

-- Q1: Total delivered orders

SELECT
    COUNT(*) AS total_delivered_orders
FROM orders_classified
WHERE status = 'DELIVERED';


-- Q2: Day vs Night delivered orders

SELECT
    CASE
        WHEN order_hour BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END AS time_period,
    COUNT(*) AS total_orders
FROM orders_classified
WHERE status = 'DELIVERED'
GROUP BY
    CASE
        WHEN order_hour BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END;


-- Q3: City-wise delivered orders

SELECT
    city,
    COUNT(*) AS delivered_orders
FROM orders_classified
WHERE status = 'DELIVERED'
GROUP BY city
ORDER BY delivered_orders DESC;


-- Q4: Day vs Night Average Order Value

SELECT
    CASE
        WHEN order_hour BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END AS time_period,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM orders_classified
WHERE status = 'DELIVERED'
GROUP BY
    CASE
        WHEN order_hour BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END;


-- Q5: City-wise Day vs Night order performance

SELECT
    city,
    CASE
        WHEN order_hour BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END AS time_period,
    COUNT(*) AS total_orders,
    ROUND(AVG(gmv), 2) AS average_gmv
FROM orders_classified
WHERE status = 'DELIVERED'
GROUP BY
    city,
    CASE
        WHEN order_hour BETWEEN 0 AND 3 THEN 'Night'
        ELSE 'Day'
    END
ORDER BY city, time_period;


-- Q6: Hour-wise delivered orders

SELECT
    order_hour,
    COUNT(*) AS total_orders
FROM orders_classified
WHERE status = 'DELIVERED'
GROUP BY order_hour
ORDER BY order_hour;


-- Q7: City-wise refund and cancellation counts

SELECT
    city,
    status,
    COUNT(*) AS total_orders
FROM orders_all_cleaned
WHERE status IN ('REFUNDED', 'CANCELLED')
GROUP BY city, status
ORDER BY city, status;


-- Q8: Average delivery time by city

SELECT
    city,
    ROUND(AVG(delivered_minutes), 2) AS avg_delivery_minutes
FROM orders_classified
WHERE status = 'DELIVERED'
  AND delivered_minutes IS NOT NULL
GROUP BY city
ORDER BY avg_delivery_minutes;


-- Q9: Promotion-wise delivered orders

SELECT
    promo_code,
    COUNT(*) AS total_orders,
    ROUND(AVG(gmv), 2) AS average_gmv
FROM orders_classified
WHERE status = 'DELIVERED'
GROUP BY promo_code
ORDER BY total_orders DESC;


-- Q10: City-wise gross merchandise value

SELECT
    city,
    ROUND(SUM(gmv), 2) AS total_gmv
FROM orders_classified
WHERE status = 'DELIVERED'
GROUP BY city
ORDER BY total_gmv DESC;