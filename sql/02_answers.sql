-- 02_answers.sql : base views + 12 questions
CREATE OR REPLACE TABLE rider_cost AS SELECT * FROM read_csv_auto('data/raw/cost_rider_by_hour.csv');
CREATE OR REPLACE TABLE stores AS SELECT * FROM read_csv_auto('data/raw/stores.csv');
CREATE OR REPLACE TABLE refund_by_order AS SELECT order_id, sum(refund_gmv) refund_gmv FROM refunds_clean GROUP BY 1;

CREATE OR REPLACE TABLE fact AS
SELECT o.*, coalesce(r.refund_gmv,0) AS refund_gmv,
  0.22*(o.gmv-o.discount)+o.delivery_fee AS net_rev,
  rc.rider_cost_per_order AS rider_cost, 7.0 AS packaging,
  date_trunc('week', o.ts_ist) AS wk
FROM orders_clean o
LEFT JOIN refund_by_order r USING(order_id)
JOIN rider_cost rc ON rc.hour = o.hr;

-- night store cost pool: night-enabled stores x nights since launch (incl. zero-order nights)
CREATE OR REPLACE TABLE store_cost_city AS
SELECT s.city, count(*) AS night_stores,
  count(*) * (SELECT count(DISTINCT CAST(ts_ist AS DATE)) FROM orders_clean WHERE since_launch) * 2300.0 AS cost
FROM stores s WHERE night_enabled GROUP BY 1;

-- margin table by city x band (since launch)
CREATE OR REPLACE TABLE margin_city_band AS
WITH a AS (
  SELECT city, band, count(*) n, sum(net_rev) net_rev, sum(rider_cost) rider, sum(packaging) pack
  FROM fact WHERE since_launch GROUP BY 1,2)
SELECT a.*, CASE WHEN band='night' THEN sc.cost ELSE 0 END AS store_cost,
  (net_rev - rider - pack - CASE WHEN band='night' THEN sc.cost ELSE 0 END) AS cm_total,
  (net_rev - rider - pack - CASE WHEN band='night' THEN sc.cost ELSE 0 END)/n AS cm_per_order
FROM a LEFT JOIN store_cost_city sc USING(city);
