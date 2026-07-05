"""
flujo.py
========
Cálculo del Estado de Flujo de Efectivo (método indirecto).

Metodología:
  - Período base = primer período cargado (generalmente 2025, el de menor fecha)
  - Variaciones acumuladas vs período base:
      Activos  → variación = -(saldo_mes - saldo_base)   [aumento de activo usa efectivo]
      Pasivos  → variación = +(saldo_mes - saldo_base)   [aumento de pasivo libera efectivo]
  - Dep & Amort = negativo del saldo acumulado de depreciación del mes
    (replica =-Balance!H16: cuenta acreedora, saldo negativo en términos de débito)

Los conceptos se basan en el Balance (2) del Excel, no en número de celda.
"""

import pandas as pd

from core.config import obtener_clave_orden


def calcular_flujo(raw_sorted):
    """
    Recibe un DataFrame ordenado cronológicamente con filas de tipo '_IndRaw'.
    Devuelve una lista de dicts con el Flujo de Efectivo por período.
    """
    flujo_finales = []

    if raw_sorted.empty:
        return flujo_finales

    # Período base: primer registro (menor fecha = 2025 o primer mes cargado)
    base_row = raw_sorted.iloc[0]

    def _b(k):
        return float(base_row[k]) if pd.notna(base_row.get(k)) else 0.0

    base_efectivo   = _b('_flujo_efectivo')
    base_dep        = _b('_flujo_dep')
    base_cxc        = _b('_flujo_cxc')
    base_otras_cxc  = _b('_flujo_otras_cxc')
    base_inv        = _b('_flujo_inv')
    base_eq_comp    = _b('_flujo_eq_comp')
    base_prov       = _b('_flujo_prov')
    base_imp_pagar  = _b('_flujo_imp_pagar')
    base_otros_pas  = _b('_flujo_otros_pas')
    base_cap_social = _b('_flujo_cap_social')

    for _, row in raw_sorted.iterrows():
        mes = row['Mes']

        def _f(k):
            return float(row[k]) if pd.notna(row.get(k)) else 0.0

        # ── Utilidad neta y Depreciación & Amortización ───────────────────────
        util_neta = _f('_flujo_util_neta')
        # La depreciación es cuenta acreedora (saldo positivo al sumar Haber - Debe).
        # En el estado de resultados, la depreciación restó a la utilidad.
        # En el flujo de efectivo indirecto, la depreciación del período se suma como ajuste positivo.
        # Dep & Amort. del período = Variación de la Depreciación Acumulada vs el período base.
        dep_amort  = (_f('_flujo_dep') - base_dep)
        flujo_util = util_neta + dep_amort

        # ── Variaciones acumuladas vs período base ────────────────────────────
        # Activos: aumento usa efectivo → negativo
        var_cxc     = -(_f('_flujo_cxc')      - base_cxc)
        var_otras   = -(_f('_flujo_otras_cxc') - base_otras_cxc)
        var_inv     = -(_f('_flujo_inv')       - base_inv)
        var_eq_comp = -(_f('_flujo_eq_comp')   - base_eq_comp)
        # Pasivos: aumento libera efectivo → positivo
        var_prov    =  (_f('_flujo_prov')      - base_prov)
        var_imp_pag =  (_f('_flujo_imp_pagar') - base_imp_pagar)
        var_otros_p =  (_f('_flujo_otros_pas') - base_otros_pas)
        # Capital social: aumento = entrada de efectivo → positivo
        var_cap_soc =  (_f('_flujo_cap_social') - base_cap_social)

        # ── Subtotales ────────────────────────────────────────────────────────
        cambio_cxc      = var_cxc + var_otras
        cambio_inv      = var_inv
        cambio_pasivos  = var_prov + var_imp_pag + var_otros_p
        cap_trabajo     = cambio_cxc + cambio_inv + cambio_pasivos
        flujo_operativo = flujo_util + cap_trabajo

        otros_activos_lp = 0.0      # sin otras cuentas LP en el catálogo actual
        flujo_inversion  = var_eq_comp + otros_activos_lp
        flujo_op_inv     = flujo_operativo + flujo_inversion

        credito_bancario = 0.0      # sin crédito bancario en el catálogo actual
        dividendos       = 0.0      # sin dividendos en el catálogo actual
        flujo_financ     = credito_bancario + var_cap_soc + dividendos

        flujo_neto  = flujo_op_inv + flujo_financ
        saldo_final = flujo_neto + base_efectivo

        flujo_finales.append({
            'Mes': mes, 'Tipo_Reporte': 'Flujo',
            'Utilidad (pérdida) neta':                                 util_neta,
            '+ Dep. & Amort.':                                         dep_amort,
            'Flujo de efectivo de la utilidad':                        flujo_util,
            'Cambios en cuentas por cobrar':                           cambio_cxc,
            'Cambios en inventarios':                                  cambio_inv,
            'Cambios en proveedores':                                  cambio_pasivos,
            'Cambios en capital de trabajo':                           cap_trabajo,
            'Flujo de efectivo de actividades operativas':             flujo_operativo,
            'Cambio en activos fijos':                                 var_eq_comp,
            'Cambio en otros activos de largo plazo':                  otros_activos_lp,
            'Flujo de efectivo de actividades de inversión':           flujo_inversion,
            'Flujo de efectivo de actividades operativas + inversión':  flujo_op_inv,
            'Cambio en crédito bancario':                              credito_bancario,
            'Cambio en capital social':                                var_cap_soc,
            'Pago de dividendos':                                      dividendos,
            'Flujo de efectivo de actividades de financiamiento':      flujo_financ,
            'Flujo de efectivo neto':                                  flujo_neto,
            'Saldo al inicio':                                         base_efectivo,
            'Saldo final':                                             saldo_final,
        })

    return flujo_finales

