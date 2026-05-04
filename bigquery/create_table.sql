-- ══════════════════════════════════════════════════════════════════════════════
--  create_table.sql
--  Creates the BigQuery dataset and transactions table.
--  Run this in the BigQuery console or via: bq query --use_legacy_sql=false
-- ══════════════════════════════════════════════════════════════════════════════

-- Step 1: Create the dataset (skip if it already exists)
CREATE SCHEMA IF NOT EXISTS `sales_data`
OPTIONS (
  description = 'Business Intelligence Dashboard — Sales Data',
  location    = 'US'
);

-- Step 2: Create the transactions table
CREATE OR REPLACE TABLE `sales_data.transactions` (
  Date          DATE    NOT NULL OPTIONS (description = 'Transaction date'),
  Region        STRING  NOT NULL OPTIONS (description = 'Sales region: North, South, East, West, Central'),
  Product       STRING  NOT NULL OPTIONS (description = 'Product name'),
  Quantity      INT64   NOT NULL OPTIONS (description = 'Units sold'),
  UnitPrice     FLOAT64 NOT NULL OPTIONS (description = 'Price per unit before discount (USD)'),
  StoreLocation STRING  NOT NULL OPTIONS (description = 'Store identifier'),
  CustomerType  STRING  NOT NULL OPTIONS (description = 'Retail or Wholesale'),
  Discount      FLOAT64 NOT NULL OPTIONS (description = 'Discount rate (0.00 – 0.15)'),
  TotalPrice    FLOAT64 NOT NULL OPTIONS (description = 'Quantity × UnitPrice × (1 − Discount)'),
  PaymentMethod STRING  NOT NULL OPTIONS (description = 'Cash, Credit Card, Debit Card, Online, Gift Card'),
  Promotion     STRING           OPTIONS (description = 'Promo code: FREESHIP, SAVE10, WINTER15, or NULL'),
  Returned      INT64   NOT NULL OPTIONS (description = '0 = not returned, 1 = returned')
)
OPTIONS (
  description  = 'Raw sales transactions loaded from CSV',
  require_partition_filter = FALSE
);
