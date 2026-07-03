from flask import Flask
from dash import Dash

# ==============================
# Crear servidor Flask
# ==============================
server = Flask(__name__)

# ==============================
# Crear aplicación Dash
# ==============================
app = Dash(
    __name__,
    server=server,
    suppress_callback_exceptions=True,
    title="Presentación Financiera"
)

# ==============================
# Importar Layout
# ==============================
from layouts.layout import crear_layout

app.layout = crear_layout()

# ==============================
# Registrar callbacks
# ==============================
# Se importarán cuando movamos los callbacks
# from callbacks.callbacks import registrar_callbacks
# registrar_callbacks(app)

# ==============================
# Ejecutar aplicación
# ==============================
if __name__ == "__main__":
    app.run(debug=True)