import os

DB_URL        = os.getenv("DB_URL", "postgresql://localhost:5432/bfsi")
REDIS_URL     = os.getenv("REDIS_URL", "redis://localhost:6379/0")
KAFKA_BROKERS = os.getenv("KAFKA_BROKERS", "localhost:9092")
SECRET_KEY    = os.getenv("SECRET_KEY", "change-me-in-prod")
DEBUG         = os.getenv("DEBUG", "false").lower() == "true"

PAYMENT_GATEWAY_URL = os.getenv("PAYMENT_GATEWAY_URL", "https://gateway.example.com")
FRAUD_SERVICE_URL   = os.getenv("FRAUD_SERVICE_URL", "https://fraud.internal")
KYC_SERVICE_URL     = os.getenv("KYC_SERVICE_URL", "https://kyc.internal")
