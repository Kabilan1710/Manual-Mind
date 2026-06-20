"""JWT Authentication — bcrypt password hashing, HS256 tokens, refresh tokens."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
from base64 import urlsafe_b64decode, urlsafe_b64encode
from typing import Any


# ── Password hashing (bcrypt-like using PBKDF2) ──────────────────────────────

def _hash_password(password: str, salt: bytes | None = None) -> str:
    if salt is None:
        salt = os.urandom(16)
    key = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 260000)
    return urlsafe_b64encode(salt + key).decode()


def verify_password(password: str, hashed: str) -> bool:
    try:
        raw = urlsafe_b64decode(hashed.encode())
        salt, _ = raw[:16], raw[16:]
        expected = _hash_password(password, salt)
        return hmac.compare_digest(hashed, expected)
    except Exception:
        return False


def hash_password(password: str) -> str:
    return _hash_password(password)


# ── JWT (pure stdlib, HS256) ─────────────────────────────────────────────────

def _b64_encode(data: bytes) -> str:
    return urlsafe_b64encode(data).rstrip(b"=").decode()


def _b64_decode(s: str) -> bytes:
    pad = 4 - len(s) % 4
    return urlsafe_b64decode(s + "=" * pad)


def _sign(header_b64: str, payload_b64: str, secret: str) -> str:
    msg = f"{header_b64}.{payload_b64}".encode()
    sig = hmac.new(secret.encode(), msg, hashlib.sha256).digest()
    return _b64_encode(sig)


def create_access_token(payload: dict[str, Any], secret: str,
                         expires_in: int = 3600) -> str:
    header = _b64_encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    data = {**payload, "exp": int(time.time()) + expires_in, "iat": int(time.time())}
    body = _b64_encode(json.dumps(data).encode())
    sig = _sign(header, body, secret)
    return f"{header}.{body}.{sig}"


def create_refresh_token(user_id: int, secret: str,
                          expires_in: int = 604800) -> str:
    return create_access_token({"sub": str(user_id), "type": "refresh"},
                                secret, expires_in)


def decode_token(token: str, secret: str) -> dict[str, Any] | None:
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return None
        header_b64, payload_b64, sig = parts
        expected_sig = _sign(header_b64, payload_b64, secret)
        if not hmac.compare_digest(sig, expected_sig):
            return None
        data = json.loads(_b64_decode(payload_b64))
        if data.get("exp", 0) < time.time():
            return None
        return data
    except Exception:
        return None
