-- ══════════════════════════════════════════════════════════════════════════════
--  validate_data.sql
--  Run these queries after loading data to verify integrity.
--  All queries use standard (non-legacy) BigQuery SQL.
-- ══════════════════════════════════════════════════════════════════════════════

-- ── 1. Total row count ─────────────────────────────────────────────────────────
SELECT COUNT(*) AS total_rows
FROM `sales_data.transactions`;

-- ── 2. Check for NULL values in every column ───────────────────────────────────
SELECT
  COUNTIF(Date          IS NULL) AS null_date,
  COUNTIF(Region        IS NULL) AS null_region,
  COUNTIF(Product       IS NULL) AS null_product,
  COUNTIF(Quantity      IS NULL) AS null_quantity,
  COUNTIF(UnitPrice     IS NULL) AS null_unit_price,
  COUNTIF(StoreLocation IS NULL) AS null_store_location,
  COUNTIF(CustomerType  IS NULL) AS null_customer_type,
  COUNTIF(Discount      IS NULL) AS null_discount,
  COUNTIF(TotalPrice    IS NULL) AS null_total_price,
  COUNTIF(PaymentMethod IS NULL) AS null_payment_method,
  COUNTIF(Returned      IS NULL) AS null_returned
FROM `sales_data.transactions`;

-- ── 3. Date range — confirm we have at least 12 months of data ─────────────────
SELECT
  MIN(Date) AS earliest_date,
  MAX(Date) AS latest_date,
  DATE_DIFF(MAX(Date), MIN(Date), MONTH) AS months_covered
FROM `sales_data.transactions`;

-- ── 4. Distinct values per categorical column ──────────────────────────────────
SELECT 'Region'        AS column_name, COUNT(DISTINCT Region)        AS distinct_values FROM `sales_data.transactions`
UNION ALL
SELECT 'Product',                       COUNT(DISTINCT Product)                          FROM `sales_data.transactions`
UNION ALL
SELECT 'StoreLocation',                 COUNT(DISTINCT StoreLocation)                    FROM `sales_data.transactions`
UNION ALL
SELECT 'CustomerType',                  COUNT(DISTINCT CustomerType)                     FROM `sales_data.transactions`
UNION ALL
SELECT 'PaymentMethod',                 COUNT(DISTINCT PaymentMethod)                    FROM `sales_data.transactions`
UNION ALL
SELECT 'Promotion',                     COUNT(DISTINCT Promotion)                        FROM `sales_data.transactions`;

-- ── 5. Sanity-check: TotalPrice should ≈ Quantity × UnitPrice × (1 − Discount) ─
SELECT
  COUNT(*) AS mismatched_rows
FROM `sales_data.transactions`
WHERE ABS(TotalPrice - (Quantity * UnitPrice * (1.0 - Discount))) > 0.05;

-- ── 6. Outlier check — negative or zero values ─────────────────────────────────
SELECT
  COUNTIF(Quantity  <= 0) AS invalid_quantity,
  COUNTIF(UnitPrice <= 0) AS invalid_unit_price,
  COUNTIF(TotalPrice < 0) AS negative_total_price,
  COUNTIF(Discount   < 0 OR Discount > 1) AS invalid_discount
FROM `sales_data.transactions`;

-- ── 7. Return rate by product ──────────────────────────────────────────────────
SELECT
  Product,
  COUNT(*)                                          AS total_transactions,
  SUM(Returned)                                     AS total_returned,
  ROUND(SUM(Returned) / COUNT(*) * 100, 2)          AS return_rate_pct
FROM `sales_data.transactions`
GROUP BY Product
ORDER BY return_rate_pct DESC;

-- ── 8. Row distribution by region ─────────────────────────────────────────────
SELECT
  Region,
  COUNT(*) AS row_count
FROM `sales_data.transactions`
GROUP BY Region
ORDER BY row_count DESC;
