from fastapi import APIRouter, Depends
from pydantic import BaseModel

from code_intelligence import CodeIntelligence
from api.dependencies import get_code_intelligence


router = APIRouter()


class AskRequest(BaseModel):
    query: str
    limit: int = 5


@router.post("/ask")
def search(
    request: AskRequest,
    service: CodeIntelligence = Depends(
        get_code_intelligence
    )
):

    return service.ask(
        request.query,
        limit=request.limit
    )