import pandas as pd
import os

def load_csv(path: str, auto_convert_numeric: bool = True) -> list[dict]:

    if not os.path.exists(path):
        print(f"[ERROR] File not found: {path}")
        return []

    try:
        df = pd.read_csv(path)
    except Exception as e:
        print(f"[ERROR] Failed to read CSV: {e}")
        return []

    if auto_convert_numeric:
        df = df.convert_dtypes()

    return df.to_dict(orient="records")


def save_csv(data: list[dict], path: str) -> bool:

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
    try:
        df = pd.read_csv(path, nrows=0)
        return list(df.columns)
    except Exception as e:
        print(f"[ERROR] Failed to read columns: {e}")
        return []
