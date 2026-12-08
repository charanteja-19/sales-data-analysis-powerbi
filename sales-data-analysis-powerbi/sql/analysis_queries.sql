-- SQL analysis queries (SQLite syntax; works with minor changes in MySQL / PostgreSQL / SQL Server)
-- Table: sales

-- name: kpi_summary
SELECT
    ROUND(SUM(sales), 2)                              AS total_sales,
    ROUND(SUM(profit), 2)                             AS total_profit,
    ROUND(SUM(profit) * 100.0 / SUM(sales), 2)        AS profit_margin_pct,
    COUNT(DISTINCT order_id)                          AS total_orders,
    COUNT(DISTINCT customer_id)                       AS total_customers,
    ROUND(SUM(sales) / COUNT(DISTINCT order_id), 2)   AS avg_order_value
FROM sales;

-- name: sales_by_region
SELECT
    region,
    ROUND(SUM(sales), 2)                       AS total_sales,
    ROUND(SUM(profit), 2)                      AS total_profit,
    ROUND(SUM(profit) * 100.0 / SUM(sales), 2) AS profit_margin_pct,
    COUNT(*)                                   AS orders
FROM sales
GROUP BY region
ORDER BY total_sales DESC;

-- name: sales_by_category
SELECT
    category,
    ROUND(SUM(sales), 2)                       AS total_sales,
    ROUND(SUM(profit), 2)                      AS total_profit,
    ROUND(SUM(profit) * 100.0 / SUM(sales), 2) AS profit_margin_pct
FROM sales
GROUP BY category
ORDER BY total_sales DESC;

-- name: top_10_products
SELECT
    product,
    category,
    SUM(quantity)          AS units_sold,
    ROUND(SUM(sales), 2)   AS total_sales,
    ROUND(SUM(profit), 2)  AS total_profit
FROM sales
GROUP BY product, category
ORDER BY total_sales DESC
LIMIT 10;

-- name: monthly_sales_trend
SELECT
    year_month,
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit
FROM sales
GROUP BY year_month
ORDER BY year_month;

-- name: yearly_growth
WITH yearly AS (
    SELECT year, SUM(sales) AS total_sales
    FROM sales
    GROUP BY year
)
SELECT
    year,
    ROUND(total_sales, 2) AS total_sales,
    ROUND(
        (total_sales - LAG(total_sales) OVER (ORDER BY year)) * 100.0
        / LAG(total_sales) OVER (ORDER BY year), 2
    ) AS yoy_growth_pct
FROM yearly
ORDER BY year;

-- name: top_10_customers
SELECT
    customer_id,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(sales), 2)     AS total_spent,
    ROUND(SUM(profit), 2)    AS total_profit
FROM sales
GROUP BY customer_id
ORDER BY total_spent DESC
LIMIT 10;

-- name: segment_performance
SELECT
    segment,
    COUNT(DISTINCT customer_id) AS customers,
    ROUND(SUM(sales), 2)        AS total_sales,
    ROUND(AVG(sales), 2)        AS avg_order_value,
    ROUND(SUM(profit), 2)       AS total_profit
FROM sales
GROUP BY segment
ORDER BY total_sales DESC;

-- name: discount_impact
SELECT
    discount,
    COUNT(*)                                   AS orders,
    ROUND(SUM(sales), 2)                       AS total_sales,
    ROUND(SUM(profit) * 100.0 / SUM(sales), 2) AS profit_margin_pct
FROM sales
GROUP BY discount
ORDER BY discount;

-- name: loss_making_products
SELECT
    product,
    COUNT(*)              AS loss_orders,
    ROUND(SUM(profit), 2) AS total_loss
FROM sales
WHERE profit < 0
GROUP BY product
ORDER BY total_loss ASC;

-- name: top_city_per_region
SELECT region, city, total_sales FROM (
    SELECT
        region,
        city,
        ROUND(SUM(sales), 2) AS total_sales,
        RANK() OVER (PARTITION BY region ORDER BY SUM(sales) DESC) AS rnk
    FROM sales
    GROUP BY region, city
)
WHERE rnk = 1
ORDER BY total_sales DESC;
