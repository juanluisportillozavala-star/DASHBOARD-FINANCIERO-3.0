"""
===========================================
CONFIGURACIÓN GENERAL DEL PROYECTO
===========================================
Aquí se concentra toda la configuración que
utilizará la aplicación.

Si posteriormente cambias el logo, colores,
nombre de la empresa o título de la página,
solamente modificarás este archivo.
===========================================
"""

from pathlib import Path

# ==================================================
# RUTAS
# ==================================================

# Carpeta raíz del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

# Carpeta assets
ASSETS_DIR = BASE_DIR / "assets"

# Logo
LOGO = "/assets/logo.png"

# ==================================================
# INFORMACIÓN GENERAL
# ==================================================

EMPRESA = "LIDERZA"

TITULO_APP = "Presentación Financiera"

SUBTITULO = "Análisis Financiero"

VERSION = "3.0"

# ==================================================
# COLORES CORPORATIVOS
# ==================================================

COLOR_PRIMARIO = "#0B5E84"

COLOR_SECUNDARIO = "#1B9AAA"

COLOR_FONDO = "#F5F7FA"

COLOR_BLANCO = "#FFFFFF"

COLOR_TEXTO = "#2C3E50"

COLOR_BORDE = "#D9E2EC"

COLOR_VERDE = "#28A745"

COLOR_ROJO = "#DC3545"

COLOR_GRIS = "#6C757D"

# ==================================================
# TAMAÑOS
# ==================================================

ALTURA_HEADER = "90px"

ANCHO_LOGO = "170px"

# ==================================================
# ESTILO GENERAL DEL HEADER
# ==================================================

HEADER_STYLE = {

    "backgroundColor": COLOR_BLANCO,

    "padding": "12px 25px",

    "display": "flex",

    "alignItems": "center",

    "justifyContent": "space-between",

    "borderBottom": f"2px solid {COLOR_BORDE}",

    "boxShadow": "0px 2px 6px rgba(0,0,0,0.08)"
}

# ==================================================
# ESTILO GENERAL DE LA PÁGINA
# ==================================================

PAGE_STYLE = {

    "backgroundColor": COLOR_FONDO,

    "minHeight": "100vh",

    "padding": "20px"
}

# ==================================================
# TARJETAS
# ==================================================

CARD_STYLE = {

    "backgroundColor": COLOR_BLANCO,

    "padding": "20px",

    "borderRadius": "10px",

    "boxShadow": "0px 2px 8px rgba(0,0,0,0.08)",

    "marginBottom": "20px"
}

# ==================================================
# BOTONES
# ==================================================

BOTON_PRIMARIO = {

    "backgroundColor": COLOR_PRIMARIO,

    "color": "white",

    "border": "none",

    "padding": "10px 18px",

    "borderRadius": "6px",

    "cursor": "pointer",

    "fontWeight": "bold"
}

# ==================================================
# TABLAS
# ==================================================

TABLA_HEADER = {

    "backgroundColor": COLOR_PRIMARIO,

    "color": "white",

    "fontWeight": "bold"
}

TABLA_CELL = {

    "textAlign": "center",

    "padding": "8px",

    "fontFamily": "Arial"
}

# ==================================================
# FORMATO NUMÉRICO
# ==================================================

SEPARADOR_MILES = ","

DECIMALES = 2

SIMBOLO_MONEDA = "$"

# ==================================================
# MENSAJES
# ==================================================

MENSAJE_BIENVENIDA = "Cargue una balanza para comenzar el análisis."

MENSAJE_SIN_DATOS = "No existen datos para mostrar."