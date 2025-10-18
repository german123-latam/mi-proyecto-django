# autenticacion/validators.py

from django.core.exceptions import ValidationError
import re

class UppercaseValidator:
    """Valida que la contraseña contenga al menos una letra mayúscula."""
    def validate(self, password, user=None):
        if not re.findall('[A-Z]', password):
            raise ValidationError(
                ("La contraseña debe contener al menos una letra mayúscula."),
                code='password_no_upper',
            )

    def get_help_text(self):
        return ("Tu contraseña debe contener al menos una letra mayúscula.")

class LowercaseValidator:
    """Valida que la contraseña contenga al menos una letra minúscula."""
    def validate(self, password, user=None):
        if not re.findall('[a-z]', password):
            raise ValidationError(
                ("La contraseña debe contener al menos una letra minúscula."),
                code='password_no_lower',
            )

    def get_help_text(self):
        return ("Tu contraseña debe contener al menos una letra minúscula.")

class SymbolValidator:
    """Valida que la contraseña contenga al menos un símbolo."""
    def validate(self, password, user=None):
        if not re.findall('[!@#$%^&*(),.?":{}|<>]', password):
            raise ValidationError(
                ("La contraseña debe contener al menos un símbolo."),
                code='password_no_symbol',
            )

    def get_help_text(self):
        return ("Tu contraseña debe contener al menos un símbolo como !@#$%...")