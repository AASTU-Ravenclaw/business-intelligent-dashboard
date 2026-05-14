# Looker Studio Dashboard — Build Guide

> **Audience:** You (the student). Follow these steps exactly in order to
> replicate the dashboard that matches the BigQuery data loaded in the
> previous step.

---

## Pre-flight checklist

Before opening Looker Studio make sure:

- [ ] `load_data.sh` has run successfully (1 500 + rows in `sales_data.transactions`)
- [ ] You are signed in to Google with the **same account** that owns the GCP project
- [ ] BigQuery API is enabled for your project

---

## Part 1 — Create a new report

1. Open **[https://lookerstudio.google.com](https://lookerstudio.google.com)** and sign in.
2. Click the **"+ Create"** button (top-left).
3. Select **"Report"**.
4. The *"Add data to report"* panel opens — continue to Part 2 before clicking Blank.

---

## Part 2 — Connect BigQuery as data source

1. In the *"Add data to report"* panel, click the **BigQuery** connector card.
2. Click **"Authorize"** if prompted, then allow Looker Studio to access your data.
3. Under **"My Projects"**, select your GCP project (e.g. `my-bi-project`).
4. Under **"Dataset"**, select **`sales_data`**.
5. Under **"Table"**, select **`transactions`**.
6. Click **"Add"** → confirm with **"Add to Report"**.

> Looker Studio will import the schema automatically. You should see all 12
> columns (`Date`, `Region`, `Product`, …) in the right-hand *Data* panel.

---

## Part 3 — Set up date field

1. In the *Data* panel (right side), find the **`Date`** field.
2. Click the **type icon** beside it — confirm it shows **"Date (YYYYMMDD)"**.
   If it shows Text, click the icon → change to **Date**.
3. This enables Looker Studio's native date range controls.

---

## Part 4 — Build the scorecards

Repeat the following steps for each of the 3 scorecards:

**How to add a scorecard:**
1. Click **Insert → Scorecard** in the top menu bar.
2. Draw a small rectangle on the canvas.
3. In the right-hand *Setup* panel:
   - **Data source**: `transactions`
   - **Metric**: set as described per scorecard below

### Scorecard 1 — Total Revenue

| Setting | Value |
|---------|-------|
| Metric  | `TotalPrice` |
| Aggregation | `SUM` |
| Metric label (rename in Style tab) | `Total Revenue` |
| Number format | Currency → USD, 2 decimal places |

### Scorecard 2 — Total Units Sold

| Setting | Value |
|---------|-------|
| Metric  | `Quantity` |
| Aggregation | `SUM` |
| Metric label | `Total Units Sold` |
| Number format | Number, no decimals |

### Scorecard 3 — Number of Transactions

| Setting | Value |
|---------|-------|
| Metric  | `Date` *(or any field)* |
| Aggregation | `COUNT` |
| Metric label | `Transactions` |
| Number format | Number, no decimals |

---

## Part 5 — Line chart: Revenue Over Time

1. Click **Insert → Time series chart**.
2. Draw on canvas.
3. In the *Setup* panel:

| Setting | Value |
|---------|-------|
| Data source | `transactions` |
| Date dimension | `Date` |
| Date granularity | **Month** |
| Metric | `TotalPrice` → Aggregation: `SUM` |
| Metric label | `Monthly Revenue` |

4. *(Optional)* In the *Style* panel → enable **Smooth** lines, set line color to your accent colour.

---

## Part 6 — Bar chart: Revenue by Product

1. Click **Insert → Bar chart**.
2. In the *Setup* panel:

| Setting | Value |
|---------|-------|
| Dimension | `Product` |
| Metric | `TotalPrice` → `SUM` |
| Sort | `TotalPrice` DESC |
| Bar colour | Auto (or brand colour) |

3. Rename the chart title to **"Revenue by Product"**.

---

## Part 7 — Pie / Donut chart: Sales by Region

1. Click **Insert → Pie chart**.
2. In the *Setup* panel:

| Setting | Value |
|---------|-------|
| Dimension | `Region` |
| Metric | `TotalPrice` → `SUM` |
| Sort | `TotalPrice` DESC |
| Slice limit | 5 (covers all 5 regions) |

3. In the *Style* panel → enable **Donut** toggle (optional, looks cleaner).
4. Rename chart title to **"Revenue by Region"**.

---

## Part 8 — Table: Top Products by Revenue

1. Click **Insert → Table**.
2. In the *Setup* panel:

| Setting | Value |
|---------|-------|
| Dimension | `Product` |
| Metric 1 | `TotalPrice` → `SUM` → label: `Total Revenue` |
| Metric 2 | `Quantity` → `SUM` → label: `Units Sold` |
| Metric 3 | `Date` → `COUNT` → label: `Transactions` |
| Rows per page | 10 |
| Sort | `Total Revenue` DESC |

3. In the *Style* panel → enable **Row numbers**, enable **Heatmap** on the Total Revenue column.
4. Rename chart title to **"Product Performance Summary"**.

---

## Part 9 — Additional chart: Revenue by Store Location (Bar)

1. Click **Insert → Bar chart** (horizontal).
2. Setup:

| Setting | Value |
|---------|-------|
| Dimension | `StoreLocation` |
| Metric | `TotalPrice` → `SUM` |
| Sort | `TotalPrice` DESC |
| Orientation | Horizontal bar |

3. Title: **"Revenue by Store Location"**.

---

## Part 10 — Additional chart: Payment Method breakdown (Pie)

1. Click **Insert → Pie chart**.
2. Setup:

| Setting | Value |
|---------|-------|
| Dimension | `PaymentMethod` |
| Metric | `TotalPrice` → `SUM` |
| Slice limit | 5 |

3. Title: **"Revenue by Payment Method"**.

---

## Part 11 — Add filter controls

### Date Range Filter

1. Click **Insert → Date range control**.
2. Place it at the top of the dashboard.
3. It applies to **all charts** by default (Looker Studio links controls to the same data source automatically).

### Region Dropdown Filter

1. Click **Insert → Drop-down list**.
2. In *Setup*:
   - **Control field**: `Region`
   - **Metric**: *(leave default)*
3. Label: **"Filter by Region"**.

### Product Dropdown Filter

1. Click **Insert → Drop-down list**.
2. In *Setup*:
   - **Control field**: `Product`
3. Label: **"Filter by Product"**.

### Customer Type Dropdown Filter

1. Click **Insert → Drop-down list**.
2. In *Setup*:
   - **Control field**: `CustomerType`
3. Label: **"Filter by Customer Type"**.

> **Tip:** Select all filter controls → right-click → **"Make report-level"**
> so they apply to every page of the report.

---

## Part 12 — Polish the layout

1. Add a **Text box** at the very top: title e.g. `🛒 Sales Intelligence Dashboard`.
2. Set background colour to a dark navy or brand colour for the header.
3. Group related charts with **Arrange → Group** for easy movement.
4. Click **View** (top right) to preview the finished report.

---

## Part 13 — Share the dashboard

1. Click the **Share** button (top right, blue).
2. Under **"Manage access"**, choose one of:
   - **"Anyone with the link can view"** ← easiest for course submission
   - Add your professor/TA's email directly
3. Copy the shareable URL.
4. Paste the URL into your course submission form / README.

---

## Appendix — Field reference

| Column | BigQuery type | Recommended use in Looker Studio |
|--------|---------------|----------------------------------|
| `Date` | DATE | Time series dimension |
| `Region` | STRING | Pie/bar dimension, filter |
| `Product` | STRING | Bar dimension, filter |
| `Quantity` | INTEGER | SUM metric |
| `UnitPrice` | FLOAT | AVG metric |
| `StoreLocation` | STRING | Bar/table dimension |
| `CustomerType` | STRING | Filter, breakdown |
| `Discount` | FLOAT | AVG metric |
| `TotalPrice` | FLOAT | **Primary revenue metric** (SUM) |
| `PaymentMethod` | STRING | Pie dimension |
| `Promotion` | STRING | Filter, breakdown |
| `Returned` | INTEGER | SUM (total returns), calculated return rate |
