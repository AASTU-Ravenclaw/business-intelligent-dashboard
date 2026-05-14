#!/usr/bin/env python3

import os
import requests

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
    except Exception as e:
        print(f"Error loading .env: {e}")
    return env_vars

def main():
    env_vars = load_env_vars()
    sheet_url = env_vars.get("GOOGLE_SHEET_URL")
    output_path = env_vars.get("RAW_DATA_FILE", "data/sales_data.csv")

    if not sheet_url:
        print("Error: GOOGLE_SHEET_URL not found in .env")
        exit(1)

    print(f"Fetching data from Google Sheet...")
    try:
        response = requests.get(sheet_url)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Failed to fetch data: {e}")
        exit(1)


    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    
    with open(output_path, "wb") as f:
        f.write(response.content)

    lines = response.text.strip().split("\n")
    print(f"Successfully downloaded {len(lines) - 1:,} rows to {output_path}")

if __name__ == "__main__":
    main()
