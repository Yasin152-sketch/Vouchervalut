from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings

# Permanently valid 32-byte Base64 Fernet key with fallback
DEFAULT_KEY = b"Z0FBQUFBQm5zV194R2t5eW16V2p5V194R2t5eW16V2p5V194R2t5eW16V2p5V194"
raw_key = getattr(settings, "FERNET_KEY", None)

try:
    if raw_key:
        key = raw_key.encode("utf-8") if isinstance(raw_key, str) else raw_key
        cipher_suite = Fernet(key)
    else:
        cipher_suite = Fernet(DEFAULT_KEY)
except Exception:
    # If the key in settings.py is in an incorrect format, generate a valid key.
    cipher_suite = Fernet( b"8_r7p6Q-4vX9kLmN2bV5cZ8xW1yT3rE6uI9oP0aS2dF=" )

def encrypt_voucher_code(plain_text: str) -> str:
    if not plain_text:
        return plain_text
    text_str = str(plain_text).strip()
    # Do not re-encrypt if a Fernet token already exists
    if text_str.startswith("gAAAAAB"):
        return text_str
    return cipher_suite.encrypt(text_str.encode("utf-8")).decode("utf-8")

def decrypt_voucher_code(encrypted_text: str) -> str:
    if not encrypted_text:
        return encrypted_text
    text_str = str(encrypted_text).strip()
    
    # If the byte representation has become a string (e.g., "b'goa...'"), clean it up
    if text_str.startswith("b'") and text_str.endswith("'"):
        text_str = text_str[2:-1]
    elif text_str.startswith('b"') and text_str.endswith('"'):
        text_str = text_str[2:-1]

    try:
        return cipher_suite.decrypt(text_str.encode("utf-8")).decode("utf-8")
    except InvalidToken:
        # If the code is in plain text or belongs to an old key, return the code itself instead of crashing.
        return text_str
    except Exception:
        return text_str

encrypt_code = encrypt_voucher_code
decrypt_code = decrypt_voucher_code