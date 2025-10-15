import pandas as pd
import os

def load_csv(path: str, auto_convert_numeric: bool = True) -> list[dict]:
    """
    Loads a CSV file using pandas and returns a list of dictionaries.

    Parameters:
        path (str): Path to the CSV file.
        auto_convert_numeric (bool): If True, attempts to convert numeric columns to int/float.

    Returns:
        list[dict]: List of rows as dictionaries.
    """
    if not os.path.exists(path):
        print(f"[ERROR] File not found: {path}")
        return []

    try:
        df = pd.read_csv(path)
    except Exception as e:
        print(f"[ERROR] Failed to read CSV: {e}")
        return []

    if auto_convert_numeric:
        df = df.convert_dtypes()  # Let pandas infer types automatically

    return df.to_dict(orient="records")


def save_csv(data: list[dict], path: str) -> bool:
    """
    Saves a list of dictionaries to a CSV file.

    Parameters:
        data (list[dict]): Data to save.
        path (str): Output CSV file path.

    Returns:
        bool: True if saved successfully, False otherwise.
    """
    if not data:
        print("[WARN] No data to save.")
        return False

    try:
        df = pd.DataFrame(data)
        df.to_csv(path, index=False)
        print(f"[INFO] Saved {len(data)} records → {path}")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to save CSV: {e}")
        return False


def get_columns(path: str) -> list[str]:
    """
    Reads only the column headers from a CSV file.

    Parameters:
        path (str): CSV file path.

    Returns:
        list[str]: List of column names.
    """
    try:
        df = pd.read_csv(path, nrows=0)
        return list(df.columns)
    except Exception as e:
        print(f"[ERROR] Failed to read columns: {e}")
        return []
