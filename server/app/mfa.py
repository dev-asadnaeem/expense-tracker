import base64
import io
import os
import pyotp
import qrcode
from cryptography.fernet import Fernet


def _get_fernet() -> Fernet:
    """Return a Fernet instance configured from MFA_ENCRYPTION_KEY."""
    key = os.getenv("MFA_ENCRYPTION_KEY")
    if not key:
        raise RuntimeError("MFA_ENCRYPTION_KEY environment variable must be set.")
    return Fernet(key.encode() if isinstance(key, str) else key)


def check_mfa_key() -> None:
    """Raise a clear error, without showing the key, if MFA_ENCRYPTION_KEY is unusable."""
    try:
        _get_fernet()
    except ValueError:
        raise RuntimeError("MFA_ENCRYPTION_KEY is not a valid Fernet key.") from None


def generate_totp_secret() -> str:
    """Generate a new random Base32 TOTP secret."""
    return pyotp.random_base32()


def encrypt_mfa_secret(secret: str) -> str:
    """Encrypt a TOTP secret for storage at rest."""
    return _get_fernet().encrypt(secret.encode()).decode()


def decrypt_mfa_secret(encrypted_secret: str) -> str:
    """Decrypt a stored TOTP secret."""
    return _get_fernet().decrypt(encrypted_secret.encode()).decode()


def get_totp_uri(email: str, secret: str) -> str:
    """Build an otpauth:// provisioning URI for authenticator apps."""
    return pyotp.TOTP(secret).provisioning_uri(name=email, issuer_name="Expense Tracker")


def generate_qr_data_uri(uri: str) -> str:
    """Generate a base64-encoded PNG data URI for a provisioning URI."""
    img = qrcode.make(uri)
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def verify_totp_code(secret: str, code: str) -> bool:
    """Verify a 6-digit TOTP code against the secret."""
    if not code or not code.isdigit() or len(code) != 6:
        return False
    return pyotp.TOTP(secret).verify(code, valid_window=1)
