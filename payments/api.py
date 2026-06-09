"""
Payment API — FastAPI router.
Entry point for the payments service.
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from common.logger import get_logger, structured_log
from payments.service import initiate_payment, process_payment, reverse_payment

logger = get_logger(__name__)
router = APIRouter(prefix="/payments", tags=["payments"])


class InitiateRequest(BaseModel):
    payer_id: str
    payee_id: str
    amount:   float
    currency: str = "INR"
    method:   str = "upi"


class ReverseRequest(BaseModel):
    reason: str


@router.post("/initiate")
def api_initiate(req: InitiateRequest):
    structured_log(logger, "info", "POST /payments/initiate",
                   payer_id=req.payer_id, amount=req.amount)
    payment = initiate_payment(
        payer_id=req.payer_id,
        payee_id=req.payee_id,
        amount=req.amount,
        currency=req.currency,
        method=req.method,
    )
    return {"payment_id": payment.payment_id, "status": payment.status}


@router.post("/process/{payment_id}")
def api_process(payment_id: str):
    # NOT instrumented at API boundary — no entry log
    try:
        payment = process_payment(payment_id)
        return {"payment_id": payment.payment_id, "status": payment.status}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/reverse/{payment_id}")
def api_reverse(payment_id: str, req: ReverseRequest):
    structured_log(logger, "info", "POST /payments/reverse",
                   payment_id=payment_id, reason=req.reason)
    payment = reverse_payment(payment_id, req.reason)
    return {"payment_id": payment.payment_id, "status": payment.status}


@router.get("/{payment_id}")
def api_get(payment_id: str):
    from payments.repository import PaymentRepository
    repo = PaymentRepository()
    payment = repo.get_by_id(payment_id)
    if payment is None:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment
