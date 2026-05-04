-- ══════════════════════════════════════════════════════════════════════════════
--  aggregations.sql
--  Key business intelligence queries powering the Looker Studio dashboard.
--  All queries use standard (non-legacy) BigQuery SQL.
-- ══════════════════════════════════════════════════════════════════════════════

-- ── 1. KPI Scorecards ──────────────────────────────────────────────────────────
--  Total Revenue, Total Units Sold, Number of Transactions, Return Rate
SELECT
  ROUND(SUM(TotalPrice), 2)                             AS total_revenue,
  SUM(Quantity)                                         AS total_units_sold,
  COUNT(*)                                              AS total_transactions,
  ROUND(AVG(Discount) * 100, 2)                         AS avg_discount_pct,
  ROUND(SUM(Returned) / COUNT(*) * 100, 2)              AS overall_return_rate_pct
FROM `sales_data.transactions`;

-- ── 2. Revenue by Month (Line Chart) ──────────────────────────────────────────
SELECT
  DATE_TRUNC(Date, MONTH)                               AS month,
  ROUND(SUM(TotalPrice), 2)                             AS monthly_revenue,
  SUM(Quantity)                                         AS monthly_units_sold,
  COUNT(*)                                              AS monthly_transactions
FROM `sales_data.transactions`
GROUP BY month
ORDER BY month;

-- ── 3. Revenue by Product (Bar Chart) ─────────────────────────────────────────
SELECT
  Product,
  ROUND(SUM(TotalPrice), 2)                             AS total_revenue,
  SUM(Quantity)                                         AS total_units_sold,
  COUNT(*)                                              AS transaction_count,
  ROUND(AVG(UnitPrice), 2)                              AS avg_unit_price
FROM `sales_data.transactions`
GROUP BY Product
ORDER BY total_revenue DESC;

-- ── 4. Revenue by Region (Pie / Donut Chart) ──────────────────────────────────
SELECT
  Region,
  ROUND(SUM(TotalPrice), 2)                             AS total_revenue,
  SUM(Quantity)                                         AS total_units_sold,
  COUNT(*)                                              AS transaction_count,
  ROUND(SUM(TotalPrice) / SUM(SUM(TotalPrice)) OVER () * 100, 2) AS revenue_share_pct
FROM `sales_data.transactions`
GROUP BY Region
ORDER BY total_revenue DESC;

-- ── 5. Revenue by Store Location (Bar Chart) ──────────────────────────────────
SELECT
  StoreLocation,
  ROUND(SUM(TotalPrice), 2)                             AS total_revenue,
  SUM(Quantity)                                         AS total_units_sold,
  COUNT(*)                                              AS transaction_count
FROM `sales_data.transactions`
GROUP BY StoreLocation
ORDER BY total_revenue DESC;

-- ── 6. Revenue by Customer Type ───────────────────────────────────────────────
SELECT
  CustomerType,
  ROUND(SUM(TotalPrice), 2)                             AS total_revenue,
  SUM(Quantity)                                         AS total_units_sold,
  COUNT(*)                                              AS transaction_count,
  ROUND(AVG(Discount) * 100, 2)                         AS avg_discount_pct
FROM `sales_data.transactions`
GROUP BY CustomerType
ORDER BY total_revenue DESC;

-- ── 7. Revenue by Payment Method ──────────────────────────────────────────────
SELECT
  PaymentMethod,
  COUNT(*)                                              AS transaction_count,
  ROUND(SUM(TotalPrice), 2)                             AS total_revenue,
  ROUND(SUM(TotalPrice) / SUM(SUM(TotalPrice)) OVER () * 100, 2) AS revenue_share_pct
FROM `sales_data.transactions`
GROUP BY PaymentMethod
ORDER BY total_revenue DESC;

-- ── 8. Promotion Effectiveness ────────────────────────────────────────────────
SELECT
  IFNULL(Promotion, '(No Promotion)')                   AS promotion,
  COUNT(*)                                              AS transaction_count,
  ROUND(SUM(TotalPrice), 2)                             AS total_revenue,
  ROUND(AVG(Discount) * 100, 2)                         AS avg_discount_pct,
  ROUND(SUM(Returned) / COUNT(*) * 100, 2)              AS return_rate_pct
FROM `sales_data.transactions`
GROUP BY promotion
ORDER BY total_revenue DESC;

-- ── 9. Revenue by Product × Region (Heat-map / Cross-tab) ────────────────────
SELECT
  Product,
  Region,
  ROUND(SUM(TotalPrice), 2)                             AS total_revenue,
  SUM(Quantity)                                         AS total_units_sold
FROM `sales_data.transactions`
GROUP BY Product, Region
ORDER BY Product, Region;

-- ── 10. Monthly Revenue by Product (Stacked Line) ─────────────────────────────
SELECT
  DATE_TRUNC(Date, MONTH)                               AS month,
  Product,
  ROUND(SUM(TotalPrice), 2)                             AS monthly_revenue
FROM `sales_data.transactions`
GROUP BY month, Product
ORDER BY month, Product;

-- ── 11. Return Analysis ───────────────────────────────────────────────────────
SELECT
  Product,
  Region,
  CustomerType,
  SUM(Returned)                                         AS total_returned,
  COUNT(*)                                              AS total_transactions,
  ROUND(SUM(Returned) / COUNT(*) * 100, 2)              AS return_rate_pct,
  ROUND(SUM(CASE WHEN Returned = 1 THEN TotalPrice ELSE 0 END), 2) AS returned_revenue_lost
FROM `sales_data.transactions`
GROUP BY Product, Region, CustomerType
ORDER BY return_rate_pct DESC
LIMIT 20;

-- ── 12. Discount Impact on Revenue ────────────────────────────────────────────
SELECT
  CASE
    WHEN Discount = 0    THEN 'No Discount'
    WHEN Discount = 0.05 THEN '5%'
    WHEN Discount = 0.10 THEN '10%'
    WHEN Discount = 0.15 THEN '15%'
    ELSE 'Other'
  END                                                   AS discount_tier,
  COUNT(*)                                              AS transaction_count,
  ROUND(SUM(TotalPrice), 2)                             AS total_revenue,
  ROUND(AVG(TotalPrice), 2)                             AS avg_transaction_value
FROM `sales_data.transactions`
GROUP BY discount_tier
ORDER BY MIN(Discount);
