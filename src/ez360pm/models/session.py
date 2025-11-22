from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ..config.settings import settings

_engine = None
_Session = None


def get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(f"sqlite:///{settings.sqlite_path}", future=True)
    return _engine


def get_session():
    global _Session
    if _Session is None:
        _Session = sessionmaker(get_engine(), autoflush=False, autocommit=False, future=True)
    return _Session()
