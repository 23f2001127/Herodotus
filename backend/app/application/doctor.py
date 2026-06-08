"""Doctor dashboard application logic."""

from uuid import UUID
from typing import Any

from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.infrastructure.database.models import (
    Patient, User, Diagnosis, Medication, Visit, LabResult, PatientDoctorAccess
)
from app.schemas.patient import PatientOverview, PatientTimeline, TimelineEvent, PatientLabHistory, LabTrend, LabTrendItem


async def get_doctor_patients(session: AsyncSession, doctor_id: UUID) -> list[PatientOverview]:
    """Get all patients that the doctor has access to."""
    stmt = (
        select(Patient)
        .join(PatientDoctorAccess, PatientDoctorAccess.patient_id == Patient.id)
        .join(User, User.id == Patient.user_id)
        .where(
            PatientDoctorAccess.doctor_id == doctor_id,
            PatientDoctorAccess.revoked_at == None
        )
    )
    result = await session.execute(stmt)
    patients = result.scalars().all()
    
    overviews = []
    for p in patients:
        overviews.append(PatientOverview(
            id=p.id,
            email=p.user.email,
            full_name=None, # Placeholder
            last_visit_at=None, # Placeholder
            status="active"
        ))
    return overviews


async def get_patient_timeline(session: AsyncSession, patient_id: UUID) -> PatientTimeline:
    """Aggregate all patient events into a chronological timeline."""
    events = []
    
    # 1. Diagnoses
    diag_stmt = select(Diagnosis).where(Diagnosis.patient_id == patient_id)
    diag_res = await session.execute(diag_stmt)
    for d in diag_res.scalars().all():
        if d.onset_date:
            events.append(TimelineEvent(
                event_type="diagnosis",
                date=d.onset_date,
                title=f"Diagnosis: {d.name}",
                description=f"Status: {d.status}",
                status=d.status
            ))
            
    # 2. Medications
    med_stmt = select(Medication).where(Medication.patient_id == patient_id)
    med_res = await session.execute(med_stmt)
    for m in med_res.scalars().all():
        if m.started_at:
            events.append(TimelineEvent(
                event_type="medication",
                date=m.started_at,
                title=f"Medication Started: {m.name}",
                description=f"Dose: {m.dose}, Freq: {m.frequency}"
            ))
            
    # 3. Visits
    visit_stmt = select(Visit).where(Visit.patient_id == patient_id)
    visit_res = await session.execute(visit_stmt)
    for v in visit_res.scalars().all():
        if v.started_at:
            events.append(TimelineEvent(
                event_type="visit",
                date=v.started_at,
                title=f"Clinic Visit: {v.visit_type}",
                description=v.summary or v.reason
            ))
            
    # Sort by date descending
    events.sort(key=lambda x: x.date, reverse=True)
    
    return PatientTimeline(patient_id=patient_id, events=events)


async def get_patient_lab_history(session: AsyncSession, patient_id: UUID) -> PatientLabHistory:
    """Retrieve and group lab results for trend analysis."""
    stmt = select(LabResult).where(LabResult.patient_id == patient_id).order_by(LabResult.collected_at)
    result = await session.execute(stmt)
    labs = result.scalars().all()
    
    trends_map: dict[str, list[LabTrendItem]] = {}
    for lab in labs:
        if not lab.collected_at or lab.value_numeric is None:
            continue
            
        if lab.test_name not in trends_map:
            trends_map[lab.test_name] = []
            
        trends_map[lab.test_name].append(LabTrendItem(
            date=lab.collected_at,
            value=lab.value_numeric,
            unit=lab.unit
        ))
        
    trends = [
        LabTrend(test_name=name, items=items)
        for name, items in trends_map.items()
    ]
    
    return PatientLabHistory(patient_id=patient_id, trends=trends)
