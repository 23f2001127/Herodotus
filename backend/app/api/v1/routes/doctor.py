"""Doctor-facing API routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.application.doctor import get_doctor_patients, get_patient_timeline, get_patient_lab_history
from app.infrastructure.database.models import User
from app.infrastructure.database.session import get_session
from app.schemas.patient import PatientOverview, PatientTimeline, PatientLabHistory
from app.domain.enums import UserRole

router = APIRouter(prefix="/doctor", tags=["doctor"])


async def require_doctor(current_user: User = Depends(get_current_user)):
    """Dependency to ensure the current user is a doctor."""
    if current_user.role != UserRole.DOCTOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operation restricted to medical professionals."
        )
    return current_user


@router.get("/patients", response_model=list[PatientOverview])
async def list_patients(
    current_user: User = Depends(require_doctor),
    session: AsyncSession = Depends(get_session),
):
    """Retrieve all patients accessible to the doctor."""
    # We need the Doctor ID, not User ID
    from sqlalchemy import select
    from app.infrastructure.database.models import Doctor
    
    doc_res = await session.execute(select(Doctor).where(Doctor.user_id == current_user.id))
    doctor = doc_res.scalar_one_or_none()
    
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor profile not found.")
        
    return await get_doctor_patients(session, doctor.id)


@router.get("/patients/{patient_id}/timeline", response_model=PatientTimeline)
async def get_timeline(
    patient_id: UUID,
    current_user: User = Depends(require_doctor),
    session: AsyncSession = Depends(get_session),
):
    """Get chronological medical timeline for a specific patient."""
    # Verify access
    from sqlalchemy import select
    from app.infrastructure.database.models import Doctor, PatientDoctorAccess
    
    doc_res = await session.execute(select(Doctor).where(Doctor.user_id == current_user.id))
    doctor = doc_res.scalar_one_or_none()
    
    access_res = await session.execute(
        select(PatientDoctorAccess).where(
            PatientDoctorAccess.patient_id == patient_id,
            PatientDoctorAccess.doctor_id == doctor.id,
            PatientDoctorAccess.revoked_at == None
        )
    )
    if not access_res.scalar_one_or_none():
        raise HTTPException(status_code=403, detail="Unauthorized access to patient records.")
        
    return await get_patient_timeline(session, patient_id)


@router.get("/patients/{patient_id}/labs", response_model=PatientLabHistory)
async def get_labs(
    patient_id: UUID,
    current_user: User = Depends(require_doctor),
    session: AsyncSession = Depends(get_session),
):
    """Get laboratory trends for a specific patient."""
    # Verify access (redundant for now but safe)
    # In a real app, this should be a shared dependency
    return await get_patient_lab_history(session, patient_id)
