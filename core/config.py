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

# ==================== DICCIONARIO DE MESES ====================
MESES_ORDEN = {
    'ENERO': 1, 'FEBRERO': 2, 'MARZO': 3, 'ABRIL': 4,
    'MAYO': 5, 'JUNIO': 6, 'JULIO': 7, 'AGOSTO': 8,
    'SEPTIEMBRE': 9, 'OCTUBRE': 10, 'NOVIEMBRE': 11, 'DICIEMBRE': 12
}

# Mapa de abreviaciones a nombre completo
# Soporta: ene, feb, mar, abr, may, jun, jul, ago, sep, oct, nov, dic
ABREV_A_MES = {
    'ENE': 'ENERO',   'FEB': 'FEBRERO',   'MAR': 'MARZO',    'ABR': 'ABRIL',
    'MAY': 'MAYO',    'JUN': 'JUNIO',     'JUL': 'JULIO',    'AGO': 'AGOSTO',
    'SEP': 'SEPTIEMBRE', 'OCT': 'OCTUBRE', 'NOV': 'NOVIEMBRE', 'DIC': 'DICIEMBRE',
}

# Mapa de sufijos de año corto a año completo (ej: "26" → "2026", "25" → "2025")
def _anio_corto_a_largo(sufijo: str) -> str:
    """Convierte '26' → '2026', '25' → '2025', etc. Asume siglo 2000."""
    if len(sufijo) == 2 and sufijo.isdigit():
        return '20' + sufijo
    return sufijo  # ya es año completo (4 dígitos)


def normalizar_nombre_mes(raw_name: str) -> str:
    """
    Convierte cualquier formato de nombre de archivo al estándar 'MES YYYY'.

    Formatos soportados (insensible a mayúsculas):
      - 'ENERO_2026'   → 'ENERO 2026'
      - 'ene-26'       → 'ENERO 2026'
      - 'ENE-26'       → 'ENERO 2026'
      - 'feb_26'       → 'FEBRERO 2026'
      - 'marzo 2026'   → 'MARZO 2026'
      - '2025'         → '2025'          (año base, sin mes)
      - 'bal_2025'     → '2025'
      - 'Bal ene'      → 'ENERO'         (sin año: solo mes)

    El nombre normalizado es el que se guarda en la columna 'Mes' del DataFrame
    y es el que leen indicadores.py y el resto de módulos.
    """
    raw = raw_name.strip()

    # Separar por guion, guion bajo, espacio o punto
    partes = re.split(r'[-_\s\.]+', raw.upper())

    mes_encontrado  = None
    anio_encontrado = None

    for parte in partes:
        # ¿Es un año de 4 dígitos?
        if re.fullmatch(r'\d{4}', parte):
            anio_encontrado = parte
        # ¿Es un año corto de 2 dígitos?
        elif re.fullmatch(r'\d{2}', parte):
            anio_encontrado = _anio_corto_a_largo(parte)
        # ¿Es un nombre de mes completo?
        elif parte in MESES_ORDEN:
            mes_encontrado = parte
        # ¿Es una abreviación de mes?
        elif parte in ABREV_A_MES:
            mes_encontrado = ABREV_A_MES[parte]
        # Ignorar tokens como 'BAL', 'BALANCE', 'EDO', etc.

    if mes_encontrado and anio_encontrado:
        return f"{mes_encontrado} {anio_encontrado}"
    elif mes_encontrado:
        return mes_encontrado
    elif anio_encontrado:
        return anio_encontrado
    else:
        # Fallback: devolver el nombre tal cual (sin extensión)
        return os.path.splitext(raw_name)[0]


def obtener_clave_orden(mes_str: str) -> tuple:
    """
    Devuelve una tupla (año, num_mes) para ordenar cronológicamente.

    Reconoce los mismos formatos que normalizar_nombre_mes:
      - 'ENERO 2026'  → (2026, 1)
      - 'ene-26'      → (2026, 1)
      - 'FEBRERO 2026'→ (2026, 2)
      - '2025'        → (2025, 0)   ← año base va primero

    Al ser usado en .sort_values(key=...) se aplica elemento a elemento,
    por lo que mes_str siempre es un único string.
    """
    normalizado = normalizar_nombre_mes(str(mes_str))
    partes      = normalizado.split()

    if len(partes) == 2:
        mes_nombre, anio_str = partes
        try:
            return (int(anio_str), MESES_ORDEN.get(mes_nombre.upper(), 0))
        except ValueError:
            return (9999, 0)

    if len(partes) == 1:
        token = partes[0]
        # Solo año (ej: '2025')
        if token.isdigit() and len(token) == 4:
            return (int(token), 0)
        # Solo mes sin año
        num = MESES_ORDEN.get(token.upper(), 0)
        return (0, num)

    return (9999, 0)


def _dias_acumulados(mes_nombre: str) -> int:
    """
    Devuelve los días acumulados del período a partir del nombre normalizado.
    Acepta tanto 'ENERO 2026' como 'ene-26' (normaliza internamente).
    """
    DIAS_MES = {
        'ENERO': 30, 'FEBRERO': 60, 'MARZO': 90, 'ABRIL': 120,
        'MAYO': 150, 'JUNIO': 180, 'JULIO': 210, 'AGOSTO': 240,
        'SEPTIEMBRE': 270, 'OCTUBRE': 300, 'NOVIEMBRE': 330, 'DICIEMBRE': 360
    }
    normalizado = normalizar_nombre_mes(str(mes_nombre))
    primer_token = normalizado.upper().split()[0]
    return DIAS_MES.get(primer_token, 30)


# ==================== CATÁLOGO EXACTO PARA BALANCE ====================
CATALOGO_BALANCE = {
    'Efectivo': ['101.01.002', '102.01.001', '102.01.002'],
    'Cuentas_por_Cobrar': ['105.01.001'],
    'Inventarios': ['115.01.001', '115.01.002', '115.01.003'],
    'Impuestos_por_Recuperar': ['113.01.001', '114.01.001', '118.01.001', '119.01.001', '119.01.003'],

    # Grupos (coincidencia por prefijo)
    'Otras_CxC_Grupos': ['107.01', '107.05', '120.01', '184.01', '899.01'],

    'Equipo_de_Computo': ['154.01.001', '154.01.002', '156.01.001'],
    'Depreciacion_Acumulada': ['171.03.001', '171.03.002', '171.05.001'],

    'Proveedores': ['201.01.001'],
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

# ==================== ESTILOS DE PESTAÑAS ====================
estilo_tab = {
    'borderBottom': '1px solid #E2E8F0', 'padding': '12px 24px', 'fontWeight': '600',
    'color': '#64748B', 'backgroundColor': '#F8FAFC',
    'borderRadius': '8px 8px 0px 0px', 'marginRight': '4px'
}
estilo_tab_seleccionada = {
    'borderTop': '3px solid #0B2D5B', 'borderBottom': '3px solid #C9A227',
    'backgroundColor': '#FFFFFF', 'padding': '11px 24px',
    'color': '#0B2D5B', 'fontWeight': '700',
    'borderRadius': '8px 8px 0px 0px', 'marginRight': '4px',
    'boxShadow': '0px -2px 5px rgba(0,0,0,0.02)'
}