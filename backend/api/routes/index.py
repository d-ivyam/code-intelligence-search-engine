from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from indexing.indexer import load_indexer
from code_intelligence import CodeIntelligence
from api.dependencies import get_code_intelligence


router = APIRouter()

indexer = load_indexer()


class IndexRequest(BaseModel):
    repo_path: str


@router.post("/index")
def index_repository(
    request: IndexRequest,
    service: CodeIntelligence = Depends(
        get_code_intelligence
    )
):

    try:

        count = indexer.build(
            request.repo_path
        )

        service.reload_indexes()

        return {
            "status": "success",
            "chunks_indexed": count
        }

    except (ValueError, FileNotFoundError) as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )