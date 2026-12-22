-- Q9: refund rate (refunded GMV as % of GMV), since launch
SELECT band, round(100.0*-sum(refund_gmv)/sum(gmv),2) AS refund_rate_pct
FROM fact WHERE since_launch GROUP BY band ORDER BY band DESC;
