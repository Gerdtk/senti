from __future__ import annotations
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd 
import yaml

# ============ CONFIG ==========

def load_config(path: str | Path = "configs/default.yaml") -> Dict[str, Any]:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"No se encontro el YAML: {path.resolve()}")
    with path.open("r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    return cfg

    #======================== DATA ====

def _infer_format(file_path: str | Path, default: str = "csv") -> str:
        ""
        ext = Path(file_path).suffix.lower().lstrip(".")
        return ext if ext else default
    
def load_data(
        file_path: str | Path,
        cfg: Dict[str, Any],
        fmt: Optional[str] = None,
        text_col: Optional[str]= None,
    ) -> pd.DataFrame:
        """
        Carga datos en un DataFrame según el formato permitido en cfg['ingest'].
        - file_path: ruta al archivo de datos.
        - cfg: diccionario de configuración (de load_config).
        - fmt: fuerza el formato (opcional). Si no, se infiere por extensión o default del YAML.
        - text_col: si se indica, valida que exista y limpia vacíos.
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"No se encontro el archivo")
        
        ingest_cfg = cfg.get("ingest", {})
        encoding = ingest_cfg.get("encoding", "utf-8")
        allowed = set(ingest_cfg.get("formats", []))
        default_fmt = ingest_cfg.get("default_format", "csv")

        fmt_used = (fmt or _infer_format(file_path, default_fmt)).lower()
        if allowed and fmt_used not in allowed:
            raise ValueError(f"formato '{fmt_used}' no permitido. permitidos: {sorted(allowed)}")
        
        # Lectura por formato
        if fmt_used == "csv":
            df = pd.read_csv(file_path, encoding=encoding)
        elif fmt_used == "json":
            try: 
                df = pd.read_json(file_path, encoding = encoding) 
            except TypeError:
                df = pd.read_parquet(file_path)
        elif fmt_used == "parquet":
            df = pd.read_parquet(file_path)
        else: 
            raise ValueError(f"Formato no soportado: {fmt_used}")

        #LIMPIEZA
        if text_col:
            if text_col not in df.columns:
                cols = ", ".join(map(str, df.colums.tolist()))
                raise KeyError(f"la columna '{text_col}' no existe . Columnas disponibles: {cols}")
            df[text_col] = df[text_col].astype(str).str.strip()
            df = df[df[text_col].str.len() > 0]

        return df