from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src import config
from src.backend.api import health, ingest, query

app = FastAPI(title="MiniRAG")

app.mount("/static", StaticFiles(directory=str(config.FRONTEND_STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(config.FRONTEND_TEMPLATES_DIR))


@app.get("/")
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


app.include_router(health.router)
app.include_router(ingest.router)
app.include_router(query.router)
