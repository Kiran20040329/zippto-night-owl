### q01.sql

|   delivered_orders |
|-------------------:|
|             316981 |

### q02.sql

|   rnk | city      |     net_gmv |
|------:|:----------|------------:|
|     1 | Bengaluru | 3.21238e+07 |
|     2 | Mumbai    | 2.9164e+07  |
|     3 | Gurugram  | 1.70174e+07 |
|     4 | Hyderabad | 1.68159e+07 |

### q03.sql

|   night_share_pct |   night_orders |   total_orders |
|------------------:|---------------:|---------------:|
|             16.89 |          29343 |         173726 |

### q04.sql

| band   |    aov |   orders |
|:-------|-------:|---------:|
| night  | 475.08 |    29343 |
| day    | 575.3  |   144383 |

### q05.sql

| band   |   on_time_pct |
|:-------|--------------:|
| night  |         80.31 |
| day    |         66.58 |

### q06.sql

| band   |   orders |   net_rev_per_order |   rider_per_order |   packaging_per_order |   store_cost_per_order |   cm_per_order |
|:-------|---------:|--------------------:|------------------:|----------------------:|-----------------------:|---------------:|
| night  |    29343 |              113.71 |             58    |                     7 |                  70.23 |         -21.52 |
| day    |   144383 |              138.99 |             34.81 |                     7 |                   0    |          97.17 |

### q07.sql

| city      |   night_orders |   cm_per_night_order |
|:----------|---------------:|---------------------:|
| Hyderabad |           5061 |               -52.14 |
| Gurugram  |           5239 |               -50.65 |
| Mumbai    |           8973 |                -9.41 |
| Bengaluru |          10070 |                -1.77 |

### q08.sql

|   night_customers |   repeaters |   repeat_rate_pct |
|------------------:|------------:|------------------:|
|              8968 |        7687 |             85.72 |

### q09.sql

| band   |   refund_rate_pct |
|:-------|------------------:|
| night  |              2.72 |
| day    |              1.81 |

### q10.sql

|   duplicate_rows_removed |
|-------------------------:|
|                     3702 |

### q11.sql

|   utc_rows |
|-----------:|
|     102224 |

### q12.sql

| experiment_group   |   users |   night_orders |   orders_per_user |   lift_pct_vs_control |
|:-------------------|--------:|---------------:|------------------:|----------------------:|
| control            |   20902 |          13589 |            0.6501 |                  0    |
| free_delivery      |   21098 |          15754 |            0.7467 |                 14.85 |
