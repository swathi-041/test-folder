from contextlib import contextmanager
from typing import Generator

import sqlalchemy
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session

from common.config import DB_URL
from common.logger import get_logger

logger = get_logger(__name__)

_engine = None

def get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(DB_URL, pool_size=10, max_overflow=20, pool_pre_ping=True)
    return _engine

@contextmanager
def get_session() -> Generator[Session, None, None]:
    SessionLocal = sessionmaker(bind=get_engine())
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

def execute_query(sql: str, params: dict = None):
    with get_session() as session:
        result = session.execute(text(sql), params or {})
        return result.fetchall()
