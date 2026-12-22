from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.auth_dependency import get_current_user
from app.core.ratelimit import client_ip, limiter, rate_limit
from app.core.security import create_access_token, get_password_hash, verify_password
from app.db.database import get_db
from app.models.user import User
from app.repositories import user_repository
from app.schemas.auth import (
    ChangePasswordRequest,
    DeleteAccountRequest,
    TokenResponse,
    UpdateProfileRequest,
    UserRegisterRequest,
    UserResponse,
)

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])

# Throttle registration per IP. Login is counted per failure inside the route,
# so a correct password is never refused (see _reject_login_if_throttled).
register_limit = rate_limit("auth-register", limit=5, window_seconds=3600)
LOGIN_FAILURE_BUDGET = (8, 900)  # attempts, window (positional for limiter.check)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account",
    dependencies=[Depends(register_limit)],
)
async def register(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    existing_user = user_repository.get_user_by_email(db, email=payload.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email address already exists.",
        )

    password_hash = get_password_hash(payload.password)
    return user_repository.create_user(
        db=db,
        email=payload.email,
        password_hash=password_hash,
        full_name=payload.full_name,
    )


def _reject_login_if_throttled(request: Request, email: str) -> None:
    """Count only failed logins, per IP and per account.

    Keying on the attempt (IP alone) locks out everyone behind one NAT, and one
    account's typos would block another account's correct password. Successful
    logins are not counted at all, so a correct password is never refused.
    """
    ip = client_ip(request)
    for key in (f"auth-login:{ip}:{email.strip().lower()}", f"auth-login-ip:{ip}"):
        retry_after = limiter.check(key, *LOGIN_FAILURE_BUDGET)
        if retry_after is not None:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many failed sign-in attempts. Please wait and try again.",
                headers={"Retry-After": str(retry_after)},
            )


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Authenticate user and issue JWT access token",
)
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    # Support standard OAuth2 form login (username = email)
    user = user_repository.get_user_by_email(db, email=form_data.username)
    if not user or not verify_password(form_data.password, user.password_hash):
        # Checked after the comparison so a throttled account cannot be probed,
        # and so a correct password still succeeds while a guess does not.
        _reject_login_if_throttled(request, form_data.username)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User account is inactive.",
        )

    token = create_access_token(subject=user.id)
    return TokenResponse(access_token=token, token_type="bearer")


@router.post(
    "/change-password",
    status_code=status.HTTP_200_OK,
    summary="Change the password of the signed-in account",
)
async def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect.",
        )

    current_user.password_hash = get_password_hash(payload.new_password)
    db.add(current_user)
    db.commit()
    return {"message": "Password updated."}


@router.patch(
    "/me",
    response_model=UserResponse,
    summary="Update the signed-in account profile",
)
async def update_me(
    payload: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip() or None
        db.add(current_user)
        db.commit()
        db.refresh(current_user)
    return current_user


@router.delete(
    "/me",
    status_code=status.HTTP_200_OK,
    summary="Delete the signed-in account and all of its data",
)
async def delete_me(
    payload: DeleteAccountRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Require the password so a stolen token alone cannot destroy the account.
    if not verify_password(payload.password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Password is incorrect.",
        )

    db.delete(current_user)
    db.commit()
    return {"message": "Account deleted."}


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current authenticated user profile",
)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user
