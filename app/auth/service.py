from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.repository import UserRepository
from app.auth.schemas import TokenResponse, UserCreate, UserRead
from app.auth.models import User
from app.core.exceptions import AuthenticationError, ConflictError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self._repo = UserRepository(session)

    async def register(self, data: UserCreate) -> UserRead:
        if await self._repo.get_by_email(data.email):
            raise ConflictError("Email already registered")
        if await self._repo.get_by_username(data.username):
            raise ConflictError("Username already taken")
        user = await self._repo.create(
            email=data.email,
            username=data.username,
            hashed_password=hash_password(data.password),
        )
        return UserRead.model_validate(user)

    async def login(self, username: str, password: str) -> TokenResponse:
        user = await self._repo.get_by_username(username)
        if not user or not verify_password(password, user.hashed_password):
            raise AuthenticationError("Invalid credentials")
        if not user.is_active:
            raise AuthenticationError("Account is inactive")
        access = create_access_token(user.id, {"role": user.role})
        refresh = create_refresh_token(user.id)
        await self._repo.update_refresh_token(user, refresh)
        return TokenResponse(access_token=access, refresh_token=refresh)

    async def refresh(self, refresh_token: str) -> TokenResponse:
        try:
            payload = decode_token(refresh_token)
        except ValueError as exc:
            raise AuthenticationError("Invalid refresh token") from exc
        if payload.get("type") != "refresh":
            raise AuthenticationError("Invalid token type")
        user = await self._repo.get_by_id(int(payload["sub"]))
        if not user or user.refresh_token != refresh_token:
            raise AuthenticationError("Refresh token revoked or invalid")
        access = create_access_token(user.id, {"role": user.role})
        new_refresh = create_refresh_token(user.id)
        await self._repo.update_refresh_token(user, new_refresh)
        return TokenResponse(access_token=access, refresh_token=new_refresh)

    async def logout(self, refresh_token: str) -> None:
        try:
            payload = decode_token(refresh_token)
        except ValueError:
            return
        user = await self._repo.get_by_id(int(payload["sub"]))
        if user:
            await self._repo.update_refresh_token(user, None)

    async def get_current_user(self, user_id: int) -> User:
        user = await self._repo.get_by_id(user_id)
        if not user or not user.is_active:
            raise AuthenticationError("User not found or inactive")
        return user
