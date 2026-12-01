from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.api.deps import CurrentUser, DbSession
from app.core.security import DUMMY_PASSWORD_HASH, hash_password, new_token, verify_password
from app.models import AuthSession, Category, User
from app.schemas.ledger import LoginInput, RegisterInput, TokenOut, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])

DEFAULT_CATEGORIES = {
    "income": ("工资", "兼职收入", "其他"),
    "expense": ("餐饮", "学习", "购物", "交通", "娱乐", "住宿", "其他"),
}


@router.post("/register", status_code=201, response_model=UserOut)
def register(body: RegisterInput, db: DbSession) -> User:
    user = User(username=body.username, password_hash=hash_password(body.password))
    try:
        db.add(user)
        db.flush()
        for kind, names in DEFAULT_CATEGORIES.items():
            db.add_all(Category(user_id=user.id, kind=kind, name=name) for name in names)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Username already exists") from exc
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenOut)
def login(body: LoginInput, db: DbSession) -> TokenOut:
    user = db.scalar(select(User).where(User.username == body.username.lower()))
    password_valid = verify_password(body.password, user.password_hash if user else DUMMY_PASSWORD_HASH)
    if user is None or not password_valid:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token, digest, expires_at = new_token()
    db.add(AuthSession(user_id=user.id, token_digest=digest, expires_at=expires_at))
    db.commit()
    return TokenOut(access_token=token)


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser) -> User:
    return user
