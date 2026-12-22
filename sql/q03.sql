-- Q3: share of orders since launch that are night orders (%)
SELECT round(100.0*avg(is_night::int),2) AS night_share_pct,
       sum(is_night::int) AS night_orders, count(*) AS total_orders
FROM fact WHERE since_launch;
