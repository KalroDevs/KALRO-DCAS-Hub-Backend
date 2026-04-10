# apps/core/encryption.py
import base64
import os
from cryptography.fernet import Fernet
from django.conf import settings


class DataEncryption:
    """Handle encryption/decryption of sensitive data."""
    
    def __init__(self):
        self.key = self._get_key()
        self.cipher = Fernet(self.key)
    
    def _get_key(self):
        """Get encryption key from settings or environment."""
        key = getattr(settings, 'ENCRYPTION_KEY', None)
        if not key:
            key = os.environ.get('ENCRYPTION_KEY')
        if not key:
            key = Fernet.generate_key()
        if isinstance(key, str):
            key = key.encode()
        return key
    
    def encrypt(self, data: str) -> bytes:
        """Encrypt string data."""
        if not data:
            return None
        return self.cipher.encrypt(data.encode())
    
    def decrypt(self, encrypted_data: bytes) -> str:
        """Decrypt bytes to string."""
        if not encrypted_data:
            return None
        return self.cipher.decrypt(encrypted_data).decode()
    
    def encrypt_dict(self, data: dict) -> dict:
        """Encrypt dictionary values."""
        encrypted = {}
        for key, value in data.items():
            if isinstance(value, str):
                encrypted[key] = self.encrypt(value)
            else:
                encrypted[key] = value
        return encrypted


class PhoneNumberEncryption(DataEncryption):
    """Specialized encryption for phone numbers."""
    
    def mask_for_logging(self, phone_number: str) -> str:
        """Return masked version for audit logs."""
        if len(phone_number) > 4:
            return f"{'*' * (len(phone_number) - 4)}{phone_number[-4:]}"
        return "***"
    
    def format_kenyan_number(self, phone_number: str) -> str:
        """Format phone number to Kenyan standard."""
        phone = phone_number.strip().replace(' ', '').replace('-', '')
        if phone.startswith('0'):
            phone = '+254' + phone[1:]
        elif phone.startswith('7') or phone.startswith('1'):
            phone = '+254' + phone
        elif not phone.startswith('+'):
            phone = '+254' + phone
        return phone