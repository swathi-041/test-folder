import uuid
from datetime import datetime
from typing import Optional

from common.logger import get_logger, structured_log
from payments.models import Payment, PaymentMethod, PaymentStatus
from payments.repository import PaymentRepository
from payments.fraud_client import check_fraud
from payments.ledger import post_debit, post_credit, reverse_entry

logger = get_logger(__name__)
_repo = PaymentRepository()


def initiate_payment(
    payer_id:  str,
    payee_id:  str,
    amount:    float,
    currency:  str,
    method:    str,
) -> Payment:
    structured_log(logger, "info", "initiating payment",
                   payer_id=payer_id, payee_id=payee_id,
                   amount=amount, currency=currency)

    payment = Payment(
        payment_id=str(uuid.uuid4()),
        payer_id=payer_id,
        payee_id=payee_id,
        amount=amount,
        currency=currency,
        method=PaymentMethod(method),
    )
    _repo.save(payment)
    return payment


def process_payment(payment_id: str) -> Payment:
    payment = _repo.get_by_id(payment_id)
    if payment is None:
        raise ValueError(f"Payment {payment_id} not found")

    # ── Fraud check (external call — critical path, no instrumentation on this call) ──
    signal = check_fraud(payment)

    if signal.decision == "block":
        structured_log(logger, "warning", "payment blocked by fraud",
                       payment_id=payment_id, risk_score=signal.risk_score, flags=signal.flags)
        _repo.update_status(payment_id, PaymentStatus.FAILED, reason="fraud_blocked")
        payment.status = PaymentStatus.FAILED
        return payment

    # ── Post ledger entries ────────────────────────────────────────────────────
    debit_id  = post_debit(payment)
    credit_id = post_credit(payment)  # credit not logged (gap)

    # ── Mark complete ──────────────────────────────────────────────────────────
    structured_log(logger, "info", "payment completed",
                   payment_id=payment_id, debit_entry=debit_id, credit_entry=credit_id)
    payment.status       = PaymentStatus.COMPLETED
    payment.completed_at = datetime.utcnow()
    _repo.update_status(payment_id, PaymentStatus.COMPLETED)
    return payment


def reverse_payment(payment_id: str, reason: str) -> Payment:
    payment = _repo.get_by_id(payment_id)
    if payment is None:
        raise ValueError(f"Payment {payment_id} not found")

    # NOT instrumented before the reversal — gap
    debit_entry  = f"dr-{payment_id}"
    credit_entry = f"cr-{payment_id}"

    reverse_entry(debit_entry,  reason)
    reverse_entry(credit_entry, reason)

    _repo.update_status(payment_id, PaymentStatus.REVERSED, reason=reason)
    payment.status = PaymentStatus.REVERSED
    return payment
