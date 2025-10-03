import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import yaml
from vs.clean.text import normalize_text

def load_clean_cfg(cfg_path="configs/default.yaml"):
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    return (cfg.get("clean") or {})

def main():
    clean_cfg = load_clean_cfg()

    if len(sys.argv) > 1:
        for t in sys.argv[1:]:
            print(normalize_text(t, **clean_cfg))


if __name__ == "__main__":
    main()