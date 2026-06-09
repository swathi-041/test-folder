import hashlib
import hmac
import uuid
from datetime import datetime, timedelta

from common.config import SECRET_KEY
from common.logger import get_logger, structured_log
from identity.models import User, AuthToken
from identity.repository import UserRepository, TokenRepository

logger = get_logger(__name__)
_users  = UserRepository()
_tokens = TokenRepository()

TOKEN_TTL_HOURS = 24


def login(user_id: str, password_hash: str) -> AuthToken:
    user = _users.get_by_id(user_id)
    if user is None or not user.is_active:
        # instrumented — auth failure logged
        structured_log(logger, "warning", "login failed",
                       user_id=user_id, reason="user_not_found_or_inactive")
        raise ValueError("Invalid credentials")

    # simplified: verify password_hash against stored hash
    expected = hmac.new(SECRET_KEY.encode(), user_id.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(password_hash, expected):
        structured_log(logger, "warning", "login failed",
                       user_id=user_id, reason="bad_password")
        raise ValueError("Invalid credentials")

    token = AuthToken(
        token_id=str(uuid.uuid4()),
        user_id=user_id,
        token=str(uuid.uuid4()),
        expires_at=datetime.utcnow() + timedelta(hours=TOKEN_TTL_HOURS),
    )
    _tokens.save(token)  # token save is NOT instrumented (gap in TokenRepository)
    structured_log(logger, "info", "login successful", user_id=user_id)
    return token


def validate_token(token: str) -> User:
    auth = _tokens.get_by_token(token)
    if auth is None or auth.expires_at < datetime.utcnow():
        # NOT instrumented — gap: no log on expired/invalid token
        raise ValueError("Token invalid or expired")
    user = _users.get_by_id(auth.user_id)
    if user is None or not user.is_active:
        raise ValueError("User inactive")
    return user


def logout(token_id: str):
    structured_log(logger, "info", "logout", token_id=token_id)
    _tokens.revoke(token_id)
