-- Q12: night orders per assigned user since launch, and % lift
WITH g AS (SELECT experiment_group, count(*) users, sum(night_orders) night_orders,
                  sum(night_orders)*1.0/count(*) per_user FROM exp_user GROUP BY 1)
SELECT experiment_group, users, night_orders, round(per_user,4) AS orders_per_user,
  round(100.0*(per_user/(SELECT per_user FROM g WHERE experiment_group='control')-1),2) AS lift_pct_vs_control
FROM g ORDER BY experiment_group;
