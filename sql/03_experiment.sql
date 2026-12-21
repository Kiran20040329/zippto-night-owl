CREATE OR REPLACE TABLE exp AS SELECT * FROM read_csv_auto('data/raw/experiment_assignment.csv');
CREATE OR REPLACE TABLE cust AS SELECT * FROM read_csv_auto('data/raw/customers.csv');
CREATE OR REPLACE TABLE exp_user AS
SELECT e.customer_id, e.experiment_group, c.city, c.signup_date,
  coalesce(n.k,0) AS night_orders, coalesce(n.m,0) AS night_cm
FROM exp e JOIN cust c USING(customer_id)
LEFT JOIN (SELECT customer_id, count(*) k, sum(net_rev-rider_cost-packaging) m FROM fact WHERE since_launch AND is_night GROUP BY 1) n USING(customer_id);
