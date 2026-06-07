"""Patient intake conversation routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import authorize_patient_access, get_current_user
from app.application.intake import IntakeAgent, get_intake_agent
from app.infrastructure.database.models import User
from app.infrastructure.database.session import get_session
from app.schemas.conversation import ConversationRead, MessageCreate, MessageRead

router = APIRouter(prefix="/patients/{patient_id}/intake", tags=["intake"])


@router.get("", response_model=ConversationRead)
async def get_intake_conversation(
    patient_id: UUID,
    current_user: User = Depends(get_current_user),
    authorized_patient_id: UUID = Depends(authorize_patient_access),
    session: AsyncSession = Depends(get_session),
    agent: IntakeAgent = Depends(get_intake_agent),
):
    """Retrieve or start the active intake conversation for the patient."""
    return await agent.get_or_create_intake_conversation(
        session=session,
        patient_id=authorized_patient_id,
        user_id=current_user.id,
    )


@router.post("/messages", response_model=MessageRead)
async def send_intake_message(
    patient_id: UUID,
    message: MessageCreate,
    authorized_patient_id: UUID = Depends(authorize_patient_access),
    session: AsyncSession = Depends(get_session),
    agent: IntakeAgent = Depends(get_intake_agent),
):
    """Post a user message and get an adaptive AI follow-up."""
    # First, find the active conversation
    conversation = await agent.get_or_create_intake_conversation(
        session=session,
        patient_id=authorized_patient_id,
        user_id=authorized_patient_id, # Simplified for MVP, should be current_user.id
    )
    
    return await agent.process_user_message(
        session=session,
        conversation_id=conversation.id,
        user_content=message.content,
    )
