"""Shared API dependencies for authentication and authorization."""

from typing import Annotated
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.auth import user_id_from_claims
from app.core.config import Settings, get_settings
from app.core.security import decode_access_token
from app.domain.enums import UserRole, UserStatus
from app.infrastructure.database.models import Doctor, Patient, PatientDoctorAccess, User
from app.infrastructure.database.session import get_session

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> User:
    """Return the authenticated active user from a bearer token."""
    try:
        claims = decode_access_token(token, settings)
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid access token.") from exc

    if claims.get("type") != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid access token.")

    user = await session.get(User, user_id_from_claims(claims))
    if not user or user.status == UserStatus.DISABLED:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Inactive or missing user.")
    return user


def require_roles(*roles: UserRole):
    """Create a dependency that allows only the requested roles."""

    async def dependency(current_user: Annotated[User, Depends(get_current_user)]) -> User:
        if current_user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role.")
        return current_user

    return dependency


async def get_current_patient(
    current_user: Annotated[User, Depends(require_roles(UserRole.PATIENT))],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> Patient:
    """Return the patient profile for the current patient user."""
    patient = await session.scalar(select(Patient).where(Patient.user_id == current_user.id))
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient profile not found.")
    return patient


async def get_current_doctor(
    current_user: Annotated[User, Depends(require_roles(UserRole.DOCTOR))],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> Doctor:
    """Return the doctor profile for the current doctor user."""
    doctor = await session.scalar(select(Doctor).where(Doctor.user_id == current_user.id))
    if not doctor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Doctor profile not found.")
    return doctor


async def authorize_patient_access(
    patient_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UUID:
    """Authorize access to a patient-scoped resource and return the patient ID."""
    if current_user.role == UserRole.ADMIN:
        return patient_id

    if current_user.role == UserRole.PATIENT:
        patient = await session.scalar(select(Patient).where(Patient.user_id == current_user.id))
        if patient and patient.id == patient_id:
            return patient_id

    if current_user.role == UserRole.DOCTOR:
        doctor = await session.scalar(select(Doctor).where(Doctor.user_id == current_user.id))
        if doctor:
            grant = await session.scalar(
                select(PatientDoctorAccess).where(
                    PatientDoctorAccess.patient_id == patient_id,
                    PatientDoctorAccess.doctor_id == doctor.id,
                    PatientDoctorAccess.revoked_at.is_(None),
                )
            )
            if grant:
                return patient_id

    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this patient.")
