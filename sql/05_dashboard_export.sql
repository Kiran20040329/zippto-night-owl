-- 05_dashboard_export.sql : compact order-level table for the dashboard (orders since launch, cleaned + delivered)
-- Night store cost is allocated city x week: night-enabled stores x 7 nights x Rs 2,300, spread over that city-week's night orders.
-- Totals per city over the 8 weeks equal the pool used in q06/q07 (store-nights with no orders are still paid for).
COPY (
  WITH base AS (
    SELECT f.order_id, f.customer_id, f.city, f.store_id, f.hr AS hour, f.is_night, f.band,
      CASE WHEN f.hr < 4 THEN 'Night (00-04)' WHEN f.hr < 6 THEN 'Early (04-06)'
           WHEN f.hr < 22 THEN 'Day (06-22)' ELSE 'Late (22-24)' END AS hour_band,
      CAST(f.ts_ist AS DATE) AS order_date,
      date_diff('day', DATE '2026-09-28', CAST(f.ts_ist AS DATE)) // 7 + 1 AS week,
      e.experiment_group, f.gmv, f.discount, f.delivery_fee, f.net_rev, f.rider_cost, CAST(f.packaging AS DOUBLE) AS packaging,
      f.refund_gmv, (f.delivered_minutes <= f.promised_minutes) AS on_time
    FROM fact f JOIN exp e USING(customer_id)
    WHERE f.since_launch),
  cw AS (SELECT b.city, b.week, count(*) AS night_orders, max(sc.night_stores) * 7 * 2300.0 AS cost
         FROM base b JOIN store_cost_city sc USING(city) WHERE b.is_night GROUP BY 1,2)
  SELECT b.*, CASE WHEN b.is_night THEN cw.cost / cw.night_orders ELSE 0 END AS store_cost
  FROM base b LEFT JOIN cw USING(city, week)
) TO 'data/clean/dashboard_orders.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);

COPY (SELECT city, experiment_group, count(*) AS users FROM exp_user GROUP BY 1,2 ORDER BY 1,2)
TO 'data/clean/dashboard_exp_users.csv' (HEADER, DELIMITER ',');
