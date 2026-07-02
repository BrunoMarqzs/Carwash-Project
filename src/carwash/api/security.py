from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from typing import Callable

from fastapi import Depends, Header, HTTPException

from carwash.config import get_required_setting

SECRET_KEY = get_required_setting("CARWASH_SECRET_KEY")
TOKEN_TTL_SECONDS = 60 * 60 * 8


def create_access_token(user_id: str, role: str) -> str:
    payload = {
        "user_id": user_id,
        "role": role,
        "exp": int(time.time()) + TOKEN_TTL_SECONDS,
    }
    payload_json = json.dumps(payload, separators=(",", ":"), sort_keys=True)
    payload_b64 = _b64_encode(payload_json.encode("utf-8"))
    signature = _sign(payload_b64)
    return f"{payload_b64}.{signature}"


def get_current_user(authorization: str = Header(default="")) -> dict:
    prefix = "Bearer "

    if not authorization.startswith(prefix):
        raise HTTPException(status_code=401, detail="Token de acesso ausente.")

    token = authorization.removeprefix(prefix).strip()
    payload = _decode_token(token)

    if payload["exp"] < int(time.time()):
        raise HTTPException(status_code=401, detail="Sessao expirada.")

    return payload


def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Acesso permitido apenas para admin.")

    return current_user


def require_roles(*roles: str) -> Callable:
    def dependency(current_user: dict = Depends(get_current_user)) -> dict:
        if current_user.get("role") not in roles:
            raise HTTPException(status_code=403, detail="Perfil sem permissao para esta acao.")

        return current_user

    return dependency


def _decode_token(token: str) -> dict:
    try:
        payload_b64, signature = token.split(".", 1)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Token invalido.") from exc

    expected_signature = _sign(payload_b64)

    if not hmac.compare_digest(signature, expected_signature):
        raise HTTPException(status_code=401, detail="Token invalido.")

    try:
        payload = json.loads(_b64_decode(payload_b64).decode("utf-8"))
    except (ValueError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=401, detail="Token invalido.") from exc

    if "user_id" not in payload or "role" not in payload or "exp" not in payload:
        raise HTTPException(status_code=401, detail="Token invalido.")

    return payload


def _sign(value: str) -> str:
    digest = hmac.new(
        SECRET_KEY.encode("utf-8"),
        value.encode("utf-8"),
        hashlib.sha256,
    ).digest()
    return _b64_encode(digest)


def _b64_encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("utf-8").rstrip("=")


def _b64_decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)
