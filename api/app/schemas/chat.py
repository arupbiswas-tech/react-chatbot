from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    question: str = Field(max_length=2000)
    top_k: int | None = Field(default=None, ge=1, le=20)

    @field_validator("question")
    @classmethod
    def question_not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("question must not be empty")
        return stripped


class SourceOut(BaseModel):
    source: str
    page: int | None
    snippet: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceOut]
