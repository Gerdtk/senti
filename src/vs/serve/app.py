from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pathlib import Path

from .clean_api import router as clean_router

app = FastAPI(title="Analisis")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_heasers=["*"],
)

# frontend opcional

WEB_DIR = Path.cwd() / "web"
if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(WEB_DIR / "static")), name="static")

    @app.get("/", response_class=HTMLResponse)
    def home():
        return (WEB_DIR / "index.html").read_text(encoding="utf-8")
    
    #route
app.include_router(clean_router)

@app
    return {"ok": True}