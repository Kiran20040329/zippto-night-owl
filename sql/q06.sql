-- Q6: contribution margin per order, night vs day, since launch
-- net revenue = 22% of (GMV - discount) + delivery fee; minus rider, packaging, night store cost
SELECT band, sum(n) AS orders,
  round(sum(net_rev)/sum(n),2) AS net_rev_per_order,
  round(sum(rider)/sum(n),2) AS rider_per_order,
  round(sum(pack)/sum(n),2) AS packaging_per_order,
  round(sum(store_cost)/sum(n),2) AS store_cost_per_order,
  round(sum(cm_total)/sum(n),2) AS cm_per_order
FROM margin_city_band GROUP BY band ORDER BY band DESC;
