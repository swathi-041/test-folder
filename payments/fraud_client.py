from common.config import FRAUD_SERVICE_URL
from common.http_client import HttpClient
from common.logger import get_logger
from payments.models import Payment, FraudSignal

logger = get_logger(__name__)

_client = HttpClient(FRAUD_SERVICE_URL, timeout=5)


def check_fraud(payment: Payment) -> FraudSignal:
    # NOT instrumented — critical gap: external call with no log on entry or result
    payload = {
        "payment_id": payment.payment_id,
        "payer_id":   payment.payer_id,
        "amount":     payment.amount,
        "currency":   payment.currency,
        "method":     payment.method.value,
    }
    resp = _client.post("/v1/check", payload)
    return FraudSignal(
        payment_id=payment.payment_id,
        risk_score=resp["risk_score"],
        flags=resp.get("flags", []),
        decision=resp["decision"],
    )
