#!/usr/bin/env python3
"""
main.py
=======
Master orchestration script for the Business Intelligence ETL pipeline.
Runs:
1. Extract (Fetch from Google Sheets)
2. Transform (Clean and Validate Data)
3. Load (Upload to Google BigQuery)
"""

import subprocess
import sys

def run_script(script_path):
    print(f"\n[{script_path}] Starting...")
    try:
        # Use sys.executable to ensure the same python interpreter is used
        result = subprocess.run([sys.executable, script_path], check=True)
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Pipeline failed at step: {script_path}")
        sys.exit(1)
    print(f"[{script_path}] Completed.")

def main():
    print("==================================================")
    print("🚀 Starting BI Dashboard ETL Pipeline")
    print("==================================================")
    
    # 1. EXTRACT
    run_script("data/fetch_google_sheet.py")
    
    # 2. TRANSFORM (Clean)
    run_script("data/clean_data.py")
    
    # 3. LOAD
    run_script("bigquery/load_data.py")

    print("\n==================================================")
    print("✅ Pipeline finished successfully!")
    print("==================================================")

if __name__ == "__main__":
    main()
