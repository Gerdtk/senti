import sys
from pathlib import Path
import pandas as pd
import yaml

# --- Ajuste del sys.path para que python vea "src/vs" como paquete--
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

# importar funciones 

from vs.ingest.loader import load_config, load_data
from vs.clean.text import normalize_batch

def main():
    import argparse

    # -- Argumentos -- 

    p = argparse.ArgumentParser()
    p.add_argument("--config", default = "configs/default.yaml")
    p.add_argument("--infile", required=True)
    p.add_argument("--text-col", default="text")
    p.add_argument("--outfile", required=True)
    p.add_argument("--fmt", choices=["csv", "json", "parquet"], default=None) 
    args = p.parse_args()

    #-- cargar YAML --
    cfg = load_config(args.config)
    clean_cfg = (yaml.safe_load(open(args.config, "r", encoding="utf-8")) or {}).get("clean") or {}

    #-- Cargar dataset de ingest
    df = load_data(args.infile, cfg, fmt=args.fmt, text_col=args.text_col)

    # -- Aplicar limpieza batch --
    df["text_clean"] = normalize_batch(df[args.text_col], **clean_cfg)

    # -- Guardar salida --
    out = Path(args.outfile)
    if out.suffix.lower() == ".csv":
        df.to_csv(out, index=False)
    elif out.suffix.lower() == ".json":
        df.to_json(out, orient="records", force_ascii=False, indent=2)
    elif out.suffix.lower() == ".parquet":
        df.to_parquet(out, index=False)
    else:
        raise SystemExit("El outfile debe terminar en .csv, .json o .parquet")
    
    print(f"ok -> {out.resolve()} ({len(df)} filas)") #Exito


    if __name__ == "__main__":
        main()