"""
Serializers and custom exceptions for validation and response formatting.
"""
import json


class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass


class NotFoundError(Exception):
    """Custom exception for resource not found"""
    pass


class BusinessRuleError(Exception):
    """Custom exception for business rule violations"""
    pass


def parse_json(request_str):
    """Parse a JSON string and return the dictionary"""
    try:
        return json.loads(request_str)
    except (json.JSONDecodeError, TypeError) as e:
        raise ValidationError(f"Invalid JSON format: {str(e)}")


def format_response(data):
    """Format data as JSON string response"""
    return json.dumps(data, indent=2, default=str)


def validate_required_fields(data, required_fields):
    """Validate that all required fields are present"""
    missing = [field for field in required_fields if field not in data]
    if missing:
        raise ValidationError(f"Missing required fields: {', '.join(missing)}")


def validate_string_length(value, field_name, max_length):
    """Validate non-empty string type and length"""
    if not isinstance(value, str):
        raise ValidationError(f"{field_name} must be a string")
    if not value.strip():
        raise ValidationError(f"{field_name} cannot be empty")
    if len(value) > max_length:
        raise ValidationError(f"{field_name} can be max {max_length} characters")


def validate_unique(entity_list, field_name, value, exclude_id=None):
    """Validate uniqueness of a field"""
    for entity in entity_list:
        if entity.get(field_name) == value:
            if exclude_id and entity.get('id') == exclude_id:
                continue
            raise ValidationError(f"{field_name} must be unique")
