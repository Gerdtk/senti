# scripts/quick_check.py
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT /"src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from vs.ingest.loader import load_config, load_data
from vs.clean.text import normalize_batch



def main():
    cfg = load_config("configs/default.yaml")
    df = load_data("data/raw/ejemplo.csv", cfg, text_col="text")
    df["text_clean"] = normalize_batch(df["text"], lower=True, rm_accents=True, rm_punct=True)
    print(df.head())

if __name__ == "__main__":
    main()