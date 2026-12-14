import os
import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken


SESSION_TIMEOUT = 1800


def get_cipher():

    secret_key = os.environ.get("COMA_SECRET_KEY")

    if not secret_key:

        from flask import current_app

        secret_key = current_app.secret_key

    if isinstance(secret_key, str):

        secret_key = secret_key.encode("utf-8")

    derived_key = hashlib.sha256(
        b"coma-api-session-v1:" + secret_key
    ).digest()

    encryption_key = base64.urlsafe_b64encode(
        derived_key
    )

    return Fernet(encryption_key)


def encrypt_api_key(api_key):

    cipher = get_cipher()

    return cipher.encrypt(
        api_key.encode("utf-8")
    ).decode("utf-8")


def decrypt_api_key(encrypted_key):

    if not encrypted_key:
        return None

    try:

        cipher = get_cipher()

        return cipher.decrypt(
            encrypted_key.encode("utf-8"),
            ttl=SESSION_TIMEOUT
        ).decode("utf-8")

    except (InvalidToken, ValueError, TypeError):

        return None