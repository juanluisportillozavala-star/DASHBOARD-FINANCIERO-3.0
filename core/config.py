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
    'ENERO': 1,
    'FEBRERO': 2,
    'MARZO': 3,
    'ABRIL': 4,
    'MAYO': 5,
    'JUNIO': 6,
    'JULIO': 7,
    'AGOSTO': 8,
    'SEPTIEMBRE': 9,
    'OCTUBRE': 10,
    'NOVIEMBRE': 11,
    'DICIEMBRE': 12
}

MESES_ABREVIADOS = {
    'ENE': 1,
    'FEB': 2,
    'MAR': 3,
    'ABR': 4,
    'MAY': 5,
    'JUN': 6,
    'JUL': 7,
    'AGO': 8,
    'SEP': 9,
    'OCT': 10,
    'NOV': 11,
    'DIC': 12
}


def obtener_clave_orden(texto):

    if texto is None:
        return (9999, 99)

    texto = str(texto).strip().upper()

    # Formato: ENERO 2026
    partes = texto.split()

    if len(partes) == 2:

        mes = partes[0]
        año = partes[1]

        if mes in MESES_ORDEN:
            try:
                return (int(año), MESES_ORDEN[mes])
            except:
                pass

    # Formato: ene-26
    m = re.match(r"^([A-Z]{3})-(\d{2})$", texto)

    if m:

        mes = m.group(1)
        año = int(m.group(2)) + 2000

        if mes in MESES_ABREVIADOS:
            return (año, MESES_ABREVIADOS[mes])

    # Formato: 2026-01
    m = re.match(r"^(\d{4})-(\d{2})$", texto)

    if m:
        return (int(m.group(1)), int(m.group(2)))

    return (9999, 99)

def _dias_acumulados(mes_nombre):
    
    DIAS_MES = {
        1: 30,
        2: 60,
        3: 90,
        4: 120,
        5: 150,
        6: 180,
        7: 210,
        8: 240,
        9: 270,
        10: 300,
        11: 330,
        12: 360
    }

    if mes_nombre is None:
        return 30

    texto = str(mes_nombre).strip().upper()

    # ============================
    # FORMATO: ENERO 2026
    # ============================

    partes = texto.split()

    if len(partes) == 2:
        mes = partes[0]
        return DIAS_MES.get(MESES_ORDEN.get(mes, 1), 30)

    # ============================
    # FORMATO: ENE-26
    # ============================

    m = re.match(r"^([A-Z]{3})-(\d{2})$", texto)

    if m:
        mes = m.group(1)
        return DIAS_MES.get(MESES_ABREVIADOS.get(mes, 1), 30)

    # ============================
    # FORMATO: 2026-01
    # ============================

    m = re.match(r"^(\d{4})-(\d{2})$", texto)

    if m:
        return DIAS_MES.get(int(m.group(2)), 30)

    return 30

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

