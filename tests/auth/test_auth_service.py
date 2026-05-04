"""Unit tests for AuthService — repository is mocked, no DB needed."""
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.auth.service import AuthService
from app.core.exceptions import AuthenticationError, ConflictError, ForbiddenError
from app.core.security import create_access_token, create_refresh_token, hash_password


def _mock_user(id: int = 1, username: str = "alice", active: bool = True) -> MagicMock:
    u = MagicMock()
    u.id = id
    u.email = f"{username}@example.com"
    u.username = username
    u.hashed_password = hash_password("password123")
    u.is_active = active
    u.role = "user"
    u.refresh_token = None
    return u


@pytest.fixture
def session() -> MagicMock:
    return MagicMock()


@pytest.fixture
def svc(session: MagicMock) -> AuthService:
    return AuthService(session)


# ── register ──────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_register_success(svc: AuthService) -> None:
    from app.auth.schemas import UserCreate
    user = _mock_user()
    with (
        patch.object(svc._repo, "get_by_email", new=AsyncMock(return_value=None)),
        patch.object(svc._repo, "get_by_username", new=AsyncMock(return_value=None)),
        patch.object(svc._repo, "create", new=AsyncMock(return_value=user)),
    ):
        result = await svc.register(UserCreate(email="alice@example.com", username="alice", password="password123"))

    assert result.username == "alice"


@pytest.mark.asyncio
async def test_register_duplicate_email(svc: AuthService) -> None:
    from app.auth.schemas import UserCreate
    with patch.object(svc._repo, "get_by_email", new=AsyncMock(return_value=_mock_user())):
        with pytest.raises(ConflictError):
            await svc.register(UserCreate(email="alice@example.com", username="alice2", password="password123"))


@pytest.mark.asyncio
async def test_register_duplicate_username(svc: AuthService) -> None:
    from app.auth.schemas import UserCreate
    with (
        patch.object(svc._repo, "get_by_email", new=AsyncMock(return_value=None)),
        patch.object(svc._repo, "get_by_username", new=AsyncMock(return_value=_mock_user())),
    ):
        with pytest.raises(ConflictError):
            await svc.register(UserCreate(email="new@example.com", username="alice", password="password123"))


# ── login ─────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_login_success(svc: AuthService) -> None:
    user = _mock_user()
    with (
        patch.object(svc._repo, "get_by_username", new=AsyncMock(return_value=user)),
        patch.object(svc._repo, "update_refresh_token", new=AsyncMock()),
    ):
        result = await svc.login("alice", "password123")

    assert result.access_token
    assert result.refresh_token


@pytest.mark.asyncio
async def test_login_wrong_password(svc: AuthService) -> None:
    user = _mock_user()
    with patch.object(svc._repo, "get_by_username", new=AsyncMock(return_value=user)):
        with pytest.raises(AuthenticationError):
            await svc.login("alice", "wrongpassword")


@pytest.mark.asyncio
async def test_login_user_not_found(svc: AuthService) -> None:
    with patch.object(svc._repo, "get_by_username", new=AsyncMock(return_value=None)):
        with pytest.raises(AuthenticationError):
            await svc.login("ghost", "password123")


@pytest.mark.asyncio
async def test_login_inactive_user(svc: AuthService) -> None:
    user = _mock_user(active=False)
    with patch.object(svc._repo, "get_by_username", new=AsyncMock(return_value=user)):
        with pytest.raises(AuthenticationError):
            await svc.login("alice", "password123")


# ── refresh ───────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_refresh_success(svc: AuthService) -> None:
    user = _mock_user()
    token = create_refresh_token(user.id)
    user.refresh_token = token
    mock_update = AsyncMock()
    with (
        patch.object(svc._repo, "get_by_id", new=AsyncMock(return_value=user)),
        patch.object(svc._repo, "update_refresh_token", new=mock_update),
    ):
        result = await svc.refresh(token)

    assert result.access_token
    assert result.refresh_token  # new token issued
    mock_update.assert_called_once()  # rotation happened


@pytest.mark.asyncio
async def test_refresh_revoked_token(svc: AuthService) -> None:
    user = _mock_user()
    token = create_refresh_token(user.id)
    user.refresh_token = "different-token"  # stored token differs → revoked
    with patch.object(svc._repo, "get_by_id", new=AsyncMock(return_value=user)):
        with pytest.raises(AuthenticationError):
            await svc.refresh(token)


@pytest.mark.asyncio
async def test_refresh_invalid_token(svc: AuthService) -> None:
    with pytest.raises(AuthenticationError):
        await svc.refresh("not.a.valid.jwt")


@pytest.mark.asyncio
async def test_refresh_wrong_token_type_access_token(svc: AuthService) -> None:
    # Passing an access token where a refresh token is expected → wrong type
    access = create_access_token(1)
    with pytest.raises(AuthenticationError, match="Invalid token type"):
        await svc.refresh(access)


# ── logout ────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_logout_invalid_token_is_silent(svc: AuthService) -> None:
    # Bad JWT → no exception raised, silently returns
    await svc.logout("not.a.valid.jwt")


@pytest.mark.asyncio
async def test_logout_clears_refresh_token(svc: AuthService) -> None:
    user = _mock_user()
    token = create_refresh_token(user.id)
    mock_update = AsyncMock()
    with (
        patch.object(svc._repo, "get_by_id", new=AsyncMock(return_value=user)),
        patch.object(svc._repo, "update_refresh_token", new=mock_update),
    ):
        await svc.logout(token)

    mock_update.assert_called_once_with(user, None)


@pytest.mark.asyncio
async def test_logout_user_not_found_is_silent(svc: AuthService) -> None:
    token = create_refresh_token(99)
    with patch.object(svc._repo, "get_by_id", new=AsyncMock(return_value=None)):
        await svc.logout(token)  # must not raise


# ── get_current_user ──────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_get_current_user_success(svc: AuthService) -> None:
    user = _mock_user()
    with patch.object(svc._repo, "get_by_id", new=AsyncMock(return_value=user)):
        result = await svc.get_current_user(user.id)

    assert result.username == "alice"


@pytest.mark.asyncio
async def test_get_current_user_not_found(svc: AuthService) -> None:
    with patch.object(svc._repo, "get_by_id", new=AsyncMock(return_value=None)):
        with pytest.raises(AuthenticationError):
            await svc.get_current_user(999)


@pytest.mark.asyncio
async def test_get_current_user_inactive(svc: AuthService) -> None:
    user = _mock_user(active=False)
    with patch.object(svc._repo, "get_by_id", new=AsyncMock(return_value=user)):
        with pytest.raises(AuthenticationError):
            await svc.get_current_user(user.id)


# ── require_admin dependency ──────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_require_admin_passes_for_admin() -> None:
    from app.auth.dependencies import require_admin

    admin = _mock_user()
    admin.role = "admin"
    result = await require_admin(current_user=admin)
    assert result is admin


@pytest.mark.asyncio
async def test_require_admin_raises_for_non_admin() -> None:
    from app.auth.dependencies import require_admin

    user = _mock_user()
    user.role = "user"
    with pytest.raises(ForbiddenError):
        await require_admin(current_user=user)
