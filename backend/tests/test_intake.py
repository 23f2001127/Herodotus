"""Tests for the Patient Intake Agent."""

import pytest
from unittest.mock import AsyncMock, patch
from uuid import uuid4

from app.application.intake import IntakeAgent
from app.domain.enums import ConversationType, MessageSender
from app.infrastructure.database.models import Conversation, ConversationMessage


@pytest.mark.asyncio
async def test_get_or_create_intake_conversation_creates_new():
    """Test that a new conversation is created if none exists."""
    mock_llm = AsyncMock()
    mock_embeddings = AsyncMock()
    agent = IntakeAgent(mock_llm, mock_embeddings)
    
    mock_session = AsyncMock()
    # Mock result of the select query (None)
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    mock_session.execute.return_value = mock_result
    
    patient_id = uuid4()
    user_id = uuid4()
    
    conversation = await agent.get_or_create_intake_conversation(mock_session, patient_id, user_id)
    
    assert conversation.patient_id == patient_id
    assert conversation.conversation_type == ConversationType.PATIENT_INTAKE
    assert mock_session.add.call_count == 2 # 1 for conversation, 1 for initial message
    assert mock_session.commit.call_count == 2


@pytest.mark.asyncio
@patch("app.application.intake.semantic_search")
async def test_process_user_message(mock_semantic_search):
    """Test that user messages generate adaptive AI responses."""
    mock_llm = AsyncMock()
    mock_embeddings = AsyncMock()
    agent = IntakeAgent(mock_llm, mock_embeddings)
    
    mock_session = AsyncMock()
    
    conversation_id = uuid4()
    patient_id = uuid4()
    
    # Mock conversation with history
    mock_convo = Conversation(
        id=conversation_id,
        patient_id=patient_id,
        conversation_type=ConversationType.PATIENT_INTAKE,
        messages=[]
    )
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_convo
    mock_session.execute.return_value = mock_result
    
    mock_semantic_search.return_value = [{"text": "Context about diabetes", "document_id": uuid4()}]
    mock_llm.generate_response.return_value = "How long have you had diabetes?"
    
    response_msg = await agent.process_user_message(mock_session, conversation_id, "I have diabetes.")
    
    assert response_msg.content == "How long have you had diabetes?"
    assert response_msg.sender_role == MessageSender.ASSISTANT
    assert mock_session.add.call_count == 2 # User msg + Assistant msg
    assert mock_llm.generate_response.called

from unittest.mock import MagicMock
