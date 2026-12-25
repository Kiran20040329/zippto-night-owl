-- 04_unit_economics.sql : M2 contribution-margin build by city x hour (orders since launch)
-- Net revenue  = 22% x (GMV - discount) + delivery fee          (cost_sheet.json)
-- Margin       = net revenue - rider (by hour) - packaging (Rs 7) - night store cost
-- Night store cost = night-enabled stores x nights since launch x Rs 2,300, INCLUDING store-nights
--                    with no orders, spread over that city's night orders (by hour of order).
CREATE OR REPLACE TABLE m2_hour AS
WITH h AS (
  SELECT city, hr,
    count(*) AS orders,
    sum(gmv) AS gmv,
    sum(discount) AS discount,
    sum(0.78*(gmv-discount)) AS goods_cost,          -- the 78% of (GMV - discount) that is not Zippto's margin
    sum(delivery_fee) AS delivery_fee,
    sum(net_rev) AS net_rev,
    sum(rider_cost) AS rider,
    sum(packaging) AS packaging,
    sum(0.22*refund_gmv) AS refund_margin_loss       -- negative number: margin given back on refunded GMV
  FROM fact WHERE since_launch GROUP BY 1,2),
n AS (SELECT city, sum(orders) AS city_night_orders FROM h WHERE hr < 4 GROUP BY 1)
SELECT h.*,
  CASE WHEN h.hr < 4 THEN sc.cost * h.orders / n.city_night_orders ELSE 0 END AS store_cost,
  CASE WHEN h.hr < 4 THEN 'Night (00-04)' WHEN h.hr < 6 THEN 'Early (04-06)'
       WHEN h.hr < 22 THEN 'Day (06-22)' ELSE 'Late (22-24)' END AS hour_band,
  CASE WHEN h.hr < 4 THEN 'night' ELSE 'day' END AS band
FROM h LEFT JOIN n USING(city) LEFT JOIN store_cost_city sc USING(city);
