import polars as pl
import json
import yaml
from pathlib import Path

def csv_to_yaml_json(csv_path, parquet_path, json_path):
    df = pl.read_csv(csv_path)
    if df.is_empty():
        raise ValueError("Empty file.")

    schema = df.schema 
    df.write_json(json_path)
    df.write_parquet(parquet_path)

    print(f"✅ JSON saved to {json_path}")
    print(f"✅ Parquet saved to {parquet_path}")

if __name__ == "__main__":
    csv_file = Path(r"data\raw\1000000-bandcamp-sales.csv")
    parquet_file = Path(r"data\raw\1000000-bandcamp-sales.parquet")
    json_file = Path(r"data\raw\1000000-bandcamp-sales.json")

    csv_to_yaml_json(csv_file, parquet_file, json_file)
