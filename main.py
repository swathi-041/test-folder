"""
BFSI Demo App — main entry point.
Mounts payments and identity routers.
"""
from fastapi import FastAPI
from common.logger import get_logger, structured_log
from payments.api import router as payments_router
from identity.api import router as identity_router

logger = get_logger(__name__)

app = FastAPI(title="BFSI Demo", version="1.0.0")
app.include_router(payments_router)
app.include_router(identity_router)


@app.on_event("startup")
async def on_startup():
    structured_log(logger, "info", "application started", version="1.0.0")


@app.on_event("shutdown")
async def on_shutdown():
    structured_log(logger, "info", "application shutting down")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
