"""Patient Intake Agent logic for adaptive medical interviewing."""

import logging
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domain.enums import ConversationType, MessageSender
from app.infrastructure.ai.llm import LLMService
from app.infrastructure.ai.embeddings import EmbeddingService
from app.infrastructure.database.models import Conversation, ConversationMessage, Patient
from app.application.rag import semantic_search

logger = logging.getLogger(__name__)


class IntakeAgent:
    """Agent responsible for conducting patient intake interviews."""

    def __init__(
        self,
        llm_service: LLMService,
        embedding_service: EmbeddingService,
    ) -> None:
        self.llm = llm_service
        self.embeddings = embedding_service

    async def get_or_create_intake_conversation(
        self,
        session: AsyncSession,
        patient_id: UUID,
        user_id: UUID,
    ) -> Conversation:
        """Retrieve the active intake conversation or create a new one."""
        stmt = (
            select(Conversation)
            .where(
                Conversation.patient_id == patient_id,
                Conversation.conversation_type == ConversationType.PATIENT_INTAKE,
                Conversation.status == "active",
            )
            .order_by(Conversation.created_at.desc())
            .limit(1)
        )
        result = await session.execute(stmt)
        conversation = result.scalar_one_or_none()

        if not conversation:
            conversation = Conversation(
                patient_id=patient_id,
                conversation_type=ConversationType.PATIENT_INTAKE,
                created_by_user_id=user_id,
                status="active",
            )
            session.add(conversation)
            await session.commit()
            await session.refresh(conversation)
            
            # Add initial greeting
            initial_msg = ConversationMessage(
                conversation_id=conversation.id,
                sender_role=MessageSender.ASSISTANT,
                content="Hello! I'm your AI Medical Assistant. I'll help you organize your medical history. To start, could you tell me about any current symptoms or the reason for your visit today?",
            )
            session.add(initial_msg)
            await session.commit()

        return conversation

    async def process_user_message(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        user_content: str,
    ) -> ConversationMessage:
        """
        Process a user message:
        1. Save user message.
        2. Retrieve relevant context (RAG) and history.
        3. Generate adaptive follow-up question.
        4. Save and return assistant message.
        """
        # 1. Fetch conversation and history
        stmt = (
            select(Conversation)
            .options(selectinload(Conversation.messages))
            .where(Conversation.id == conversation_id)
        )
        result = await session.execute(stmt)
        conversation = result.scalar_one_or_none()
        if not conversation:
            raise ValueError("Conversation not found")

        # Save user message
        user_msg = ConversationMessage(
            conversation_id=conversation_id,
            sender_role=MessageSender.USER,
            content=user_content,
        )
        session.add(user_msg)
        await session.flush()

        # 2. RAG: Search for relevant medical history
        relevant_chunks = await semantic_search(
            session=session,
            embedding_service=self.embeddings,
            patient_id=conversation.patient_id,
            query=user_content,
            top_k=3
        )
        
        context_text = "\n".join([c["text"] for c in relevant_chunks])

        # 3. Build adaptive prompt
        history_text = "\n".join([
            f"{'Patient' if m.sender_role == MessageSender.USER else 'Assistant'}: {m.content}"
            for m in conversation.messages[-5:] # Last 5 messages for context
        ])

        system_prompt = (
            "You are a professional AI Medical Intake Assistant. Your goal is to gather a complete and "
            "accurate medical history from the patient. Be empathetic, clear, and clinical but accessible.\n\n"
            "ADAPTIVE LOGIC:\n"
            "1. Use the provided MEDICAL RECORDS context to ask smart follow-up questions.\n"
            "2. If a patient mentions a symptom, ask about duration, severity, and triggers.\n"
            "3. If records show a chronic condition (e.g. Diabetes), ask about recent management or related symptoms if relevant.\n"
            "4. Keep the conversation focused. Only ask 1-2 questions at a time.\n\n"
            "PATIENT MEDICAL RECORDS (Context):\n"
            f"{context_text}\n\n"
            "RECENT CONVERSATION HISTORY:\n"
            f"{history_text}\n"
            f"Patient: {user_content}"
        )

        user_prompt = "Generate the next empathetic follow-up question for the patient."

        # 4. Generate response
        assistant_content = await self.llm.generate_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            model="gpt-4o-mini",
            temperature=0.7,
        )

        # 5. Save assistant message
        assistant_msg = ConversationMessage(
            conversation_id=conversation_id,
            sender_role=MessageSender.ASSISTANT,
            content=assistant_content,
            citations_json=relevant_chunks,
        )
        session.add(assistant_msg)
        await session.commit()
        
        return assistant_msg


def get_intake_agent() -> IntakeAgent:
    """Dependency provider for IntakeAgent."""
    from app.infrastructure.ai.llm import get_llm_service
    from app.infrastructure.ai.embeddings import get_embedding_service
    return IntakeAgent(get_llm_service(), get_embedding_service())
