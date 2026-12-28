
from datetime import date


def validate_required_text(value, field_name, max_length=200):
    """Validate a required text field."""
    if value is None:
        raise ValueError(f"{field_name} is required.")

    value = str(value).strip()

    if not value:
        raise ValueError(f"{field_name} cannot be empty.")

    if len(value) > max_length:
        raise ValueError(
            f"{field_name} cannot exceed {max_length} characters."
        )

    return value


def validate_optional_text(value, field_name, max_length=1000):
    """Validate an optional text field."""
    if value is None:
        return ""

    value = str(value).strip()

    if len(value) > max_length:
        raise ValueError(
            f"{field_name} cannot exceed {max_length} characters."
        )

    return value


def validate_positive_integer(value, field_name):
    """Validate an integer greater than zero."""
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a positive integer.")

    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a valid integer.")

    if str(value).strip() != str(number):
        raise ValueError(f"{field_name} must be a whole number.")

    if number <= 0:
        raise ValueError(f"{field_name} must be greater than zero.")

    return number


def validate_non_negative_number(value, field_name):
    """Validate a number greater than or equal to zero."""
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a non-negative number.")

    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a valid number.")

    if number < 0:
        raise ValueError(f"{field_name} cannot be negative.")

    return number


def validate_choice(value, field_name, allowed_values):
    """Check whether a value belongs to an allowed set."""
    if value not in allowed_values:
        raise ValueError(
            f"Invalid {field_name}. Choose one of: "
            f"{', '.join(map(str, allowed_values))}."
        )

    return value


def validate_date(value, field_name):
    """Validate a date in YYYY-MM-DD format."""
    if isinstance(value, date):
        return value

    try:
        return date.fromisoformat(str(value))
    except (TypeError, ValueError):
        raise ValueError(
            f"{field_name} must be a valid date in YYYY-MM-DD format."
        )
