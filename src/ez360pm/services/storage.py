from sqlalchemy import inspect
from ..models.session import get_engine
from ..models.base import Base

# Import models so metadata sees them
from ..models import client as _client  # noqa
from ..models import client_phone as _client_phone  # noqa
from ..models import project as _project  # noqa

_initialized = False


def init_storage():
    """Create tables on first run."""
    global _initialized
    if _initialized:
        return
    engine = get_engine()
    inspector = inspect(engine)
    if not inspector.get_table_names():
        Base.metadata.create_all(engine)
    _initialized = True
