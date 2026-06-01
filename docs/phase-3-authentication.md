# Phase 3 Authentication and Authorization

Phase 3 adds the platform authentication foundation and reusable authorization dependencies for later patient and doctor workflows.

## Delivered Scope

- Registration, login, refresh, and logout routes under `/api/v1/auth`.
- Argon2id password hashing through `pwdlib`.
- JWT access tokens with configurable expiration.
- Opaque refresh tokens stored server-side as SHA-256 hashes.
- Refresh-token rotation and revocation.
- Role-aware dependencies for patient, doctor, and admin checks.
- Patient access authorization dependency for patient-scoped resources.
- Audit logging service foundation.
- Alembic migration for `refresh_tokens`.
- Tests for auth route contracts and security helpers.

## Auth Endpoints

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`

## Security Notes

- Passwords are never stored directly.
- Refresh tokens are never stored directly.
- Access tokens are short-lived bearer tokens.
- Disabled users cannot authenticate or use existing access tokens.
- Patient-scoped routes must use `authorize_patient_access` once implemented.

## Intentional Deferrals

- MFA enrollment and verification remain future work.
- Email verification remains future work.
- Rate limiting is planned for a later security hardening pass.
- Frontend auth screens are part of the frontend phases.

