-- Q4: average order value (GMV), night vs day, since launch
SELECT band, round(avg(gmv),2) AS aov, count(*) AS orders
FROM fact WHERE since_launch GROUP BY band ORDER BY band DESC;
