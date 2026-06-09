from typing import Optional

from common.db import execute_query
from common.logger import get_logger, structured_log
from identity.models import User, AuthToken, KYCRecord

logger = get_logger(__name__)


class UserRepository:

    def get_by_id(self, user_id: str) -> Optional[User]:
        rows = execute_query("SELECT * FROM users WHERE user_id = :id", {"id": user_id})
        if not rows:
            # NOT instrumented — gap: no log when user lookup returns nothing
            return None
        row = rows[0]
        return User(**dict(row))

    def save(self, user: User) -> User:
        structured_log(logger, "info", "saving user", user_id=user.user_id)
        execute_query(
            """INSERT INTO users (user_id, email, phone, kyc_verified, is_active, created_at)
               VALUES (:user_id, :email, :phone, :kyc_verified, :is_active, :created_at)
               ON CONFLICT (user_id) DO UPDATE SET kyc_verified = EXCLUDED.kyc_verified""",
            {"user_id": user.user_id, "email": user.email, "phone": user.phone,
             "kyc_verified": user.kyc_verified, "is_active": user.is_active,
             "created_at": user.created_at}
        )
        return user


class TokenRepository:

    def save(self, token: AuthToken):
        # NOT instrumented — gap: token creation not logged
        execute_query(
            """INSERT INTO auth_tokens (token_id, user_id, token, expires_at, revoked)
               VALUES (:token_id, :user_id, :token, :expires_at, :revoked)""",
            {"token_id": token.token_id, "user_id": token.user_id,
             "token": token.token, "expires_at": token.expires_at, "revoked": token.revoked}
        )

    def get_by_token(self, token: str) -> Optional[AuthToken]:
        rows = execute_query(
            "SELECT * FROM auth_tokens WHERE token = :token AND revoked = false",
            {"token": token}
        )
        if not rows:
            return None
        return AuthToken(**dict(rows[0]))

    def revoke(self, token_id: str):
        structured_log(logger, "info", "revoking token", token_id=token_id)
        execute_query(
            "UPDATE auth_tokens SET revoked = true WHERE token_id = :id",
            {"id": token_id}
        )
