"""
app.py
======
Punto de entrada del Dashboard Financiero.

Para ejecutar:
    python app.py

Estructura del proyecto:
    app.py              ← este archivo (inicio)
    config.py           ← constantes, catálogos, estilos
    procesador.py       ← lectura de Excel y cálculos contables
    indicadores.py      ← cálculo de KPIs financieros
    flujo.py            ← Flujo de Efectivo (método indirecto)
    layout.py           ← layout completo del dashboard Dash
    callbacks/
        __init__.py     ← registro de todos los callbacks
        cb_upload.py    ← carga de archivos
        cb_vistas.py    ← tabla principal y gráficos
        cb_comparacion.py ← paneles de comparación
"""

import os
from flask import Flask
from dash import Dash

from ui.layout import crear_layout
from callbacks import registrar_callbacks

print("Iniciando servidor Dash para el dashboard web")

server = Flask(__name__)
app    = Dash(__name__, server=server)

# Registrar layout y callbacks
crear_layout(app)
registrar_callbacks(app)

if __name__ == '__main__':
    host = os.environ.get('DASH_HOST', '0.0.0.0')
    port = int(os.environ.get('DASH_PORT', 8050))
    print(f"Arrancando Dash en http://{host}:{port}/")
    app.run(debug=True, port=port, host=host)

