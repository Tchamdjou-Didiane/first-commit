# models/__init__.py
from extensions import db

# Importer les modèles ici pour qu'ils soient accessibles via `from models import X`
from models.user import Employe  # noqa: F401
from models.site import Site  # noqa: F401
from models.pointage import Pointage  # noqa: F401