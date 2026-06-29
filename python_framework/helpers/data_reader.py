import csv
import json
from pathlib import Path
from typing import Any, Dict, List

class DataReader:
    @staticmethod
    def read_json(file_path: str | Path) -> Any:
        """Reads a JSON file and returns its parsed contents."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"JSON data file not found at: {path}")
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def read_csv(file_path: str | Path) -> List[Dict[str, str]]:
        """Reads a CSV file and returns its rows as a list of dictionaries."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"CSV data file not found at: {path}")
        with open(path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            # Filter out empty rows or None fields
            return [row for row in reader if any(row.values())]
