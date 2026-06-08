"""Pydantic schemas for patient data used in dashboards."""

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PatientBase(BaseModel):
    date_of_birth: date | None = None
    sex_at_birth: str | None = None


class PatientRead(PatientBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    profile_completeness_score: Decimal


class PatientOverview(BaseModel):
    """Summary of patient for the doctor's patient list."""
    id: UUID
    email: str
    full_name: str | None = None
    last_visit_at: datetime | None = None
    status: str


class TimelineEvent(BaseModel):
    """Generic event for the patient timeline."""
    event_type: str # 'diagnosis', 'medication', 'visit', 'lab_result'
    date: datetime | date
    title: str
    description: str | None = None
    severity: str | None = None
    status: str | None = None


class PatientTimeline(BaseModel):
    patient_id: UUID
    events: list[TimelineEvent]


class LabTrendItem(BaseModel):
    date: datetime
    value: Decimal
    unit: str | None


class LabTrend(BaseModel):
    test_name: str
    items: list[LabTrendItem]


class PatientLabHistory(BaseModel):
    patient_id: UUID
    trends: list[LabTrend]
