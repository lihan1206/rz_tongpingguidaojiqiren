from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import hash_pwd, issue_token
from app.models.user import OpsUser
from app.schemas.common import LoginPayload, LoginResult

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/login", response_model=LoginResult)
def login(payload: LoginPayload, db: Session = Depends(get_db)) -> LoginResult:
    user = db.query(OpsUser).filter(OpsUser.username == payload.username).first()
    if user is None or user.password_hash != hash_pwd(payload.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="账号或密码错误")
    return LoginResult(token=issue_token(user.username), username=user.username, display_name=user.display_name)

