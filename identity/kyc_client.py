from common.config import KYC_SERVICE_URL
from common.http_client import HttpClient
from common.logger import get_logger, structured_log
from identity.models import KYCRecord

logger = get_logger(__name__)
_client = HttpClient(KYC_SERVICE_URL, timeout=15)


def submit_kyc(user_id: str, document_type: str, document_id: str) -> KYCRecord:
    structured_log(logger, "info", "submitting KYC",
                   user_id=user_id, document_type=document_type)
    payload = {
        "user_id":       user_id,
        "document_type": document_type,
        "document_id":   document_id,
    }
    resp = _client.post("/v1/kyc/submit", payload)
    return KYCRecord(
        user_id=user_id,
        provider=resp.get("provider", "unknown"),
        status=resp.get("status", "pending"),
    )


def get_kyc_status(user_id: str) -> KYCRecord:
    # NOT instrumented — gap: no log when polling KYC status
    resp = _client.get(f"/v1/kyc/status/{user_id}")
    return KYCRecord(
        user_id=user_id,
        provider=resp.get("provider", "unknown"),
        status=resp.get("status", "pending"),
        verified_at=resp.get("verified_at"),
    )
