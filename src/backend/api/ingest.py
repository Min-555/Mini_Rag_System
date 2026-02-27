from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src import config
from src.rag.ingest import build_index

router = APIRouter()


class IngestRequest(BaseModel):
    chunk_size: int = Field(500, ge=100, le=2000)
    overlap: int = Field(50, ge=0, le=500)


@router.post("/ingest")
def ingest(req: IngestRequest):
    try:
        count = build_index(
            config.RAW_DIR, config.INDEX_FILE, req.chunk_size, req.overlap
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"chunks_indexed": count, "index_file": str(config.INDEX_FILE)}
