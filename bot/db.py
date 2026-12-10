from collections.abc import Generator
from contextlib import contextmanager
from sqlalchemy.orm import Session
from src.database import SessionLocal, init_db

@contextmanager
def get_session() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()