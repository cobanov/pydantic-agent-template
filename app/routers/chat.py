from fastapi import APIRouter, Depends, Request

from app.agent.context import AgentDeps
from app.agent.core import agent
from app.auth import verify_api_key
from app.schemas import ChatRequest, ChatResponse
from app.database import AsyncSession, get_db
from app.models import Conversation

from sqlalchemy import select
from pydantic_ai.messages import ModelRequest, ModelResponse, UserPromptPart, TextPart


router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat(
    request: Request,
    body: ChatRequest,
    _api_key: str = Depends(verify_api_key),
    db:AsyncSession = Depends(get_db)
):
    deps = AgentDeps(http_client=request.app.state.http_client)
    
    message_history = []
    
    if body.conversation_id:
        stmt = (
            select(Conversation)
            .where(Conversation.conversation_id == body.conversation_id)
            .order_by(Conversation.created_at.asc())
        )
        
        result_set = await db.execute(stmt)
        past_records = result_set.scalars().all()
        
        for record in past_records:
            message_history.append(
                ModelRequest(parts=[UserPromptPart(content=record.message)])
            )
            message_history.append(
                ModelResponse(parts=[TextPart(content=record.response)])
            )
    
    
    result = await agent.run(body.message, deps=deps, message_history=message_history)
    
    record = Conversation(
        conversation_id=body.conversation_id,
        message=body.message,
        response=result.output,
    )
    
    db.add(record)
    await db.commit()
    await db.refresh(record)

    return ChatResponse(
        response=result.output,
        conversation_id=body.conversation_id,
    )
    
