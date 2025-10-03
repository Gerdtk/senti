from fastapi import FastAPI, Query
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from fastapi import APIRouter
from pydantic import BaseModel
import yaml

from vs.sentiment import reglas_short

from ..clean.text import normalize_text, normalize_batch

router = APIRouter()

# -- Funcion para cargar config. de limpieza --
def load_config_cfg(path="configs/default.yaml"):
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    return (cfg.get("clean") or {})

# -- Modelo de datos para peticiones
class Payload(BaseModel):
    texts: list[str]

    
# -- Factory para crear la app de fast api--


def create_app(config_path: str = "configs/default.yaml") -> FastAPI:
    app = FastAPI(tittle="VS Clean API")
    clean_cfg = load_config_cfg(config_path)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"], 
        allow_methods=["*"], 
        allow_headers=["*"]
    )

    class In(BaseModel):
        text: str

    class Out(BaseModel):
        label: str
        score: float
        meta: dict


    #rutas
    @app.get("/health")
    def health():
        return {"status": "ok"}
    
    @app.get("/clean")
    def clean_get(text: str = Query(..., description="Texto a limpiar")):
        return {"text": text, "clean": normalize_text(text, **clean_cfg)}
    
    @app.post("/clean")
    def clean_post(payload: Payload):
        return {"clean": normalize_batch(payload.texts, **clean_cfg)}
    
    
    @app.post("/analyze", response_model=Out)
    def analyze(payload: In):
        label, score, meta = reglas_short(payload.text) 
        return {"label": label, "score": float(score), "meta": meta}
    
    @router.post("")
    def clean_text(payload: In):
        # TODO: llama la funcion
        cleaned= payload.text.strip().lower()
        return {"cleaned": cleaned}


    ROOT = Path(__file__).resolve().parents[3]
    WEB_DIR = ROOT / "web"
    WEB_INDEX = WEB_DIR / "index.html"

    @app.get("/")
    def root_page():
        if WEB_INDEX.exists():
            return FileResponse(WEB_INDEX)
        return {"hint" : "web/index.html no encontrada", "visto": str(WEB_INDEX)}
    
    if WEB_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(WEB_DIR), html=True), name="static")

    return app



# -- App definida, para correrla por uvicorn --
app = create_app()