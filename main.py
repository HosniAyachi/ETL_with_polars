from etl.extract import extract_all_data
from etl.transform import transform_all 
from pathlib import Path

def main():
    # Extract 
    print("Extracting data...")
    raw_data = extract_all_data(Path("data/raw"))

    # Transform
    print("Transforming data...")
    transformed_data = transform_all(raw_data)

    # Load (not implemented)
    print("Loading data...")
    
if __name__ == "__main__":
    main()