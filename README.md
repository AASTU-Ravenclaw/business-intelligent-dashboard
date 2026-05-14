# 📊 Business Intelligence Dashboard

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![BigQuery](https://img.shields.io/badge/Google_BigQuery-4285F4?logo=googlebigquery&logoColor=white)
![Looker Studio](https://img.shields.io/badge/Looker_Studio-EA4335?logo=googleanalytics&logoColor=white)
![Google Sheets](https://img.shields.io/badge/Google_Sheets-34A853?logo=googlesheets&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

An end-to-end Business Intelligence pipeline built for a university course. Raw sales transaction data flows from a CSV (importable to Google Sheets) → Google BigQuery → a Looker Studio interactive dashboard, with the entire project version-controlled on GitHub.

---

## 🗂 Repository Structure

```
bi-dashboard-project/
├── README.md                          
├── .gitignore
├── data/
│   ├── clean_data.py                  ← Python script: cleans and validates data
│   ├── fetch_google_sheet.py          ← Python script: fetches data from Google Sheets
│   └── sales_data.csv                 ← Downloaded dataset
├── bigquery/
│   ├── schema.json                    ← BigQuery table schema (used by load_data.sh)
│   ├── create_table.sql               ← DDL: creates the dataset + transactions table
│   ├── validate_data.sql              ← Integrity checks (nulls, row count, outliers)
│   ├── aggregations.sql               ← 12 business queries powering the dashboard
│   └── load_data.py                   ← Python script: loads CSV → BigQuery via API
├── looker_studio/
│   └── dashboard_setup_guide.md       ← Step-by-step UI guide to build the dashboard
└── config/
    └── config_template.env            ← Environment variable template (copy → .env)
```

---

## 🧰 Prerequisites

| Requirement | Details |
|-------------|---------|
| **Google Account** | Any Gmail / Google Workspace account |
| **GCP Project** | Free tier is sufficient; billing must be enabled (no charge under free limits) |
| **BigQuery API** | Must be enabled in your GCP project |
| **gcloud / bq CLI** | Installed and authenticated (see Step 3) |
| **Python 3.8+** | Standard library only — no third-party packages required |
| **Git** | To clone this repo and push to GitHub |

---

## 🚀 Setup Instructions

### Step 1 — Clone the repository

```bash
git clone https://github.com/AASTU-Ravenclaw/business-intelligent-dashboard.git
cd bi-dashboard-project
```

### Step 2 — Create your `.env` file

```bash
cp config/config_template.env .env
```

Open `.env` in any text editor and fill in:

```env
GCP_PROJECT_ID=your-actual-project-id
BQ_DATASET=sales_data
BQ_TABLE=transactions
BQ_LOCATION=US
GOOGLE_APPLICATION_CREDENTIALS=/absolute/path/to/your-service-account-key.json
DATA_FILE=data/sales_data.csv
GOOGLE_SHEET_URL=https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/export?format=csv&gid=YOUR_GID
```

### Step 3 — Set up Google Cloud (first time only)

Follow the numbered guide in **[📋 GCP Setup Guide](#-gcp-setup-guide)** below.

### Step 4 — Run the ETL Pipeline

To download the latest sales data directly from your public Google Sheet, clean it, and load it into BigQuery, simply run:

```bash
python3 main.py
```

### Step 5 — Create the BigQuery table

In the BigQuery console ([console.cloud.google.com/bigquery](https://console.cloud.google.com/bigquery)):

1. Click **"+ Create dataset"** → Dataset ID: `sales_data`, Location: `US`.
2. Open the **Query editor**, paste the contents of `bigquery/create_table.sql`, and click **Run**.

### Step 6 — (Optional) Load data into BigQuery Manually

If you don't use `main.py`, you can manually load the cleaned data:

```bash
python3 bigquery/load_data.py
```

The script will authenticate, create the dataset if missing, and load the CSV.
A success message will show the row count.

### Step 7 — Validate the data

In the BigQuery console, open the Query editor and paste the contents of
`bigquery/validate_data.sql`. Run each block individually to confirm:

- ✅ Correct row count
- ✅ No NULL values in required fields
- ✅ Date range spans ≥ 12 months
- ✅ TotalPrice matches formula

### Step 8 — Build the Looker Studio dashboard

Follow the complete guide in [`looker_studio/dashboard_setup_guide.md`](looker_studio/dashboard_setup_guide.md).

### Step 9 — Push to GitHub

```bash
git add .
git commit -m "feat: initial BI dashboard project setup"
git push origin main
```

---

## 📋 GCP Setup Guide

### 1. Create a Google Cloud Project

1. Go to **[https://console.cloud.google.com/projectcreate](https://console.cloud.google.com/projectcreate)**
2. **Project name**: `bi-dashboard-project` (or any name you like)
3. Click **"Create"**
4. Wait ~30 seconds, then note your **Project ID** (shown in the header bar — it looks like `bi-dashboard-project-123456`)
5. Open `.env` and paste your Project ID as `GCP_PROJECT_ID=bi-dashboard-project-123456`

### 2. Enable the BigQuery API

1. Go to **[https://console.cloud.google.com/apis/library/bigquery.googleapis.com](https://console.cloud.google.com/apis/library/bigquery.googleapis.com)**
2. Make sure your project is selected in the top dropdown
3. Click the blue **"Enable"** button

### 3. Create a Service Account

1. Go to **[https://console.cloud.google.com/iam-admin/serviceaccounts](https://console.cloud.google.com/iam-admin/serviceaccounts)**
2. Click **"+ Create Service Account"**
3. **Service account name**: `bi-dashboard-sa`
4. Click **"Create and Continue"**
5. Under **"Grant this service account access to project"**, choose role: **BigQuery Admin**
6. Click **"Continue"** → **"Done"**
7. In the service accounts list, click on `bi-dashboard-sa`
8. Click the **"Keys"** tab → **"Add Key"** → **"Create new key"** → **JSON** → **"Create"**
9. A `.json` file downloads automatically — move it somewhere safe (e.g. `~/keys/bi-dashboard-sa.json`)
10. Update your `.env`: `GOOGLE_APPLICATION_CREDENTIALS=/home/yourname/keys/bi-dashboard-sa.json`

> ⚠️ **Do NOT move the key file into this repo folder.** It must never be committed.

### 4. Enable Billing (free tier is fine)

1. Go to **[https://console.cloud.google.com/billing](https://console.cloud.google.com/billing)**
2. Click **"Link a billing account"** → follow the prompts to add a payment method
3. **BigQuery free tier**: 10 GB storage + 1 TB queries/month — this project uses far less than that
4. You will **not be charged** for this project under normal usage

---

## 🔧 BigQuery CLI Setup Guide

### Install on Linux / macOS

```bash
# Download and install the gcloud CLI
curl https://sdk.cloud.google.com | bash
exec -l $SHELL          # restart your shell

# Initialise (follow the prompts to select your project)
gcloud init
```

### Install on Windows

1. Download the installer from **[https://cloud.google.com/sdk/docs/install-sdk#windows](https://cloud.google.com/sdk/docs/install-sdk#windows)**
2. Run `GoogleCloudSDKInstaller.exe` and follow the wizard
3. Open **Google Cloud SDK Shell** and run `gcloud init`

### Authenticate with your service account

```bash
gcloud auth activate-service-account \
  --key-file=/path/to/your-service-account-key.json

gcloud config set project YOUR_PROJECT_ID
```

### Verify the bq CLI works

```bash
bq ls                          # lists datasets in your project
bq show sales_data.transactions  # shows table schema after loading
```

---

## 📊 Dataset Schema

| Column | Type | Description |
|--------|------|-------------|
| `Date` | DATE | Transaction date (YYYY-MM-DD) |
| `Region` | STRING | North / South / East / West / Central |
| `Product` | STRING | Laptop / Phone / Desk / Chair / Monitor / Tablet |
| `Quantity` | INTEGER | Units sold (1–50) |
| `UnitPrice` | FLOAT | Price per unit before discount (USD) |
| `StoreLocation` | STRING | Store A / Store B / Store C / Store D |
| `CustomerType` | STRING | Retail or Wholesale |
| `Discount` | FLOAT | Discount rate: 0.00 / 0.05 / 0.10 / 0.15 |
| `TotalPrice` | FLOAT | Quantity × UnitPrice × (1 − Discount) |
| `PaymentMethod` | STRING | Cash / Credit Card / Debit Card / Online / Gift Card |
| `Promotion` | STRING | FREESHIP / SAVE10 / WINTER15 / *(empty)* |
| `Returned` | INTEGER | 0 = kept, 1 = returned |

---

## 📈 Dashboard Components

| Component | Chart Type | Key Dimension / Metric |
|-----------|------------|------------------------|
| Total Revenue | Scorecard | SUM(TotalPrice) |
| Total Units Sold | Scorecard | SUM(Quantity) |
| Transactions | Scorecard | COUNT(*) |
| Revenue Over Time | Time Series | Date (monthly) × TotalPrice |
| Revenue by Product | Bar Chart | Product × TotalPrice |
| Sales by Region | Donut Chart | Region × TotalPrice |
| Product Performance | Table | Product, Revenue, Units, Transactions |
| Revenue by Store | Horizontal Bar | StoreLocation × TotalPrice |
| Payment Methods | Pie Chart | PaymentMethod × TotalPrice |
| Date Range Filter | Control | Date |
| Region Filter | Drop-down | Region |
| Product Filter | Drop-down | Product |

---

## 📄 License

MIT © 2025
