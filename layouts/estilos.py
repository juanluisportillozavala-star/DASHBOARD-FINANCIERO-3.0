"""
=====================================================
ESTILOS DE LA APLICACIÓN
=====================================================
Aquí se centralizan todos los estilos utilizados
por el Dashboard Financiero.
=====================================================
"""

from utils.config import *

# =====================================================
# CONTENEDOR PRINCIPAL
# =====================================================

ESTILO_PAGINA = {
    "backgroundColor": COLOR_FONDO,
    "padding": "20px",
    "fontFamily": "Segoe UI, Arial, sans-serif",
    "minHeight": "100vh"
}

# =====================================================
# HEADER
# =====================================================

ESTILO_HEADER = {
    "display": "flex",
    "alignItems": "center",
    "justifyContent": "space-between",
    "backgroundColor": COLOR_BLANCO,
    "padding": "15px 25px",
    "borderRadius": "12px",
    "boxShadow": "0px 2px 8px rgba(0,0,0,0.10)",
    "marginBottom": "20px"
}

# =====================================================
# TÍTULO
# =====================================================

ESTILO_TITULO = {
    "color": COLOR_PRIMARIO,
    "fontSize": "32px",
    "fontWeight": "bold",
    "margin": "0"
}

ESTILO_SUBTITULO = {
    "color": COLOR_GRIS,
    "fontSize": "15px",
    "marginTop": "4px"
}

# =====================================================
# TARJETAS
# =====================================================

ESTILO_CARD = {
    "backgroundColor": COLOR_BLANCO,
    "padding": "20px",
    "borderRadius": "10px",
    "boxShadow": "0px 2px 8px rgba(0,0,0,.08)",
    "marginBottom": "20px"
}

# =====================================================
# BOTÓN CARGAR ARCHIVO
# =====================================================

ESTILO_UPLOAD = {
    "width": "100%",
    "height": "65px",
    "lineHeight": "65px",
    "borderWidth": "2px",
    "borderStyle": "dashed",
    "borderRadius": "8px",
    "borderColor": COLOR_PRIMARIO,
    "textAlign": "center",
    "backgroundColor": COLOR_BLANCO,
    "cursor": "pointer",
    "fontWeight": "bold",
    "color": COLOR_PRIMARIO
}

# =====================================================
# BOTONES
# =====================================================

ESTILO_BOTON = {
    "backgroundColor": COLOR_PRIMARIO,
    "color": "white",
    "border": "none",
    "borderRadius": "6px",
    "padding": "10px 18px",
    "fontWeight": "bold",
    "cursor": "pointer"
}

# =====================================================
# TABS
# =====================================================

ESTILO_TABS = {
    "marginTop": "20px",
    "marginBottom": "20px"
}

ESTILO_TAB = {
    "backgroundColor": "#E8EDF3",
    "border": "1px solid #D0D7DE",
    "padding": "12px",
    "fontWeight": "600",
    "color": "#4A5568"
}

ESTILO_TAB_SELECCIONADA = {
    "backgroundColor": COLOR_PRIMARIO,
    "color": "white",
    "border": "1px solid " + COLOR_PRIMARIO,
    "padding": "12px",
    "fontWeight": "bold"
}

# =====================================================
# DROPDOWN
# =====================================================

ESTILO_DROPDOWN = {
    "marginBottom": "15px"
}

# =====================================================
# DATA TABLE
# =====================================================

ESTILO_TABLA = {
    "overflowX": "auto"
}

ESTILO_HEADER_TABLA = {
    "backgroundColor": COLOR_PRIMARIO,
    "color": "white",
    "fontWeight": "bold",
    "textAlign": "center"
}

ESTILO_CELDA_TABLA = {
    "padding": "8px",
    "textAlign": "center",
    "fontFamily": "Arial",
    "fontSize": "13px"
}

# =====================================================
# GRÁFICAS
# =====================================================

ESTILO_GRAFICA = {
    "backgroundColor": COLOR_BLANCO,
    "padding": "15px",
    "borderRadius": "10px",
    "boxShadow": "0px 2px 8px rgba(0,0,0,.08)"
}

# =====================================================
# INDICADORES
# =====================================================

ESTILO_INDICADOR = {
    "backgroundColor": COLOR_BLANCO,
    "padding": "18px",
    "borderRadius": "10px",
    "textAlign": "center",
    "boxShadow": "0px 2px 8px rgba(0,0,0,.08)"
}

# =====================================================
# ESPACIADOS
# =====================================================

MARGEN_SUPERIOR = {
    "marginTop": "20px"
}

MARGEN_INFERIOR = {
    "marginBottom": "20px"
}

CENTRADO = {
    "textAlign": "center"
}

DERECHA = {
    "textAlign": "right"
}

IZQUIERDA = {
    "textAlign": "left"
}