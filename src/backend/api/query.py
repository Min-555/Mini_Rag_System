from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src import config
from src.rag.retrieval import search

router = APIRouter()


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(5, ge=1, le=20)


@router.post("/query")
def query(req: QueryRequest):
    try:
        results = search(req.query, config.INDEX_FILE, req.top_k)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"results": results}
