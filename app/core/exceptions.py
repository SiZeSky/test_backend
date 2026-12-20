from typing import Any


class AppError(Exception):
    """Base class for all domain/application errors."""

    status_code: int = 500
    code: str = "internal_error"
    message: str = "Internal server error"

    def __init__(self, message: str | None = None, details: Any = None) -> None:
        super().__init__(message or self.message)
        if message:
            self.message = message
        self.details = details


class BadRequestError(AppError):
    status_code = 400
    code = "bad_request"
    message = "Bad request"


class UnauthorizedError(AppError):
    status_code = 401
    code = "unauthorized"
    message = "Unauthorized"


class ForbiddenError(AppError):
    status_code = 403
    code = "forbidden"
    message = "Forbidden"


class NotFoundError(AppError):
    status_code = 404
    code = "not_found"
    message = "Resource not found"


class ConflictError(AppError):
    status_code = 409
    code = "conflict"
    message = "Conflict"


class ExternalServiceError(AppError):
    status_code = 502
    code = "external_service_error"
    message = "External service error"


# --- Domain-specific exceptions ---

class UserNotFound(NotFoundError):
    code = "user_not_found"
    message = "User not found"


class DoctorNotFound(NotFoundError):
    code = "doctor_not_found"
    message = "Doctor not found"


class PatientNotFound(NotFoundError):
    code = "patient_not_found"
    message = "Patient not found"


class AppointmentNotFound(NotFoundError):
    code = "appointment_not_found"
    message = "Appointment not found"


class MedicalRecordNotFound(NotFoundError):
    code = "medical_record_not_found"
    message = "Medical record not found"


class DocumentNotFound(NotFoundError):
    code = "document_not_found"
    message = "Document not found"


class EmailAlreadyExists(ConflictError):
    code = "email_already_exists"
    message = "User with this email already exists"


class InvalidCredentials(UnauthorizedError):
    code = "invalid_credentials"
    message = "Incorrect email or password"


class InvalidAppointmentTime(BadRequestError):
    code = "invalid_appointment_time"
    message = "Appointment end time must be after start time"


class AppointmentTimeConflict(ConflictError):
    code = "appointment_time_conflict"
    message = "The doctor already has an appointment overlapping this time slot"
