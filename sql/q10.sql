-- Q10: duplicate order rows removed (same order_id logged twice)
SELECT count(*)-count(DISTINCT order_id) AS duplicate_rows_removed FROM raw;
