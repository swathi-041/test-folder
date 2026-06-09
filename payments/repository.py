from typing import List, Optional

from common.db import get_session, execute_query
from common.logger import get_logger, structured_log
from payments.models import Payment, PaymentStatus

logger = get_logger(__name__)


class PaymentRepository:

    def save(self, payment: Payment) -> Payment:
        sql = """
            INSERT INTO payments
              (payment_id, payer_id, payee_id, amount, currency, method, status, reference_id, created_at)
            VALUES
              (:payment_id, :payer_id, :payee_id, :amount, :currency, :method, :status, :reference_id, :created_at)
            ON CONFLICT (payment_id) DO UPDATE
              SET status = EXCLUDED.status,
                  completed_at = EXCLUDED.completed_at,
                  failure_reason = EXCLUDED.failure_reason
        """
        # instrumented: structured log with payment_id for traceability
        structured_log(logger, "info", "saving payment", payment_id=payment.payment_id, status=payment.status)
        execute_query(sql, {
            "payment_id":  payment.payment_id,
            "payer_id":    payment.payer_id,
            "payee_id":    payment.payee_id,
            "amount":      payment.amount,
            "currency":    payment.currency,
            "method":      payment.method.value,
            "status":      payment.status.value,
            "reference_id": payment.reference_id,
            "created_at":  payment.created_at,
        })
        return payment

    def get_by_id(self, payment_id: str) -> Optional[Payment]:
        # NOT instrumented — observability gap: no log when payment not found
        rows = execute_query(
            "SELECT * FROM payments WHERE payment_id = :id",
            {"id": payment_id}
        )
        if not rows:
            return None
        row = rows[0]
        return Payment(
            payment_id=row["payment_id"],
            payer_id=row["payer_id"],
            payee_id=row["payee_id"],
            amount=row["amount"],
            currency=row["currency"],
            method=row["method"],
            status=PaymentStatus(row["status"]),
            reference_id=row.get("reference_id"),
        )

    def get_recent_by_payer(self, payer_id: str, limit: int = 10) -> List[Payment]:
        rows = execute_query(
            "SELECT * FROM payments WHERE payer_id = :payer_id ORDER BY created_at DESC LIMIT :limit",
            {"payer_id": payer_id, "limit": limit}
        )
        return [Payment(**dict(r)) for r in rows]

    def update_status(self, payment_id: str, status: PaymentStatus, reason: str = None):
        # instrumented
        structured_log(logger, "info", "updating payment status",
                       payment_id=payment_id, new_status=status.value)
        execute_query(
            "UPDATE payments SET status = :status, failure_reason = :reason WHERE payment_id = :id",
            {"status": status.value, "reason": reason, "id": payment_id}
        )
