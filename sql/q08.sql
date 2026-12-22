-- Q8: night repeat rate: % of night customers (since launch) with 2+ night orders
WITH n AS (SELECT customer_id, count(*) k FROM fact WHERE since_launch AND is_night GROUP BY 1)
SELECT count(*) AS night_customers, sum((k>=2)::int) AS repeaters,
       round(100.0*avg((k>=2)::int),2) AS repeat_rate_pct
FROM n;
