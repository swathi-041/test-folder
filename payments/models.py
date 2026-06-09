from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class PaymentStatus(str, Enum):
    PENDING   = "pending"
    COMPLETED = "completed"
    FAILED    = "failed"
    REVERSED  = "reversed"


class PaymentMethod(str, Enum):
    UPI    = "upi"
    NEFT   = "neft"
    RTGS   = "rtgs"
    IMPS   = "imps"
    CARD   = "card"


@dataclass
class Payment:
    payment_id:   str
    payer_id:     str
    payee_id:     str
    amount:       float
    currency:     str
    method:       PaymentMethod
    status:       PaymentStatus = PaymentStatus.PENDING
    reference_id: Optional[str] = None
    created_at:   datetime      = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    failure_reason: Optional[str]   = None


@dataclass
class FraudSignal:
    payment_id:  str
    risk_score:  float           # 0.0 - 1.0
    flags:       list            # list of str flag names
    decision:    str             # "allow" | "review" | "block"
