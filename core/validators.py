# apps/core/validators.py
import re
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator

class ComplexPasswordValidator:
    def validate(self, password, user=None):
        # Example: at least 8 chars, 1 digit, 1 uppercase, 1 special char
        if len(password) < 8:
            raise ValidationError("Password must be at least 8 characters long.")
        if not re.search(r"\d", password):
            raise ValidationError("Password must contain at least one digit.")
        if not re.search(r"[A-Z]", password):
            raise ValidationError("Password must contain at least one uppercase letter.")
        if not re.search(r"[!@#$%^&*]", password):
            raise ValidationError("Password must contain at least one special character.")

    def get_help_text(self):
        return "Your password must be at least 8 characters long and contain a digit, an uppercase letter, and a special character."




def validate_kenyan_phone(value):
    """Validate Kenyan phone number format."""
    phone_regex = r'^(\+254|0)[17]\d{8}$'
    if not re.match(phone_regex, value):
        raise ValidationError('Enter a valid Kenyan phone number.')


def validate_national_id(value):
    """Validate Kenyan National ID format."""
    id_regex = r'^\d{6,8}$'
    if not re.match(id_regex, value):
        raise ValidationError('Enter a valid National ID number.')


def validate_year_of_birth(value):
    """Validate reasonable year of birth."""
    from django.utils import timezone
    current_year = timezone.now().year
    if value < 1900 or value > current_year - 18:
        raise ValidationError(f'Enter a valid year between 1900 and {current_year - 18}')


def validate_coordinates(lat, lon):
    """Validate GPS coordinates are within Kenya."""
    # Kenya boundaries
    if not (-5.0 <= lat <= 5.0):
        raise ValidationError('Latitude must be within Kenya boundaries (-5.0 to 5.0)')
    if not (33.0 <= lon <= 42.0):
        raise ValidationError('Longitude must be within Kenya boundaries (33.0 to 42.0)')


phone_validator = RegexValidator(
    regex=r'^(\+254|0)[17]\d{8}$',
    message='Enter a valid Kenyan phone number (e.g., 0712345678 or +254712345678)'
)

