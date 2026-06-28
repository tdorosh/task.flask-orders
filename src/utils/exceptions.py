class DomainError(Exception):
    def __init__(self, message: str, code: int = 400):
        self.message = message
        self.code = code
        super().__init__(message)


class NotFoundError(DomainError):
    def __init__(self, message: str):
        super().__init__(message, code=404)


class ConflictError(DomainError):
    def __init__(self, message: str):
        super().__init__(message, code=409)


class ForbiddenError(DomainError):
    def __init__(self, message: str):
        super().__init__(message, code=403)


class UnauthorizedError(DomainError):
    def __init__(self, message: str):
        super().__init__(message, code=401)
