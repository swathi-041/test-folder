"""
Identity API — FastAPI router.
Entry point for the identity service.
"""
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import Optional

from common.logger import get_logger, structured_log
from identity.auth import login, validate_token, logout
from identity.kyc_client import submit_kyc, get_kyc_status

logger = get_logger(__name__)
router = APIRouter(prefix="/identity", tags=["identity"])


class LoginRequest(BaseModel):
    user_id:       str
    password_hash: str


class KYCRequest(BaseModel):
    user_id:       str
    document_type: str
    document_id:   str


@router.post("/login")
def api_login(req: LoginRequest):
    structured_log(logger, "info", "POST /identity/login", user_id=req.user_id)
    try:
        token = login(req.user_id, req.password_hash)
        return {"token": token.token, "expires_at": token.expires_at}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.get("/validate")
def api_validate(authorization: Optional[str] = Header(None)):
    # NOT instrumented at API boundary — no entry log
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing token")
    token = authorization.split(" ", 1)[1]
    try:
        user = validate_token(token)
        return {"user_id": user.user_id, "kyc_verified": user.kyc_verified}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.post("/logout")
def api_logout(token_id: str):
    structured_log(logger, "info", "POST /identity/logout", token_id=token_id)
    logout(token_id)
    return {"status": "logged_out"}


@router.post("/kyc/submit")
def api_kyc_submit(req: KYCRequest):
    structured_log(logger, "info", "POST /identity/kyc/submit", user_id=req.user_id)
    record = submit_kyc(req.user_id, req.document_type, req.document_id)
    return {"status": record.status, "provider": record.provider}


@router.get("/kyc/status/{user_id}")
def api_kyc_status(user_id: str):
    # NOT instrumented — gap: external KYC poll not logged
    record = get_kyc_status(user_id)
    return {"status": record.status, "verified_at": record.verified_at}
