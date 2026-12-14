"""
procesador.py
=============
Lógica contable y de lectura de archivos Excel (balanzas de comprobación).
Transforma cada archivo .xlsx en los 4 conjuntos de datos:
  - data_acumulada   → Estado de Resultados Acumulado
  - data_mensual     → Estado de Resultados Mensual
  - data_balance     → Balance General
  - data_indicadores_raw → Datos crudos para Indicadores y Flujo
"""

import base64
from fileinput import filename
import io
import os
import re
from datetime import datetime

import pandas as pd

from core.config import CATALOGO_BALANCE


# ──────────────────────────────────────────────────────────────────────────────
# FUNCIONES PRIMITIVAS DE EXTRACCIÓN DE VALORES
# ──────────────────────────────────────────────────────────────────────────────

def obtener_valor(df, cuenta, columna):
    """Busca 'cuenta' en col[1] (nombre) y devuelve el valor de 'columna'."""
    for i in range(len(df)):
        valor_cuenta = str(df.iat[i, 1]).strip()
        if valor_cuenta.lower() == cuenta.lower():
            valor = df.iat[i, columna]
            if pd.isna(valor):
                return 0.0
            return float(valor)
    return 0.0


def obtener_704_04(df, columna):
    """Busca cualquier fila cuyo col[1] contenga '704.04' y devuelve col[columna]."""
    for i in range(len(df)):
        valor_cuenta = str(df.iat[i, 1]).strip()
        if "704.04" in valor_cuenta:
            valor = df.iat[i, columna]
            if pd.isna(valor):
                return 0.0
            return float(valor)
    return 0.0


def obtener_movimiento_neto(df, cuenta, es_acreedora=False):
    """Devuelve cargo - abono (o abono - cargo si es acreedora) de la cuenta indicada."""
    for i in range(len(df)):
        valor_cuenta = str(df.iat[i, 1]).strip()
        if valor_cuenta.lower() == cuenta.lower():
            cargo = float(df.iat[i, 4]) if not pd.isna(df.iat[i, 4]) else 0.0
            abono = float(df.iat[i, 5]) if not pd.isna(df.iat[i, 5]) else 0.0
            return (abono - cargo) if es_acreedora else (cargo - abono)
    return 0.0


def obtener_704_04_neto(df, es_acreedora=False):
    """Variante de obtener_movimiento_neto para la cuenta 704.04."""
    for i in range(len(df)):
        valor_cuenta = str(df.iat[i, 1]).strip()
        if "704.04" in valor_cuenta:
            cargo = float(df.iat[i, 4]) if not pd.isna(df.iat[i, 4]) else 0.0
            abono = float(df.iat[i, 5]) if not pd.isna(df.iat[i, 5]) else 0.0
            return (abono - cargo) if es_acreedora else (cargo - abono)
    return 0.0


def obtener_saldo_exacto(df, lista_codigos_exactos, es_acreedora=False):
    """
    Suma col G (índice 6) y col H (índice 7) para los códigos exactos indicados.
    Devuelve (H - G) si es cuenta acreedora, o (G - H) si es deudora.
    """
    total_debe = 0.0
    total_haber = 0.0
    for i in range(len(df)):
        codigo = str(df.iat[i, 0]).strip()
        if codigo in lista_codigos_exactos:
            debe = df.iat[i, 6]
            haber = df.iat[i, 7]
            if pd.notna(debe) and isinstance(debe, (int, float)):
                total_debe += float(debe)
            if pd.notna(haber) and isinstance(haber, (int, float)):
                total_haber += float(haber)
    return (total_haber - total_debe) if es_acreedora else (total_debe - total_haber)


# ──────────────────────────────────────────────────────────────────────────────
# FUNCIONES DE CÁLCULO ESPECIALES
# ──────────────────────────────────────────────────────────────────────────────

def calcular_otras_cuentas_cobrar(df, grupos):
    """
    Suma col G (Débito Final) y resta col H (Crédito Final) para filas cuyo
    código en col[0] empiece con alguno de los prefijos en 'grupos'.
    Fórmula: +G - H
    """
    total = 0.0
    for i in range(len(df)):
        codigo = str(df.iat[i, 0]).strip()
        if pd.notna(df.iat[i, 0]) and codigo not in ('nan', '', 'None'):
            if any(codigo.startswith(grupo) for grupo in grupos):
                g_val = df.iat[i, 6]
                h_val = df.iat[i, 7]
                g = float(g_val) if pd.notna(g_val) and isinstance(g_val, (int, float)) else 0.0
                h = float(h_val) if pd.notna(h_val) and isinstance(h_val, (int, float)) else 0.0
                total += (g - h)
    return total


def obtener_compras_mes(df):
    """
    Obtiene las compras del periodo (Movimiento Crédito, columna F).

    Prioridad:
      1. Totalizador de grupo (columna B inicia con 201.01)
      2. Si no existe, sumar todas las subcuentas 201.01.xxx
    """

    # Buscar totalizador
    for i in range(len(df)):
        codigo = str(df.iat[i, 0]).strip()
        nombre = str(df.iat[i, 1]).strip()

        if codigo in ("", "nan", "None") and nombre.startswith("201.01"):
            valor = df.iat[i, 5]

            if pd.notna(valor):
                return float(valor)

    # Si no existe el totalizador, sumar subcuentas
    total = 0.0

    for i in range(len(df)):
        codigo = str(df.iat[i, 0]).strip()

        if codigo.startswith("201.01."):
            valor = df.iat[i, 5]

            if pd.notna(valor):
                total += float(valor)

    return total


def calcular_resultados_acumulados(df, grupos):
    """
    Lógica exacta para Resultados Acumulados:
    - Fila cuyo col[1] empieza con '304.01': suma H (col[7]), resta G (col[6])
    - Fila cuyo col[1] empieza con '304.02': suma H (col[7]), resta G (col[6])
    Se busca por nombre en col[1] porque son filas de totalizadores de grupo.
    """
    total = 0.0
    for i in range(len(df)):
        nombre_raw = str(df.iat[i, 1]).strip()

        def _g():
            v = df.iat[i, 6]
            return float(v) if pd.notna(v) and isinstance(v, (int, float)) else 0.0

        def _h():
            v = df.iat[i, 7]
            return float(v) if pd.notna(v) and isinstance(v, (int, float)) else 0.0

        if nombre_raw.startswith('304.01'):
            total += (_h() - _g())
        elif nombre_raw.startswith('304.02'):
            total += (_h() - _g())

    return total


# ──────────────────────────────────────────────────────────────────────────────
# PROCESADOR PRINCIPAL
# ──────────────────────────────────────────────────────────────────────────────

def procesar_archivo_bytes(content, filename):
    """
    Procesa un archivo Excel (como base64 content) y devuelve 4 diccionarios:
      (data_acumulada, data_mensual, data_balance, data_indicadores_raw)
    """
    header, encoded = content.split(",", 1)
    data = base64.b64decode(encoded)
    df = pd.read_excel(io.BytesIO(data), header=None)

    # ─────────────────────────────────────────────────────────────
    # Detectar automáticamente el período desde el nombre del archivo
    # Acepta:
    #   ENERO 2026
    #   Enero_2026
    #   ene-26
    #   feb_26
    #   dic25
    # ─────────────────────────────────────────────────────────────

    raw_name = os.path.splitext(os.path.basename(filename))[0]
    nombre = raw_name.strip().lower()

    meses = {
        "ene":1, "enero":1,
        "feb":2, "febrero":2,
        "mar":3, "marzo":3,
        "abr":4, "abril":4,
        "may":5, "mayo":5,
        "jun":6, "junio":6,
        "jul":7, "julio":7,
        "ago":8, "agosto":8,
        "sep":9, "sept":9, "septiembre":9,
        "oct":10, "octubre":10,
        "nov":11, "noviembre":11,
        "dic":12, "diciembre":12
    }

    mes_num = None
    anio = None

    patron = re.search(
        r'(ene|enero|feb|febrero|mar|marzo|abr|abril|may|mayo|jun|junio|jul|julio|ago|agosto|sep|sept|septiembre|oct|octubre|nov|noviembre|dic|diciembre)[\s_-]*(\d{2,4})',
        nombre
    )

    if patron:
        mes_num = meses[patron.group(1)]
        anio_txt = patron.group(2)

        if len(anio_txt) == 2:
            anio = 2000 + int(anio_txt)
        else:
            anio = int(anio_txt)

    if mes_num is not None and anio is not None:
    
        meses_cortos = {
            1: "ene",
            2: "feb",
            3: "mar",
            4: "abr",
            5: "may",
            6: "jun",
            7: "jul",
            8: "ago",
            9: "sep",
            10: "oct",
            11: "nov",
            12: "dic"
        }

        mes_nombre = f"{meses_cortos[mes_num]}-{str(anio)[2:]}"
    else:
        mes_nombre = raw_name

    # ──────────────────────────────────────────────────────────────────────────
    # 1. ESTADO DE RESULTADOS (ACUMULADO)
    # ──────────────────────────────────────────────────────────────────────────
    # NOTA: 704.04 (utilidad en venta de activo / otros productos) NO va en Ingresos.
    # Igual que el Excel de referencia, se incluye en Productos Financieros (ver abajo).
    ingresos_acum = obtener_valor(df, "4 Ingresos", 7)
    costos_acum = obtener_valor(df, "5 Costos", 6)
    gastos_gen_acum = (
        obtener_valor(df, "6 Gastos generales", 6)
        + obtener_valor(df, "701.10 Comisiones bancarias", 6)
    )

    utilidad_bruta_acum = ingresos_acum - costos_acum
    utilidad_operacion_acum = utilidad_bruta_acum - gastos_gen_acum

    gastos_fin_acum = (
        obtener_valor(df, "701.01 Pérdida cambiaria", 6)
        + obtener_valor(df, "701.04 Intereses a cargo bancario nacional", 6)
    )
    prod_fin_acum = (
        obtener_valor(df, "702.01 Utilidad cambiaria", 7)
        + obtener_704_04(df, 7)
    )

    utilidad_neta_acum = utilidad_operacion_acum - gastos_fin_acum + prod_fin_acum

    data_acumulada = {
        "Mes": mes_nombre, "Tipo_Reporte": "Acumulado",
        "Ingresos": ingresos_acum,
        "Costos": costos_acum,
        "% Costos": costos_acum / ingresos_acum if ingresos_acum else 0,
        "Utilidad Bruta": utilidad_bruta_acum,
        "% Utilidad Bruta": utilidad_bruta_acum / ingresos_acum if ingresos_acum else 0,
        "Gastos Generales": gastos_gen_acum,
        "% Gastos Gen.": gastos_gen_acum / ingresos_acum if ingresos_acum else 0,
        "Utilidad Operación": utilidad_operacion_acum,
        "% Util. Operación": utilidad_operacion_acum / ingresos_acum if ingresos_acum else 0,
        "Gastos Financieros": gastos_fin_acum,
        "% Gastos Fin.": gastos_fin_acum / ingresos_acum if ingresos_acum else 0,
        "Productos Financieros": prod_fin_acum,
        "% Prod. Fin.": prod_fin_acum / ingresos_acum if ingresos_acum else 0,
        "Utilidad Neta": utilidad_neta_acum,
        "% Utilidad Neta": utilidad_neta_acum / ingresos_acum if ingresos_acum else 0,
    }

    # ──────────────────────────────────────────────────────────────────────────
    # 2. ESTADO DE RESULTADOS (MENSUAL)
    # ──────────────────────────────────────────────────────────────────────────
    # 704.04 se excluye de Ingresos; se suma a Productos Financieros (ver abajo).
    ingresos_mes = obtener_movimiento_neto(df, "4 Ingresos", es_acreedora=True)
    costos_mes = obtener_movimiento_neto(df, "5 Costos", es_acreedora=False)
    gastos_gen_mes = (
        obtener_movimiento_neto(df, "6 Gastos generales", es_acreedora=False)
        + obtener_movimiento_neto(df, "701.10 Comisiones bancarias", es_acreedora=False)
    )

    utilidad_bruta_mes = ingresos_mes - costos_mes
    utilidad_operacion_mes = utilidad_bruta_mes - gastos_gen_mes

    gastos_fin_mes = (
        obtener_movimiento_neto(df, "701.01 Pérdida cambiaria", es_acreedora=False)
        + obtener_movimiento_neto(df, "701.04 Intereses a cargo bancario nacional", es_acreedora=False)
    )
    prod_fin_mes = (
        obtener_movimiento_neto(df, "702.01 Utilidad cambiaria", es_acreedora=True)
        + obtener_704_04_neto(df, es_acreedora=True)
    )

    utilidad_neta_mes = utilidad_operacion_mes - gastos_fin_mes + prod_fin_mes

    data_mensual = {
        "Mes": mes_nombre, "Tipo_Reporte": "Mensual",
        "Ingresos": ingresos_mes,
        "Costos": costos_mes,
        "% Costos": costos_mes / ingresos_mes if ingresos_mes else 0,
        "Utilidad Bruta": utilidad_bruta_mes,
        "% Utilidad Bruta": utilidad_bruta_mes / ingresos_mes if ingresos_mes else 0,
        "Gastos Generales": gastos_gen_mes,
        "% Gastos Gen.": gastos_gen_mes / ingresos_mes if ingresos_mes else 0,
        "Utilidad Operación": utilidad_operacion_mes,
        "% Util. Operación": utilidad_operacion_mes / ingresos_mes if ingresos_mes else 0,
        "Gastos Financieros": gastos_fin_mes,
        "% Gastos Fin.": gastos_fin_mes / ingresos_mes if ingresos_mes else 0,
        "Productos Financieros": prod_fin_mes,
        "% Prod. Fin.": prod_fin_mes / ingresos_mes if ingresos_mes else 0,
        "Utilidad Neta": utilidad_neta_mes,
        "% Utilidad Neta": utilidad_neta_mes / ingresos_mes if ingresos_mes else 0,
    }

    # ──────────────────────────────────────────────────────────────────────────
    # 3. BALANCE GENERAL (POSICIÓN FINANCIERA)
    # ──────────────────────────────────────────────────────────────────────────
    efectivo = obtener_saldo_exacto(df, CATALOGO_BALANCE['Efectivo'])
    cxc = obtener_saldo_exacto(df, CATALOGO_BALANCE['Cuentas_por_Cobrar'])
    inventarios = obtener_saldo_exacto(df, CATALOGO_BALANCE['Inventarios'])
    imp_recuperar = obtener_saldo_exacto(df, CATALOGO_BALANCE['Impuestos_por_Recuperar'])
    otras_cxc = calcular_otras_cuentas_cobrar(df, CATALOGO_BALANCE['Otras_CxC_Grupos'])
    res_acumulados = calcular_resultados_acumulados(df, CATALOGO_BALANCE['Resultados_Acumulados_Grupos'])

    activo_circulante = efectivo + cxc + inventarios + imp_recuperar + otras_cxc

    eq_computo = obtener_saldo_exacto(df, CATALOGO_BALANCE['Equipo_de_Computo'])
    depreciacion = obtener_saldo_exacto(df, CATALOGO_BALANCE['Depreciacion_Acumulada'])
    activo_fijo = eq_computo + depreciacion
    total_activo = activo_circulante + activo_fijo

    proveedores = obtener_saldo_exacto(df, CATALOGO_BALANCE['Proveedores'], es_acreedora=True)
    creditos_bancarios = obtener_saldo_exacto(df, CATALOGO_BALANCE['Creditos_Bancarios'], es_acreedora=True)
    acreedores_diversos = obtener_saldo_exacto(df, CATALOGO_BALANCE['Acreedores_Diversos'], es_acreedora=True)
    imp_pagar = obtener_saldo_exacto(df, CATALOGO_BALANCE['Impuestos_por_Pagar'], es_acreedora=True)
    otros_pasivos = obtener_saldo_exacto(df, CATALOGO_BALANCE['Otros_Pasivos'], es_acreedora=True)
    pasivo_circulante = (
        proveedores + creditos_bancarios + acreedores_diversos
        + imp_pagar + otros_pasivos
    )

    capital_social = obtener_saldo_exacto(df, CATALOGO_BALANCE['Capital_Social'], es_acreedora=True)
    utilidad_ejercicio = utilidad_neta_acum

    capital_contable = capital_social + res_acumulados + utilidad_ejercicio
    total_pasivo_capital = pasivo_circulante + capital_contable

    data_balance = {
        "Mes": mes_nombre, "Tipo_Reporte": "Balance",
        "Efectivo": efectivo,
        "% Efectivo": efectivo / total_activo if total_activo else 0,
        "Cuentas por Cobrar": cxc,
        "% Cuentas x Cobrar": cxc / total_activo if total_activo else 0,
        "Inventarios": inventarios,
        "% Inventarios": inventarios / total_activo if total_activo else 0,
        "Impuestos por Recuperar": imp_recuperar,
        "% Imp. Recuperar": imp_recuperar / total_activo if total_activo else 0,
        "Otras Cuentas x Cobrar": otras_cxc,
        "% Otras CxC": otras_cxc / total_activo if total_activo else 0,
        "Total Activo Circulante": activo_circulante,
        "% Act. Circulante": activo_circulante / total_activo if total_activo else 0,
        "Equipo de Cómputo": eq_computo,
        "Depreciación Acumulada": depreciacion,
        "Total Activo Fijo": activo_fijo,
        "% Act. Fijo": activo_fijo / total_activo if total_activo else 0,
        "Total Activo": total_activo,
        "Proveedores": proveedores,
        "% Proveedores": proveedores / total_pasivo_capital if total_pasivo_capital else 0,
        "Créditos Bancarios": creditos_bancarios,
        "% Créditos Banc.": creditos_bancarios / total_pasivo_capital if total_pasivo_capital else 0,
        "Acreedores Diversos": acreedores_diversos,
        "% Acreedores Div.": acreedores_diversos / total_pasivo_capital if total_pasivo_capital else 0,
        "Impuestos por Pagar": imp_pagar,
        "% Imp. Pagar": imp_pagar / total_pasivo_capital if total_pasivo_capital else 0,
        "Otros Pasivos": otros_pasivos,
        "% Otros Pasivos": otros_pasivos / total_pasivo_capital if total_pasivo_capital else 0,
        "Total Pasivo": pasivo_circulante,
        "% Total Pasivo": pasivo_circulante / total_pasivo_capital if total_pasivo_capital else 0,
        "Capital Social": capital_social,
        "Resultados Acumulados": res_acumulados,
        "Utilidad del Ejercicio": utilidad_ejercicio,
        "Total Capital": capital_contable,
        "% Total Capital": capital_contable / total_pasivo_capital if total_pasivo_capital else 0,
        "Total Pasivo y Capital": total_pasivo_capital,
    }
    # Guardar la fecha real para ordenar cronológicamente
    fecha_orden = None

    try:
        if mes_num is not None and anio is not None:
            fecha_orden = datetime(anio, mes_num, 1)
    except:
        pass
    # ──────────────────────────────────────────────────────────────────────────
    # 4. VALORES CRUDOS PARA INDICADORES Y FLUJO
    # ──────────────────────────────────────────────────────────────────────────
    compras_mes = obtener_compras_mes(df)
    dep_saldo_mes = obtener_saldo_exacto(df, CATALOGO_BALANCE['Depreciacion_Acumulada'])

    data_indicadores_raw = {
        'Mes': mes_nombre, 
        '_fecha_orden': fecha_orden,
        '_mes_num': mes_num,
        '_anio': anio,
        'Tipo_Reporte': '_IndRaw',
        '_cxc':              cxc,
        '_inventarios':      inventarios,
        '_activo_circ':      activo_circulante,
        '_total_activo':     total_activo,
        '_pasivo':           pasivo_circulante,
        '_proveedores':      proveedores,
        '_ingresos_acum':    ingresos_acum,
        '_costos_acum':      costos_acum,
        '_compras_mes':      compras_mes,
        # Valores para Flujo de Efectivo (por concepto del catálogo)
        '_flujo_efectivo':     efectivo,
        '_flujo_cxc':          cxc,
        '_flujo_imp_recuperar': imp_recuperar,
        '_flujo_otras_cxc':    otras_cxc,
        '_flujo_inv':          inventarios,
        '_flujo_dep':          dep_saldo_mes,
        '_flujo_eq_comp':      eq_computo,
        '_flujo_prov':         proveedores,
        '_flujo_credito_banc': creditos_bancarios,
        '_flujo_acreedores':   acreedores_diversos,
        '_flujo_imp_pagar':    imp_pagar,
        '_flujo_otros_pas':    otros_pasivos,
        '_flujo_cap_social':   capital_social,
        '_flujo_res_acum':     res_acumulados,
        '_flujo_util_neta':    utilidad_neta_acum,
    }


    return data_acumulada, data_mensual, data_balance, data_indicadores_raw