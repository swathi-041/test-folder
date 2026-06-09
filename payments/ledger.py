from datetime import datetime
from typing import Optional

from common.db import execute_query
from common.logger import get_logger, structured_log
from payments.models import Payment

logger = get_logger(__name__)


def post_debit(payment: Payment) -> str:
    structured_log(logger, "info", "posting debit",
                   payment_id=payment.payment_id, amount=payment.amount)
    entry_id = f"dr-{payment.payment_id}"
    execute_query(
        """INSERT INTO ledger_entries (entry_id, payment_id, direction, amount, posted_at)
           VALUES (:entry_id, :payment_id, 'debit', :amount, :now)""",
        {"entry_id": entry_id, "payment_id": payment.payment_id,
         "amount": payment.amount, "now": datetime.utcnow()}
    )
    return entry_id


def post_credit(payment: Payment) -> str:
    # NOT instrumented — no log on credit posting
    entry_id = f"cr-{payment.payment_id}"
    execute_query(
        """INSERT INTO ledger_entries (entry_id, payment_id, direction, amount, posted_at)
           VALUES (:entry_id, :payment_id, 'credit', :amount, :now)""",
        {"entry_id": entry_id, "payment_id": payment.payment_id,
         "amount": payment.amount, "now": datetime.utcnow()}
    )
    return entry_id


def reverse_entry(entry_id: str, reason: str) -> bool:
    structured_log(logger, "warning", "reversing ledger entry",
                   entry_id=entry_id, reason=reason)
    execute_query(
        "UPDATE ledger_entries SET reversed = true, reversal_reason = :reason WHERE entry_id = :id",
        {"reason": reason, "id": entry_id}
    )
    return True
