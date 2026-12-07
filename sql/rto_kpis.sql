-- KPI queries for COD RTO analysis (SQLite dialect).
-- Table: orders (loaded from data/orders_synthetic.csv by analysis/rto_analysis.py)
-- Each query is separated by a "-- name: <query_name>" marker and is executed by the analysis script.

-- name: kpi_overall
SELECT
  COUNT(*)                                                         AS shipped_orders,
  ROUND(100.0 * SUM(final_status = 'RTO') / COUNT(*), 2)           AS blended_rto_pct,
  ROUND(100.0 * SUM(payment_mode = 'COD') / COUNT(*), 2)           AS cod_share_pct,
  ROUND(100.0 * SUM(CASE WHEN payment_mode='COD' AND final_status='RTO' THEN 1 ELSE 0 END)
        / SUM(payment_mode = 'COD'), 2)                            AS cod_rto_pct,
  ROUND(100.0 * SUM(CASE WHEN payment_mode='Prepaid' AND final_status='RTO' THEN 1 ELSE 0 END)
        / SUM(payment_mode = 'Prepaid'), 2)                        AS prepaid_rto_pct,
  ROUND(100.0 * SUM(delivery_attempts = 1 AND final_status='Delivered') / COUNT(*), 2) AS first_attempt_delivery_pct,
  ROUND(SUM(CASE WHEN final_status='RTO' THEN order_value_inr ELSE 0 END) / 1e5, 2)  AS gmv_returned_lakh_inr
FROM orders;

-- name: rto_by_tier_payment
SELECT city_tier, payment_mode, COUNT(*) AS orders,
       ROUND(100.0 * SUM(final_status = 'RTO') / COUNT(*), 2) AS rto_pct
FROM orders
GROUP BY city_tier, payment_mode
ORDER BY CASE city_tier WHEN 'Metro' THEN 1 WHEN 'Tier 1' THEN 2 WHEN 'Tier 2' THEN 3 ELSE 4 END, payment_mode;

-- name: monthly_trend
SELECT substr(order_date, 1, 7) AS month, COUNT(*) AS orders,
       ROUND(100.0 * SUM(payment_mode='COD') / COUNT(*), 2) AS cod_share_pct,
       ROUND(100.0 * SUM(final_status='RTO') / COUNT(*), 2) AS blended_rto_pct,
       ROUND(100.0 * SUM(CASE WHEN payment_mode='COD' AND final_status='RTO' THEN 1 ELSE 0 END)
             / SUM(payment_mode='COD'), 2) AS cod_rto_pct
FROM orders GROUP BY month ORDER BY month;

-- name: ndr_reason_pareto
SELECT ndr_reason, COUNT(*) AS rto_orders,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM orders WHERE final_status='RTO'), 2) AS share_pct
FROM orders WHERE final_status = 'RTO'
GROUP BY ndr_reason ORDER BY rto_orders DESC;

-- name: rto_by_address_quality
SELECT CASE WHEN address_quality_score < 40 THEN '1. <40 (poor)'
            WHEN address_quality_score < 60 THEN '2. 40-59'
            WHEN address_quality_score < 80 THEN '3. 60-79'
            ELSE '4. 80+ (structured)' END AS address_band,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(final_status='RTO') / COUNT(*), 2) AS rto_pct
FROM orders WHERE payment_mode = 'COD'
GROUP BY address_band ORDER BY address_band;

-- name: rto_by_first_attempt_delay
SELECT CASE WHEN days_to_first_attempt <= 2 THEN '1-2 days'
            WHEN days_to_first_attempt <= 4 THEN '3-4 days'
            ELSE '5+ days' END AS first_attempt_bucket,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(final_status='RTO') / COUNT(*), 2) AS rto_pct
FROM orders WHERE payment_mode = 'COD'
GROUP BY first_attempt_bucket ORDER BY first_attempt_bucket;

-- name: rto_by_courier
SELECT courier, COUNT(*) AS orders,
       ROUND(AVG(days_to_first_attempt), 2) AS avg_days_to_first_attempt,
       ROUND(100.0 * SUM(final_status='RTO') / COUNT(*), 2) AS rto_pct
FROM orders WHERE payment_mode='COD' GROUP BY courier ORDER BY rto_pct DESC;

-- name: repeat_rto_customers
SELECT CASE WHEN customer_prior_orders = 0 THEN 'First-time buyer'
            WHEN customer_prior_rto = 0 THEN 'Repeat, no prior RTO'
            ELSE 'Repeat, has prior RTO' END AS customer_segment,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(final_status='RTO') / COUNT(*), 2) AS rto_pct
FROM orders WHERE payment_mode='COD' GROUP BY customer_segment ORDER BY rto_pct DESC;

-- name: rto_by_category
SELECT category, COUNT(*) AS orders,
       ROUND(100.0 * SUM(final_status='RTO') / COUNT(*), 2) AS rto_pct
FROM orders WHERE payment_mode='COD' GROUP BY category ORDER BY rto_pct DESC;
