"""Shared enumerations for clinical and operational domain concepts."""

from enum import StrEnum


class UserRole(StrEnum):
    """Supported platform roles."""

    PATIENT = "patient"
    DOCTOR = "doctor"
    ADMIN = "admin"


class UserStatus(StrEnum):
    """Lifecycle states for user accounts."""

    ACTIVE = "active"
    DISABLED = "disabled"
    PENDING_VERIFICATION = "pending_verification"


class DocumentStatus(StrEnum):
    """Processing states for uploaded documents."""

    UPLOADED = "uploaded"
    PROCESSING = "processing"
    PROCESSED = "processed"
    FAILED = "failed"


class DocumentType(StrEnum):
    """Supported document classifications."""

    PRESCRIPTION = "prescription"
    LAB_REPORT = "lab_report"
    IMAGING_REPORT = "imaging_report"
    DISCHARGE_SUMMARY = "discharge_summary"
    CONSULTATION_NOTE = "consultation_note"
    OTHER = "other"


class ConversationType(StrEnum):
    """Conversation types supported by the product."""

    PATIENT_INTAKE = "patient_intake"
    DOCTOR_COPILOT = "doctor_copilot"


class MessageSender(StrEnum):
    """Message senders for conversation records."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"


class RiskLevel(StrEnum):
    """Medication safety and insight risk levels."""

    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class GraphNodeType(StrEnum):
    """Knowledge graph node categories."""

    DISEASE = "disease"
    SYMPTOM = "symptom"
    MEDICATION = "medication"
    LAB_FINDING = "lab_finding"
    ALLERGY = "allergy"
    PROCEDURE = "procedure"


class GraphRelationshipType(StrEnum):
    """Knowledge graph relationship categories."""

    CAUSES = "causes"
    ASSOCIATED_WITH = "associated_with"
    TREATED_BY = "treated_by"
    OBSERVED_IN = "observed_in"
    RELATED_TO = "related_to"

