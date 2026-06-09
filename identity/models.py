from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List


@dataclass
class User:
    user_id:      str
    email:        str
    phone:        str
    kyc_verified: bool = False
    is_active:    bool = True
    created_at:   datetime = field(default_factory=datetime.utcnow)


@dataclass
class AuthToken:
    token_id:   str
    user_id:    str
    token:      str
    expires_at: datetime
    revoked:    bool = False


@dataclass
class KYCRecord:
    user_id:     str
    provider:    str
    status:      str      # "pending" | "verified" | "rejected"
    verified_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
