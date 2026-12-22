-- Q7: city with the most negative contribution margin per night order
SELECT city, n AS night_orders, round(cm_per_order,2) AS cm_per_night_order
FROM margin_city_band WHERE band='night' ORDER BY cm_per_order ASC;
