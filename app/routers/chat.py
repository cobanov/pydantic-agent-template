import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic_ai.messages import ModelRequest, ModelResponse, TextPart, UserPromptPart
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.context import AgentDeps
from app.agent.core import agent
from app.auth import verify_api_key
from app.database import get_db
from app.models import Conversation
from app.schemas import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat(
    request: Request,
    body: ChatRequest,
    db: AsyncSession = Depends(get_db),
    _api_key: str = Depends(verify_api_key),
):
    conversation_id = body.conversation_id or str(uuid.uuid4())

    # Load prior turns when continuing an existing conversation
    message_history = []
    if body.conversation_id:
        result = await db.execute(
            select(Conversation)
            .where(Conversation.conversation_id == body.conversation_id)
            .order_by(Conversation.created_at)
        )
        for turn in result.scalars().all():
            message_history.append(ModelRequest(parts=[UserPromptPart(content=turn.message)]))
            message_history.append(ModelResponse(parts=[TextPart(content=turn.response)]))

    deps = AgentDeps(http_client=request.app.state.http_client, db=db)

    try:
        result = await agent.run(body.message, deps=deps, message_history=message_history)
    except Exception:
        logger.exception("Agent run failed for conversation %s", conversation_id)
        raise HTTPException(status_code=502, detail="Agent failed to generate a response")

    db.add(
        Conversation(
            conversation_id=conversation_id,
            message=body.message,
            response=result.output,
        )
    )

    return ChatResponse(response=result.output, conversation_id=conversation_id)
