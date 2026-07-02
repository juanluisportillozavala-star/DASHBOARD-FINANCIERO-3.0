from flask import Flask
from dash import Dash

server = Flask(__name__)

app = Dash(
    __name__,
    server=server,
    suppress_callback_exceptions=True
)

from layouts.layout import crear_layout
from callbacks.callbacks import registrar_callbacks

app.layout = crear_layout()

registrar_callbacks(app)

if __name__ == "__main__":
    app.run(debug=True)