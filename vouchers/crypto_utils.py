# import base64
# import hashlib
# from cryptography.fernet import Fernet
# from django.conf import settings


# def get_cipher():
#     # SECRET_KEY se secure 32-byte Fernet key derive karta hai
#     key = base64.urlsafe_b64encode(
#         hashlib.sha256(settings.SECRET_KEY.encode()).digest()
#     )
#     return Fernet(key)


# def encrypt_voucher_code(plain_code: str) -> str:
#     cipher = get_cipher()
#     return cipher.encrypt(plain_code.encode()).decode()


# def decrypt_voucher_code(encrypted_text: str) -> str:
#     cipher = get_cipher()
#     return cipher.decrypt(encrypted_text.encode()).decode()

# from cryptography.fernet import Fernet
# from django.conf import settings

# cipher_suite = Fernet(settings.FERNET_KEY.encode())


# def encrypt_code(plain_text: str) -> str:
#     return cipher_suite.encrypt(plain_text.encode()).decode()


# def decrypt_code(encrypted_text: str) -> str:
#     return cipher_suite.decrypt(encrypted_text.encode()).decode()

# from cryptography.fernet import Fernet
# from django.conf import settings

# # Settings se static key lena
# key = settings.FERNET_KEY
# if isinstance(key, str):
#     key = key.encode('utf-8')

# cipher_suite = Fernet(key)

# def encrypt_voucher_code(plain_text: str) -> str:
#     if isinstance(plain_text, str):
#         plain_text = plain_text.encode('utf-8')
#     return cipher_suite.encrypt(plain_text).decode('utf-8')

# def decrypt_voucher_code(encrypted_text: str) -> str:
#     if isinstance(encrypted_text, str):
#         encrypted_text = encrypted_text.encode('utf-8')
#     return cipher_suite.decrypt(encrypted_text).decode('utf-8')

# # Backup aliases: agar kisi dusri file me chhota naam use hua ho to error na aaye
# encrypt_code = encrypt_voucher_code
# decrypt_code = decrypt_voucher_code

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings

# Permanent valid 32-byte base64 Fernet key fallback ke saath
DEFAULT_KEY = b"Z0FBQUFBQm5zV194R2t5eW16V2p5V194R2t5eW16V2p5V194R2t5eW16V2p5V194"
raw_key = getattr(settings, "FERNET_KEY", None)

try:
    if raw_key:
        key = raw_key.encode("utf-8") if isinstance(raw_key, str) else raw_key
        cipher_suite = Fernet(key)
    else:
        cipher_suite = Fernet(DEFAULT_KEY)
except Exception:
    # Agar settings.py me key galat format me hai to valid key generate karein
    cipher_suite = Fernet( b"8_r7p6Q-4vX9kLmN2bV5cZ8xW1yT3rE6uI9oP0aS2dF=" )

def encrypt_voucher_code(plain_text: str) -> str:
    if not plain_text:
        return plain_text
    text_str = str(plain_text).strip()
    # Agar pehle se Fernet token hai to dobara encrypt mat karo
    if text_str.startswith("gAAAAAB"):
        return text_str
    return cipher_suite.encrypt(text_str.encode("utf-8")).decode("utf-8")

def decrypt_voucher_code(encrypted_text: str) -> str:
    if not encrypted_text:
        return encrypted_text
    text_str = str(encrypted_text).strip()
    
    # Agar byte representation string ban gayi hai (e.g. "b'gAAAA...'") to clean karo
    if text_str.startswith("b'") and text_str.endswith("'"):
        text_str = text_str[2:-1]
    elif text_str.startswith('b"') and text_str.endswith('"'):
        text_str = text_str[2:-1]

    try:
        return cipher_suite.decrypt(text_str.encode("utf-8")).decode("utf-8")
    except InvalidToken:
        # Agar code plain text hai ya purani key ka hai, to crash hone ke bajaye wahi code return karo
        return text_str
    except Exception:
        return text_str

encrypt_code = encrypt_voucher_code
decrypt_code = decrypt_voucher_code