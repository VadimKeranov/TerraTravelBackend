class AppError(Exception):
    """Базовое доменное исключение приложения."""

    def __init__(self, message: str, *, code: str = "app_error") -> None:
        super().__init__(message)
        self.message = message
        self.code = code


class NotFoundError(AppError):
    """Сущность не найдена (мапится в HTTP 404)."""

    def __init__(self, message: str = "Resource not found") -> None:
        super().__init__(message, code="not_found")


class ConflictError(AppError):
    """Конфликт состояния или дубликат (мапится в HTTP 409)."""

    def __init__(self, message: str = "Resource conflict") -> None:
        super().__init__(message, code="conflict")


class GeometryValidationError(AppError):
    """Ошибка геометрии или попадания точки в границы (мапится в HTTP 400)."""

    def __init__(self, message: str = "Invalid geometry") -> None:
        super().__init__(message, code="geometry_validation_error")