-- 01_clean.sql : raw -> clean order tables (DuckDB)
CREATE OR REPLACE TABLE raw AS
SELECT * FROM read_csv_auto('data/raw/orders.csv', all_varchar=true);

CREATE OR REPLACE TABLE raw_typed AS
SELECT order_id, customer_id, store_id, rider_id,
  CASE lower(trim(city))
    WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai'
    WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
    WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram'
    WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad' END AS city,
  source_system, status,
  CAST(gmv AS DOUBLE) gmv, CAST(discount AS DOUBLE) discount, CAST(delivery_fee AS DOUBLE) delivery_fee,
  promo_code, CAST(promised_minutes AS INT) promised_minutes,
  TRY_CAST(delivered_minutes AS DOUBLE) delivered_minutes,
  is_test = 'True' AS is_test,
  created_at LIKE '%Z' AS is_utc,
  -- UTC rows carry a trailing Z; everything else is already IST. Normalise to IST.
  CASE WHEN created_at LIKE '%Z'
       THEN CAST(replace(replace(created_at,'T',' '),'Z','') AS TIMESTAMP) + INTERVAL 330 MINUTE
       ELSE CAST(created_at AS TIMESTAMP) END AS ts_ist,
  order_id LIKE '%-R' AS is_refund_row
FROM raw;

-- dedupe on order_id (same order logged by app and legacy_pos; identical after tz fix)
CREATE OR REPLACE TABLE dedup AS
SELECT * EXCLUDE rn FROM (
  SELECT *, row_number() OVER (PARTITION BY order_id ORDER BY (source_system='app') DESC) rn FROM raw_typed
) WHERE rn = 1;

CREATE OR REPLACE TABLE orders_clean AS
SELECT d.*, hour(ts_ist) AS hr,
  hour(ts_ist) < 4 AS is_night,
  ts_ist >= TIMESTAMP '2026-09-28 00:00:00' AS since_launch,
  CASE WHEN hour(ts_ist) < 4 THEN 'night' ELSE 'day' END AS band
FROM dedup d
WHERE NOT is_test AND NOT is_refund_row AND status = 'DELIVERED';

-- refunds linked to original order; time/band/city come from the ORIGINAL order
CREATE OR REPLACE TABLE refunds_clean AS
SELECT replace(r.order_id,'-R','') AS order_id, r.gmv AS refund_gmv
FROM dedup r WHERE r.is_refund_row;
