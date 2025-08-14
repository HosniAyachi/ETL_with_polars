import yaml
import logging
import polars as pl
from pathlib import Path
import argparse

logging.basicConfig(level=logging.INFO)


def extract_csv(file_path):
    return pl.read_csv(file_path)

def extract_json(file_path):
    return pl.read_json(file_path)
    
def extract_parquet(file_path):
    return pl.read_parquet(file_path)

def extract_all_data(data_dir : Path):
    extracted = {}
    if not data_dir.exists():
        logging.error(f"Data directory {data_dir} does not exist.")
        return {}
    for fpath in data_dir.iterdir():
        try:
            if fpath.suffix == '.csv':
                df = extract_csv(fpath)
            elif fpath.suffix == '.json':
                df = extract_json(fpath)
            elif fpath.suffix == '.parquet':
                df = extract_parquet(fpath)
            else:
                continue
            extracted[fpath.name] = df
            logging.info(f"Extracted {fpath.name} successfully with {df.shape[0]} rows.")
        except Exception as e:
            logging.error(f"Failed to extract {fpath.name}: {e}")
    return extracted

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Extract data files from a specified directory."
    )
    parser.add_argument(
        "data_dir",
        type=str,
        help="Path to the directory containing data files (CSV, JSON, Parquet).",
    )

    args = parser.parse_args()
    data_dir = Path(args.data_dir)
    dataframes = extract_all_data(data_dir)
    for name, df in dataframes.items():
        print(f"--- {name} ---")
        print(df)