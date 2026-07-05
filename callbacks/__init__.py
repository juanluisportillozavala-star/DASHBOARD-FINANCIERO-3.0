# callbacks/__init__.py
# Registra todos los callbacks de la aplicación.

from callbacks.cb_upload import registrar_cb_upload
from callbacks.cb_vistas import registrar_cb_vistas
from callbacks.cb_comparacion import registrar_cb_comparacion


def registrar_callbacks(app):
    """Registra todos los callbacks en la instancia de Dash."""
    registrar_cb_upload(app)
    registrar_cb_vistas(app)
    registrar_cb_comparacion(app)
