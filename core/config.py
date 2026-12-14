"""
config.py
=========
Constantes globales, catálogos contables y utilidades compartidas por todos los módulos.
"""

import base64
import os
import re

# ==================== CONFIGURACIÓN DEL LOGO ====================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH_DEL_LOGO = os.path.join(BASE_DIR, "assets", "logo.png")


def encode_image(path):
    try:
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except FileNotFoundError:
        return ""


logo_base64 = encode_image(PATH_DEL_LOGO)

# ==================== DICCIONARIOS DE MESES ====================

MESES_ORDEN = {
    "ENERO": 1,
    "FEBRERO": 2,
    "MARZO": 3,
    "ABRIL": 4,
    "MAYO": 5,
    "JUNIO": 6,
    "JULIO": 7,
    "AGOSTO": 8,
    "SEPTIEMBRE": 9,
    "OCTUBRE": 10,
    "NOVIEMBRE": 11,
    "DICIEMBRE": 12,
}

MESES_ABREV = {
    "ENE": "ENERO",
    "FEB": "FEBRERO",
    "MAR": "MARZO",
    "ABR": "ABRIL",
    "MAY": "MAYO",
    "JUN": "JUNIO",
    "JUL": "JULIO",
    "AGO": "AGOSTO",
    "SEP": "SEPTIEMBRE",
    "OCT": "OCTUBRE",
    "NOV": "NOVIEMBRE",
    "DIC": "DICIEMBRE",
}

ABREV_MESES = {
    "ENERO": "ene",
    "FEBRERO": "feb",
    "MARZO": "mar",
    "ABRIL": "abr",
    "MAYO": "may",
    "JUNIO": "jun",
    "JULIO": "jul",
    "AGOSTO": "ago",
    "SEPTIEMBRE": "sep",
    "OCTUBRE": "oct",
    "NOVIEMBRE": "nov",
    "DICIEMBRE": "dic",
}


# ================================================================
# CONVERTIR CUALQUIER FORMATO A (MES, AÑO)
# ================================================================

def interpretar_mes(texto):

    texto = str(texto).strip().upper()

    # Caso 2025
    if texto.isdigit():
        return None, int(texto)

    # Normalizar separadores
    texto = texto.replace("_", " ")
    texto = texto.replace("-", " ")

    partes = texto.split()

    if len(partes) != 2:
        return None, None

    mes = partes[0]
    anio = partes[1]

    if mes in MESES_ABREV:
        mes = MESES_ABREV[mes]

    if mes not in MESES_ORDEN:
        return None, None

    if len(anio) == 2:
        anio = int("20" + anio)
    else:
        anio = int(anio)

    return mes, anio


# ================================================================
# ORDEN CRONOLÓGICO
# ================================================================

def obtener_clave_orden(mes_str):

    mes, anio = interpretar_mes(mes_str)

    if anio is None:
        return (0, 0)

    if mes is None:
        return (anio, 0)

    return (anio, MESES_ORDEN[mes])


# ================================================================
# FORMATO CORTO PARA PRESENTACIÓN
# ================================================================

def formatear_mes_corto(mes_str):

    mes, anio = interpretar_mes(mes_str)

    if anio is None:
        return str(mes_str)

    if mes is None:
        return str(anio)

    return f"{ABREV_MESES[mes]}-{str(anio)[2:]}"


# ================================================================
# DÍAS ACUMULADOS
# ================================================================

def _dias_acumulados(mes_nombre):

    DIAS_MES = {
        "ENERO": 30,
        "FEBRERO": 60,
        "MARZO": 90,
        "ABRIL": 120,
        "MAYO": 150,
        "JUNIO": 180,
        "JULIO": 210,
        "AGOSTO": 240,
        "SEPTIEMBRE": 270,
        "OCTUBRE": 300,
        "NOVIEMBRE": 330,
        "DICIEMBRE": 360,
    }

    mes, _ = interpretar_mes(mes_nombre)

    if mes is None:
        return 360

    return DIAS_MES.get(mes, 30)


# ==================== CATÁLOGO EXACTO PARA BALANCE ====================

CATALOGO_BALANCE = {
    'Efectivo': ['101.01.002', '102.01.001', '102.01.002'],
    'Cuentas_por_Cobrar': ['105.01.001'],
    'Inventarios': ['115.01.001', '115.01.002', '115.01.003'],
    'Impuestos_por_Recuperar': ['113.01.001', '114.01.001', '118.01.001', '119.01.001', '119.01.003'],

    'Otras_CxC_Grupos': ['107.01', '107.05', '120.01', '184.01', '899.01'],

    'Equipo_de_Computo': ['154.01.001', '154.01.002', '156.01.001'],
    'Depreciacion_Acumulada': ['171.03.001', '171.03.002', '171.05.001'],

    'Proveedores': ['201.01.001'],
    # Crédito revolvente / documentos por pagar bancarios (préstamo con el banco).
    'Creditos_Bancarios': ['202.01.001'],
    'Acreedores_Diversos': ['201.03.001', '205.02.001', '205.06.002'],
    'Impuestos_por_Pagar': [
        '208.01.001', '209.01.001', '209.01.002', '213.01.001',
        '213.03.001', '216.01.001', '216.04.001', '216.05.001',
        '216.10.001', '216.10.002', '216.11.001', '216.12.001', '216.12.002'
    ],
    'Otros_Pasivos': ['206.01.001', '210.01.001'],

    'Capital_Social': ['301.01.001'],
    'Resultados_Acumulados_Grupos': ['304.01', '304.02']
}

# ==================== MAPEO DE SECCIONES DEL BALANCE ====================

BALANCE_SECCIONES = {
    'activo_circulante': [
        'Efectivo', '% Efectivo',
        'Cuentas por Cobrar', '% Cuentas x Cobrar',
        'Inventarios', '% Inventarios',
        'Impuestos por Recuperar', '% Imp. Recuperar',
        'Otras Cuentas x Cobrar', '% Otras CxC',
        'Total Activo Circulante', '% Act. Circulante',
    ],
    'activo_fijo': [
        'Equipo de Cómputo',
        'Depreciación Acumulada',
        'Total Activo Fijo', '% Act. Fijo',
        'Total Activo',
    ],
    'pasivo_circulante': [
        'Proveedores', '% Proveedores',
        'Créditos Bancarios', '% Créditos Banc.',
        'Acreedores Diversos', '% Acreedores Div.',
        'Impuestos por Pagar', '% Imp. Pagar',
        'Otros Pasivos', '% Otros Pasivos',
        'Total Pasivo', '% Total Pasivo',
    ],
    'capital_contable': [
        'Capital Social',
        'Resultados Acumulados',
        'Utilidad del Ejercicio',
        'Total Capital', '% Total Capital',
        'Total Pasivo y Capital',
    ],
}

# ==================== ESTILOS ====================

estilo_tab = {
    'borderBottom': '1px solid #E2E8F0',
    'padding': '12px 24px',
    'fontWeight': '600',
    'color': '#64748B',
    'backgroundColor': '#F8FAFC',
    'borderRadius': '8px 8px 0px 0px',
    'marginRight': '4px'
}

estilo_tab_seleccionada = {
    'borderTop': '3px solid #0B2D5B',
    'borderBottom': '3px solid #C9A227',
    'backgroundColor': '#FFFFFF',
    'padding': '11px 24px',
    'color': '#0B2D5B',
    'fontWeight': '700',
    'borderRadius': '8px 8px 0px 0px',
    'marginRight': '4px',
    'boxShadow': '0px -2px 5px rgba(0,0,0,0.02)'
}