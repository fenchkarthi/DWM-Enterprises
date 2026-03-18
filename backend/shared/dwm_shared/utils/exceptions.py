from typing import Optional

class DWMException(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code

class VersionConflictError(DWMException):
    def __init__(self, expected: int, actual: int):
        super().__init__(
            "VERSION_CONFLICT",
            f"Version conflict: expected {expected}, got {actual}. Refresh and retry.",
            409
        )

class OwnershipGapError(DWMException):
    def __init__(self, position_id: str, context: dict):
        super().__init__(
            "OWNERSHIP_GAP",
            f"No active assignment found for position {position_id} with context {context}",
            422
        )

class AmbiguousOwnershipError(DWMException):
    def __init__(self, position_id: str, candidates: list):
        super().__init__(
            "AMBIGUOUS_ASSIGNMENT",
            f"Multiple active assignments for {position_id}. Set primary_flag=True on one.", 
            422
        )

class ValidationError(DWMException):
    def __init__(self, errors: list[dict]):
        super().__init__("VALIDATION_FAILED", "Validation failed", 422)
        self.errors = errors

class ActivationBlockedError(DWMException):
    def __init__(self, blocking_count: int):
        super().__init__(
            "ACTIVATION_BLOCKED",
            f"{blocking_count} blocking impact(s) must be resolved before activation.", 
            422
        )

class NotFoundError(DWMException):
    def __init__(self, entity: str, id: str):
        super().__init__("NOT_FOUND", f"{entity} with id {id} not found.", 404)

class ForbiddenError(DWMException):
    def __init__(self, message: str = "Permission denied"):
        super().__init__("FORBIDDEN", message, 403)

class ConflictError(DWMException):
    def __init__(self, message: str = "Resource conflict"):
        super().__init__("CONFLICT", message, 409)
