# Import all models here so Alembic can discover them when generating migrations.
# Without these imports, Alembic won't know the models exist and won't create the tables.
from app.models.user import User  # noqa: F401
from app.models.folder import Folder  # noqa: F401
from app.models.entry import Entry  # noqa: F401
