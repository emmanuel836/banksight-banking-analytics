from pathlib import Path
import os
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
DB_PATH = PROCESSED / "banksight.sqlite"
SEED = int(os.getenv("BANKSIGHT_RANDOM_SEED", "836"))
