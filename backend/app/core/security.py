import base64
import hashlib
import hmac
import json
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, status

from app.core.config import settings


def hash_pwd(raw_text: str) -> str:
    return hashlib.sha256(raw_text.encode("utf-8")).hexdigest()


def issue_token(username: str) -> str:
    expired_at = datetime.now(UTC) + timedelta(hours=settings.token_hours)
    payload = {"username": username, "exp": expired_at.timestamp()}
    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    sign = hmac.new(settings.app_secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    token = base64.urlsafe_b64encode(body).decode("utf-8")
    return f"{token}.{sign}"


def check_token(token: str) -> dict[str, str]:
    try:
        body_b64, sign = token.split(".", 1)
        body = base64.urlsafe_b64decode(body_b64.encode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="登录状态无效") from exc

    local_sign = hmac.new(settings.app_secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sign, local_sign):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="登录状态已失效")

    payload = json.loads(body.decode("utf-8"))
    if float(payload["exp"]) < datetime.now(UTC).timestamp():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="登录状态已过期")
    return payload

