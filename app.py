from dash import Dash
from layouts.layout import crear_layout

app = Dash(__name__)

app.layout = crear_layout()

if __name__ == "__main__":
    app.run(debug=True)