from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    top_k: int | None = Field(default=None, ge=1, le=10)


class AskResponse(BaseModel):
    answer: str
    sources: list[dict]


class IngestRequest(BaseModel):
    path: str = Field(default="data/docs", min_length=1, max_length=500)


class IngestResponse(BaseModel):
    chunks_indexed: int
