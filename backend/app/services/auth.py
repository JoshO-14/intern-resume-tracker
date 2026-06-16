"""
services/auth.py — Password hashing and JWT token utilities.

This file contains the core security logic. It is intentionally separate from
the router so the same functions can be reused anywhere without importing HTTP concerns.
"""

import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt

# These values come from environment variables so they are never hardcoded in source code.
# SECRET_KEY must be a long random string — used to sign JWTs. If leaked, tokens can be forged.
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-in-production")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# Number of iterations for PBKDF2 — NIST recommends at least 210,000 for SHA-256.
# More iterations = slower to compute = harder to brute-force if the database is leaked.
_PBKDF2_ITERATIONS = 260_000


def hash_password(plain_password: str) -> str:
    """
    Hash a password using PBKDF2-HMAC-SHA256 (built into Python's hashlib).

    A random salt is generated for each password so that two users with the
    same password produce different hashes — this prevents attackers from using
    precomputed "rainbow tables" to crack multiple passwords at once.

    The result is stored as "salt$hash" so we can retrieve both at verify time.
    """
    salt = secrets.token_hex(16)  # 16 random bytes, stored as a hex string
    key = hashlib.pbkdf2_hmac(
        "sha256",
        plain_password.encode("utf-8"),
        salt.encode("utf-8"),
        _PBKDF2_ITERATIONS,
    )
    return f"{salt}${key.hex()}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Re-hash the plain password with the same salt and compare to the stored hash.
    Uses hmac.compare_digest to prevent timing attacks.
    """
    try:
        salt, stored_key = hashed_password.split("$", 1)
    except ValueError:
        return False  # malformed hash in DB

    key = hashlib.pbkdf2_hmac(
        "sha256",
        plain_password.encode("utf-8"),
        salt.encode("utf-8"),
        _PBKDF2_ITERATIONS,
    )
    # compare_digest prevents timing attacks by always taking the same amount of time
    return hmac.compare_digest(key.hex(), stored_key)


def create_access_token(data: dict) -> str:
    """
    Create a signed JWT containing the given data (typically {"sub": user_id}).

    The token encodes:
      - the payload (user id, expiry time)
      - a signature created with SECRET_KEY so the server can verify authenticity

    Anyone can READ the payload (it's base64, not encrypted), but they cannot
    MODIFY it without invalidating the signature.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode["exp"] = expire  # 'exp' is the standard JWT expiry claim
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    """
    Decode and verify a JWT. Returns the payload dict, or None if the token
    is invalid, tampered with, or expired.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
