from pydantic import BaseModel, field_validator


class ChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None

    @field_validator("message")
    @classmethod
    def message_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("message must not be empty")
        if len(v) > 10_000:
            raise ValueError("message must be 10,000 characters or fewer")
        return v


class ChatResponse(BaseModel):
    response: str
    conversation_id: str


class HealthResponse(BaseModel):
    status: str
    version: str
