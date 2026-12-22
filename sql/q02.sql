-- Q2: net GMV (GMV minus refunds) by city since launch, ranked
SELECT rank() OVER (ORDER BY sum(gmv)+sum(refund_gmv) DESC) AS rnk, city,
       round(sum(gmv)+sum(refund_gmv),2) AS net_gmv
FROM fact WHERE since_launch GROUP BY city ORDER BY rnk;
