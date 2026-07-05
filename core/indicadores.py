"""
indicadores.py
==============
Cálculo de los 8 Indicadores Financieros a partir de los datos crudos (_IndRaw)
extraídos de cada balanza mensual.

Los indicadores se calculan con promedios acumulados por mes (historial 2026)
y datos directos para el año completo (2025).
"""

import pandas as pd

from core.config import obtener_clave_orden

DIAS_POR_MES = {
    'ENERO': 30, 'FEBRERO': 60, 'MARZO': 90, 'ABRIL': 120,
    'MAYO': 150, 'JUNIO': 180, 'JULIO': 210, 'AGOSTO': 240,
    'SEPTIEMBRE': 270, 'OCTUBRE': 300, 'NOVIEMBRE': 330, 'DICIEMBRE': 360
}


def calcular_indicadores(raw_sorted):
    """
    Recibe un DataFrame ordenado cronológicamente con filas de tipo '_IndRaw'.
    Devuelve una lista de dicts con los indicadores calculados por período.

    Fórmulas (basadas en Balance (2) del Excel):
    - Capital de trabajo      : Activo Circ - Total Pasivo
    - Razón circulante        : Total Activo / Total Pasivo
    - Prueba ácida            : (Activo Circ - Inventarios) / Total Pasivo
    - Razón endeudamiento     : Total Pasivo / Total Activo
    - Días CxC                : PROMEDIO(CxC) / Ingresos_acum × días
    - Días CxP                : PROMEDIO(Proveedores) / SUMA(Compras) × días
    - Rotación de Inventario  : PROMEDIO(Inventarios) / Costos_acum × días
    - Ciclo del Efectivo      : Días CxC - Días CxP + Rot.Inventario
    """
    indicadores_finales = []
    hist_cxc = []
    hist_inv = []
    hist_prov = []
    hist_comp = []

    for _, row in raw_sorted.iterrows():
        mes = row['Mes']
        cxc_val    = float(row['_cxc'])           if pd.notna(row['_cxc'])           else 0.0
        inv_val    = float(row['_inventarios'])    if pd.notna(row['_inventarios'])   else 0.0
        act_circ   = float(row['_activo_circ'])    if pd.notna(row['_activo_circ'])   else 0.0
        tot_activo = float(row['_total_activo'])   if pd.notna(row['_total_activo'])  else 0.0
        pasivo     = float(row['_pasivo'])         if pd.notna(row['_pasivo'])        else 0.0
        proveed    = float(row['_proveedores'])    if pd.notna(row['_proveedores'])   else 0.0
        ing_acum   = float(row['_ingresos_acum'])  if pd.notna(row['_ingresos_acum']) else 0.0
        cos_acum   = float(row['_costos_acum'])    if pd.notna(row['_costos_acum'])   else 0.0
        comp_mes   = float(row['_compras_mes'])    if pd.notna(row['_compras_mes'])   else 0.0

        mes_upper = str(mes).upper().split()[0]
        es_anio   = mes_upper.isdigit()            # "2025" → True, "ENERO" → False
        dias_n    = 360 if es_anio else DIAS_POR_MES.get(mes_upper, 30)

        if es_anio:
            # Año completo (2025): datos directos sin promediar
            prom_cxc  = cxc_val
            prom_inv  = inv_val
            prom_prov = proveed
            sum_comp  = comp_mes
        else:
            # Meses 2026: acumular historial y calcular promedios móviles
            hist_cxc.append(cxc_val)
            hist_inv.append(inv_val)
            hist_prov.append(proveed)
            hist_comp.append(comp_mes)
            n         = len(hist_cxc)
            prom_cxc  = sum(hist_cxc)  / n
            prom_inv  = sum(hist_inv)  / n
            prom_prov = sum(hist_prov) / n
            sum_comp  = sum(hist_comp)

        capital_trabajo     = act_circ - pasivo
        razon_circulante    = tot_activo / pasivo            if pasivo     else 0
        prueba_acida        = (act_circ - inv_val) / pasivo  if pasivo     else 0
        razon_endeudamiento = pasivo / tot_activo             if tot_activo else 0
        dias_cxc            = (prom_cxc  / ing_acum * dias_n) if ing_acum  else 0
        dias_cxp            = (prom_prov / sum_comp * dias_n) if sum_comp  else 0
        rotacion_inv        = (prom_inv  / cos_acum * dias_n) if cos_acum  else 0
        ciclo_efectivo      = dias_cxc - dias_cxp + rotacion_inv

        indicadores_finales.append({
            'Mes': mes, 'Tipo_Reporte': 'Indicadores',
            'Capital de Trabajo':     capital_trabajo,
            'Razón Circulante':       razon_circulante,
            'Prueba Ácida':           prueba_acida,
            'Razón de Endeudamiento': razon_endeudamiento,
            'Días CxC':               dias_cxc,
            'Días CxP':               dias_cxp,
            'Rotación de Inventario': rotacion_inv,
            'Ciclo del Efectivo':     ciclo_efectivo,
        })

    return indicadores_finales

