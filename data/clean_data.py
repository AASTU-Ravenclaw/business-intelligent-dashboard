#!/usr/bin/env python3
"""
clean_data.py
=============
Reads raw sales data, applies deduplication, handles missing values,
standardizes text, validates logic, and recalculates totals.
Outputs a clean CSV ready for BigQuery.
"""

import os
import csv

def load_env_vars():
    env_vars = {}
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
    try:
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    key, val = line.split("=", 1)
                    env_vars[key.strip()] = val.strip()
    except Exception:
        pass
    return env_vars

def main():
    env_vars = load_env_vars()
    input_path = env_vars.get("RAW_DATA_FILE", "data/sales_data.csv")
    output_path = env_vars.get("DATA_FILE", "data/sales_data_cleaned.csv")

    if not os.path.exists(input_path):
        print(f"Error: {input_path} not found.")
        exit(1)

    seen_order_ids = set()
    cleaned_rows = []

    print(f"Cleaning data from {input_path}...")

    with open(input_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames

        for row in reader:
            order_id = row.get("OrderID", "").strip()
            
            # 1. Missing Value Handling
            if not order_id or not row.get("Date") or not row.get("Product") or not row.get("Region"):
                continue
                
            # 2. Deduplication
            if order_id in seen_order_ids:
                continue
            seen_order_ids.add(order_id)

            # 3. Data Standardization
            row["Region"] = row["Region"].strip().title()
            row["Product"] = row["Product"].strip().title()
            row["StoreLocation"] = row["StoreLocation"].strip().title()
            row["CustomerType"] = row["CustomerType"].strip().title()
            row["PaymentMethod"] = row["PaymentMethod"].strip().title()
            row["Promotion"] = row["Promotion"].strip().upper() if row.get("Promotion") else ""

            # 4. Logical Validation
            try:
                qty = int(row["Quantity"])
                unit_price = float(row["UnitPrice"])
                discount = float(row["Discount"])
                
                if qty <= 0 or unit_price < 0 or discount < 0 or discount > 1:
                    continue # Drop invalid numbers
                
                # 5. Sanity Checks - Recalculate TotalPrice
                correct_total = round(qty * unit_price * (1.0 - discount), 4)
                row["TotalPrice"] = correct_total

                row["Quantity"] = qty
                row["UnitPrice"] = unit_price
                row["Discount"] = discount
                
                cleaned_rows.append(row)
            except ValueError:
                continue # Drop if numbers are not parsable

    # Write cleaned data
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(cleaned_rows)
        
    print(f" Successfully cleaned {len(cleaned_rows):,} rows and saved to {output_path}")

if __name__ == "__main__":
    main()
