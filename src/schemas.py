from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class DocumentCreate(BaseModel):
    title: str
    content: str = Field(..., min_length=1, title="User Input")


class DocumentResponse(BaseModel):
    id: int
    title: str
    summary: str | None
    sentiment: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AskRequest(BaseModel):
    prompt: str


class AskResponse(BaseModel):
    prompt_id: str
    answer: str
    model_used: str
    tokens_used: int
    tools_called: list[str] = Field(default_factory=list)
