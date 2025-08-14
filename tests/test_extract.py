import pytest
import polars as pl
from pathlib import Path
import tempfile
import shutil
import yaml
import json
import sys
from pathlib import Path


from etl.extract import extract_csv, extract_json, extract_parquet, extract_all_data

@pytest.fixture
# Create a temporary directory for testing
def temp_data_dir():
    temp_dir = tempfile.mkdtemp()
    yield Path(temp_dir)
    shutil.rmtree(temp_dir)

# Happy path for a CSV file
def test_extract_csv(temp_data_dir):
    csv_path = temp_data_dir / "test.csv"
    csv_content = "a,b\n1,2\n3,4"
    csv_path.write_text(csv_content)
    df = extract_csv(csv_path)
    assert isinstance(df, pl.DataFrame)
    assert df.shape == (2, 2)
    assert df["a"].to_list() == [1, 3]

# Happy path for a JSON file with a list of dictionaries
def test_extract_json(temp_data_dir):
    json_path = temp_data_dir / "test.json"
    data = [{"a": 1, "b": 2}, {"a": 3, "b": 4}]
    json_path.write_text(json.dumps(data))
    df = extract_json(json_path)
    assert isinstance(df, pl.DataFrame)
    assert df.shape == (2, 2)
    assert df["b"].to_list() == [2, 4]

# Happy path for a list of dictionaries in parquet
def test_extract_parquet(temp_data_dir):
    parquet_path = temp_data_dir / "test.parquet"
    # Create a Polars DataFrame
    df_input = pl.DataFrame({"a": [1, 3], "b": [2, 4]})
    # Write it as Parquet file
    df_input.write_parquet(parquet_path)
    df = extract_parquet(parquet_path)
    
    # Assertions
    assert isinstance(df, pl.DataFrame)
    assert df.shape == (2, 2)
    assert df["a"].to_list() == [1, 3]

# Happy path for extracting all data types
def test_extract_all_data(temp_data_dir):
    # Create CSV
    (temp_data_dir / "a.csv").write_text("x,y\n5,6")
    # Create JSON
    (temp_data_dir / "b.json").write_text(json.dumps([{"x": 7, "y": 8}]))
    # Create parquet
    pl.DataFrame({"a": [1], "b": [2]}).write_parquet(temp_data_dir / "c.parquet")
    # Create unsupported file type
    (temp_data_dir / "d.txt").write_text("not supported")
    result = extract_all_data(temp_data_dir)
    assert "a.csv" in result
    assert "b.json" in result
    assert "c.parquet" in result
    assert "d.txt" not in result
    assert result["a.csv"].shape == (1, 2)
    assert result["b.json"].shape == (1, 2)
    assert result["c.parquet"].shape == (1, 2)


def test_extract_all_data_nonexistent_dir():
    non_existent = Path("some/nonexistent/dir")
    result = extract_all_data(non_existent)
    assert result == {}