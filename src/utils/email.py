from email_validator import EmailNotValidError, validate_email

from utils.exceptions import DomainError


def normalize_email(email: str) -> str:
    try:
        valid = validate_email(email, check_deliverability=False)
        return valid.normalized.lower()
    except EmailNotValidError as e:
        raise DomainError(str(e)) from e
