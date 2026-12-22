-- Q5: on-time % (delivered_minutes <= promised_minutes), since launch
SELECT band, round(100.0*avg((delivered_minutes<=promised_minutes)::int),2) AS on_time_pct
FROM fact WHERE since_launch GROUP BY band ORDER BY band DESC;
