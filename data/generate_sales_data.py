#!/usr/bin/env python3
"""
generate_sales_data.py
======================
Generates a realistic, story-driven sales CSV dataset matching the schema:
  Date, Region, Product, Quantity, UnitPrice, StoreLocation, CustomerType,
  Discount, TotalPrice, PaymentMethod, Promotion, Returned

Design principles
-----------------
* Seasonal trends  : Electronics spike Q4 (holiday), furniture spikes Q1/Q2
* Regional bias    : East and Central lead revenue; South lags
* Product lifecycle: Monitor is a premium low-volume item; Chair is high-volume
* Top performers   : Store A and Store B consistently outperform C and D
* Wholesale deals  : Larger quantities, more likely to get a discount
* Returns          : Higher return rate for high-price items (Laptop, Monitor)

Usage
-----
    python data/generate_sales_data.py              # writes data/sales_data.csv
    python data/generate_sales_data.py --rows 500   # custom row count
    python data/generate_sales_data.py --output path/to/file.csv
"""

import argparse
import csv
import os
import random
from datetime import date, timedelta

# ── Seed for reproducibility ──────────────────────────────────────────────────
SEED = 42
random.seed(SEED)

# ── Domain constants ──────────────────────────────────────────────────────────
REGIONS = ["North", "South", "East", "West", "Central"]
REGION_WEIGHTS = [0.18, 0.14, 0.26, 0.18, 0.24]  # East + Central dominant

PRODUCTS = ["Laptop", "Phone", "Desk", "Chair", "Monitor", "Tablet"]

# Base unit price ranges per product (min, max) in USD
PRICE_RANGES = {
    "Laptop":  (350.0,  1200.0),
    "Phone":   (100.0,   650.0),
    "Desk":    (30.0,    600.0),
    "Chair":   (15.0,    420.0),
    "Monitor": (180.0,   850.0),
    "Tablet":  (120.0,   500.0),
}

# Quantity ranges per customer type
QUANTITY_RANGES = {
    "Retail":    (1, 10),
    "Wholesale": (5, 50),
}

STORE_LOCATIONS = ["Store A", "Store B", "Store C", "Store D"]
STORE_WEIGHTS   = [0.30, 0.32, 0.20, 0.18]  # A & B outperform

CUSTOMER_TYPES   = ["Retail", "Wholesale"]
CUSTOMER_WEIGHTS = [0.55, 0.45]

DISCOUNTS = [0.00, 0.05, 0.10, 0.15]

PAYMENT_METHODS = ["Cash", "Credit Card", "Debit Card", "Online", "Gift Card"]
PAYMENT_WEIGHTS = [0.12, 0.28, 0.22, 0.25, 0.13]

PROMOTIONS = ["FREESHIP", "SAVE10", "WINTER15", None]

# Return probability per product (higher price → higher returns)
RETURN_PROB = {
    "Laptop":  0.08,
    "Phone":   0.06,
    "Desk":    0.04,
    "Chair":   0.03,
    "Monitor": 0.09,
    "Tablet":  0.05,
}

# ── Date helpers ──────────────────────────────────────────────────────────────

START_DATE = date(2023, 1, 1)
END_DATE   = date(2025, 6, 30)
DATE_RANGE_DAYS = (END_DATE - START_DATE).days


def _seasonal_product_weight(product: str, month: int) -> float:
    """
    Returns a weight modifier (multiplier) that encodes seasonal demand.
    - Electronics (Laptop, Phone, Monitor, Tablet) spike in Oct–Dec (holiday).
    - Furniture (Desk, Chair) spikes in Jan–Mar (new year office setups) and
      again in Jun–Aug (summer remodels).
    """
    electronics = {"Laptop", "Phone", "Monitor", "Tablet"}
    furniture   = {"Desk", "Chair"}

    if product in electronics:
        if month in (10, 11, 12):
            return 2.5   # holiday surge
        if month in (8, 9):
            return 1.4   # back-to-school
        return 1.0

    if product in furniture:
        if month in (1, 2, 3):
            return 2.0   # new year office refresh
        if month in (6, 7, 8):
            return 1.6   # summer remodel
        return 1.0

    return 1.0


def _pick_product(month: int) -> str:
    weights = [_seasonal_product_weight(p, month) for p in PRODUCTS]
    return random.choices(PRODUCTS, weights=weights, k=1)[0]


def _random_date() -> date:
    return START_DATE + timedelta(days=random.randint(0, DATE_RANGE_DAYS))


def _pick_discount(customer_type: str, promotion: str | None) -> float:
    """
    Wholesale customers are more likely to receive a discount.
    If a promotion is active the discount is at least 5 %.
    """
    if promotion is not None:
        return random.choices([0.05, 0.10, 0.15], weights=[0.3, 0.4, 0.3], k=1)[0]
    if customer_type == "Wholesale":
        return random.choices(DISCOUNTS, weights=[0.25, 0.30, 0.25, 0.20], k=1)[0]
    return random.choices(DISCOUNTS, weights=[0.55, 0.20, 0.15, 0.10], k=1)[0]


def _pick_promotion(month: int) -> str | None:
    """
    Promotions are more common in Nov–Dec (FREESHIP, SAVE10) and
    Dec–Feb (WINTER15).
    """
    if month in (11, 12):
        return random.choices(
            ["FREESHIP", "SAVE10", "WINTER15", None],
            weights=[0.30, 0.25, 0.20, 0.25],
            k=1,
        )[0]
    if month in (1, 2):
        return random.choices(
            ["FREESHIP", "SAVE10", "WINTER15", None],
            weights=[0.10, 0.10, 0.35, 0.45],
            k=1,
        )[0]
    return random.choices(
        ["FREESHIP", "SAVE10", "WINTER15", None],
        weights=[0.10, 0.10, 0.05, 0.75],
        k=1,
    )[0]


def generate_row() -> dict:
    tx_date       = _random_date()
    month         = tx_date.month
    product       = _pick_product(month)
    region        = random.choices(REGIONS, weights=REGION_WEIGHTS, k=1)[0]
    store         = random.choices(STORE_LOCATIONS, weights=STORE_WEIGHTS, k=1)[0]
    customer_type = random.choices(CUSTOMER_TYPES, weights=CUSTOMER_WEIGHTS, k=1)[0]
    payment       = random.choices(PAYMENT_METHODS, weights=PAYMENT_WEIGHTS, k=1)[0]
    promotion     = _pick_promotion(month)

    q_min, q_max  = QUANTITY_RANGES[customer_type]
    quantity      = random.randint(q_min, q_max)

    p_min, p_max  = PRICE_RANGES[product]
    unit_price    = round(random.uniform(p_min, p_max), 2)

    discount      = _pick_discount(customer_type, promotion)
    total_price   = round(quantity * unit_price * (1.0 - discount), 4)

    returned      = 1 if random.random() < RETURN_PROB[product] else 0

    return {
        "Date":          tx_date.isoformat(),
        "Region":        region,
        "Product":       product,
        "Quantity":      quantity,
        "UnitPrice":     unit_price,
        "StoreLocation": store,
        "CustomerType":  customer_type,
        "Discount":      discount,
        "TotalPrice":    total_price,
        "PaymentMethod": payment,
        "Promotion":     promotion if promotion is not None else "",
        "Returned":      returned,
    }


def generate_dataset(n_rows: int) -> list[dict]:
    return [generate_row() for _ in range(n_rows)]


FIELDNAMES = [
    "Date", "Region", "Product", "Quantity", "UnitPrice",
    "StoreLocation", "CustomerType", "Discount", "TotalPrice",
    "PaymentMethod", "Promotion", "Returned",
]


def write_csv(rows: list[dict], output_path: str) -> None:
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)
    print(f"✅  Wrote {len(rows):,} rows → {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate synthetic sales data for the BI Dashboard project."
    )
    parser.add_argument(
        "--rows",
        type=int,
        default=500,
        help="Number of rows to generate (default: 500)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=os.path.join(os.path.dirname(__file__), "sales_data.csv"),
        help="Output CSV file path (default: data/sales_data.csv)",
    )
    args = parser.parse_args()

    if args.rows < 100:
        parser.error("--rows must be at least 100 to satisfy BigQuery demo requirements.")

    print(f"Generating {args.rows:,} rows of synthetic sales data...")
    rows = generate_dataset(args.rows)
    write_csv(rows, args.output)

    # Print a quick summary
    total_rev   = sum(r["TotalPrice"] for r in rows)
    total_units = sum(r["Quantity"] for r in rows)
    returned    = sum(r["Returned"] for r in rows)
    print(f"   Total Revenue  : ${total_rev:,.2f}")
    print(f"   Total Units    : {total_units:,}")
    print(f"   Transactions   : {len(rows):,}")
    print(f"   Return Rate    : {returned/len(rows)*100:.1f}%")


if __name__ == "__main__":
    main()
