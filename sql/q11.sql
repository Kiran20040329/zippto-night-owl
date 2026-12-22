-- Q11: raw rows with UTC timestamps (trailing Z)
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';
