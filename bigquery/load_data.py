import os
import json
import time
from google.cloud import bigquery
from google.oauth2 import service_account

# Load environment variables (simple parsing since python-dotenv is not installed)
env_vars = {}
try:
    with open(".env") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                key, val = line.split("=", 1)
                env_vars[key.strip()] = val.strip()
except Exception as e:
    print(f"Error loading .env: {e}")
    exit(1)

PROJECT_ID = env_vars.get("GCP_PROJECT_ID")
DATASET_ID = env_vars.get("BQ_DATASET")
TABLE_ID = env_vars.get("BQ_TABLE")
LOCATION = env_vars.get("BQ_LOCATION", "US")
CREDENTIALS_PATH = env_vars.get("GOOGLE_APPLICATION_CREDENTIALS")
DATA_FILE = env_vars.get("DATA_FILE", "data/sales_data.csv")

if not all([PROJECT_ID, DATASET_ID, TABLE_ID, CREDENTIALS_PATH]):
    print("Missing required environment variables in .env.")
    exit(1)

print(f"Using project: {PROJECT_ID}")
print(f"Using dataset: {DATASET_ID}")
print(f"Using table: {TABLE_ID}")

# Authenticate
credentials = service_account.Credentials.from_service_account_file(CREDENTIALS_PATH)
client = bigquery.Client(credentials=credentials, project=PROJECT_ID)

# Create dataset if it doesn't exist
dataset_ref = bigquery.DatasetReference(PROJECT_ID, DATASET_ID)
dataset = bigquery.Dataset(dataset_ref)
dataset.location = LOCATION

try:
    client.get_dataset(dataset_ref)
    print(f"Dataset {DATASET_ID} already exists.")
except Exception:
    print(f"Creating dataset {DATASET_ID}...")
    client.create_dataset(dataset)
    print(f"Dataset {DATASET_ID} created.")

# Load schema from bigquery/schema.json
try:
    with open("bigquery/schema.json") as f:
        schema_json = json.load(f)
        schema = [
            bigquery.SchemaField(field["name"], field["type"], mode=field["mode"])
            for field in schema_json
        ]
except Exception as e:
    print(f"Error loading schema.json: {e}")
    exit(1)

# Load data into table
table_ref = dataset_ref.table(TABLE_ID)
job_config = bigquery.LoadJobConfig(
    schema=schema,
    skip_leading_rows=1,
    source_format=bigquery.SourceFormat.CSV,
    write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
)

print(f"Loading data from {DATA_FILE} into {PROJECT_ID}.{DATASET_ID}.{TABLE_ID}...")
try:
    with open(DATA_FILE, "rb") as source_file:
        load_job = client.load_table_from_file(source_file, table_ref, job_config=job_config)

    load_job.result()  # Waits for the job to complete.
    print(f"Load job finished.")

    destination_table = client.get_table(table_ref)
    print(f"Loaded {destination_table.num_rows} rows.")
except Exception as e:
    print(f"Error loading data: {e}")
    exit(1)
