"""
indicadores.py
==============
Cálculo de los 8 Indicadores Financieros a partir de los datos crudos (_IndRaw)
extraídos de cada balanza mensual.

CORRECCIÓN: Se añade un reinicio de historial al cambiar de año para evitar 
que meses de años anteriores (ej. Dic-25) contaminen los promedios del año actual (2026).
"""

import pandas as pd


def calcular_indicadores(raw_sorted):
    """
    Recibe un DataFrame ordenado cronológicamente con filas de tipo '_IndRaw'.
    """

    indicadores_finales = []

    # Historiales para calcular los promedios y sumas acumuladas
    hist_cxc = []
    hist_inv = []
    hist_prov = []
    hist_comp = []
    
    # Variable para rastrear el año de la fila anterior
    ultimo_anio = None

    for _, row in raw_sorted.iterrows():

        mes = row["Mes"]
        mes_num = row.get("_mes_num")
        anio = row.get("_anio")

        # ============================================================
        # DETECCIÓN DE CAMBIO DE AÑO (CORRECCIÓN PRINCIPAL)
        # ============================================================
        # Si veníamos procesando un año (ej. 2025) y pasamos a otro (ej. 2026),
        # limpiamos los historiales para empezar desde cero.
        if ultimo_anio is not None and anio != ultimo_anio:
            hist_cxc = []
            hist_inv = []
            hist_prov = []
            hist_comp = []
        
        # Actualizamos el año de control
        ultimo_anio = anio

        cxc_val = float(row["_cxc"]) if pd.notna(row["_cxc"]) else 0.0
        inv_val = float(row["_inventarios"]) if pd.notna(row["_inventarios"]) else 0.0
        act_circ = float(row["_activo_circ"]) if pd.notna(row["_activo_circ"]) else 0.0
        tot_activo = float(row["_total_activo"]) if pd.notna(row["_total_activo"]) else 0.0
        pasivo = float(row["_pasivo"]) if pd.notna(row["_pasivo"]) else 0.0
        proveed = float(row["_proveedores"]) if pd.notna(row["_proveedores"]) else 0.0
        ing_acum = float(row["_ingresos_acum"]) if pd.notna(row["_ingresos_acum"]) else 0.0
        cos_acum = float(row["_costos_acum"]) if pd.notna(row["_costos_acum"]) else 0.0
        comp_mes = float(row["_compras_mes"]) if pd.notna(row["_compras_mes"]) else 0.0

        # Determinar días acumulados del periodo (30, 60, 90, etc.)
        if pd.isna(mes_num):
            es_anio = True
            dias_n = 360
        else:
            es_anio = False
            dias_n = int(mes_num) * 30

        # ============================================================
        # Lógica de Promedios y Sumas Acumuladas
        # ============================================================
        if es_anio:
            # Si es el cierre de un año completo, se toman los valores directos
            prom_cxc = cxc_val
            prom_inv = inv_val
            prom_prov = proveed
            sum_comp = comp_mes
        else:
            # Al haber limpiado las listas arriba si cambió el año, 
            # enero de 2026 entrará aquí completamente solo.
            hist_cxc.append(cxc_val)
            hist_inv.append(inv_val)
            hist_prov.append(proveed)
            hist_comp.append(comp_mes)

            n = len(hist_cxc)

            # Promedios móviles acumulados del año actual
            prom_cxc = sum(hist_cxc) / n
            prom_inv = sum(hist_inv) / n
            prom_prov = sum(hist_prov) / n
            sum_comp = sum(hist_comp)

        # ============================================================
        # Cálculo de Indicadores
        # ============================================================
        capital_trabajo = act_circ - pasivo

        razon_circulante = tot_activo / pasivo if pasivo else 0
        prueba_acida = (act_circ - inv_val) / pasivo if pasivo else 0
        razon_endeudamiento = pasivo / tot_activo if tot_activo else 0

        # 1. Días CxC
        dias_cxc = (prom_cxc / ing_acum) * dias_n if ing_acum else 0

        # 2. Días CxP
        dias_cxp = (prom_prov / sum_comp) * dias_n if sum_comp else 0

        # 3. Rotación de Inventario
        rotacion_inv = (prom_inv / cos_acum) * dias_n if cos_acum else 0

        # Ciclo del Efectivo
        ciclo_efectivo = dias_cxc - dias_cxp + rotacion_inv

        indicadores_finales.append({
            "Mes": mes,
            "Tipo_Reporte": "Indicadores",
            "Capital de Trabajo": capital_trabajo,
            "Razón Circulante": razon_circulante,
            "Prueba Ácida": prueba_acida,
            "Razón de Endeudamiento": razon_endeudamiento,
            "Días CxC": dias_cxc,
            "Días CxP": dias_cxp,
            "Rotación de Inventario": rotacion_inv,
            "Ciclo del Efectivo": ciclo_efectivo
        })

    return indicadores_finales