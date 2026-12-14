"""
flujo.py
========
Cálculo del Estado de Flujo de Efectivo (método indirecto).

Metodología:
  - Período base = cierre del año anterior (2026 se compara vs cierre 2025,
    2027 vs cierre 2026, etc.). El año más antiguo usa su propia apertura.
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

    # Cierre de cada año = su última fila (el DataFrame viene ordenado ascendente,
    # así que la última asignación por año queda con la fila de mayor fecha).
    filas = [r for _, r in raw_sorted.iterrows()]
    cierre_anio = {}
    for r in filas:
        cierre_anio[r.get('_anio')] = r
    primera = filas[0]

    for row in filas:
        mes  = row['Mes']
        anio = row.get('_anio')

        # Período base = cierre del año anterior (2026 vs cierre 2025, 2027 vs
        # cierre 2026, etc.). Si no existe (año más antiguo cargado), se usa el
        # propio período de apertura.
        base_row = cierre_anio.get(anio - 1) if pd.notna(anio) else None
        if base_row is None:
            base_row = primera

        def _f(k, r=row):
            return float(r[k]) if pd.notna(r.get(k)) else 0.0

        def _b(k, r=base_row):
            return float(r[k]) if pd.notna(r.get(k)) else 0.0

        base_efectivo    = _b('_flujo_efectivo')
        base_dep         = _b('_flujo_dep')
        base_cxc         = _b('_flujo_cxc')
        base_imp_rec     = _b('_flujo_imp_recuperar')
        base_otras_cxc   = _b('_flujo_otras_cxc')
        base_inv         = _b('_flujo_inv')
        base_eq_comp     = _b('_flujo_eq_comp')
        base_prov        = _b('_flujo_prov')
        base_acreedores  = _b('_flujo_acreedores')
        base_imp_pagar   = _b('_flujo_imp_pagar')
        base_otros_pas   = _b('_flujo_otros_pas')
        base_cap_social  = _b('_flujo_cap_social')
        base_credito_banc = _b('_flujo_credito_banc')
        base_res_acum    = _b('_flujo_res_acum')
        base_util_neta   = _b('_flujo_util_neta')   # resultado del año base

        # ── Utilidad neta y Depreciación & Amortización ───────────────────────
        util_neta = _f('_flujo_util_neta')
        # La depreciación es cuenta acreedora (saldo positivo al sumar Haber - Debe).
        # En el estado de resultados, la depreciación restó a la utilidad.
        # En el flujo de efectivo indirecto, la depreciación del período se suma como ajuste positivo.
        # Dep & Amort. del período = negativo de la variación de la Depreciación
        # Acumulada vs el período base (replica =-(F17-D17) del Excel).
        dep_amort  = -(_f('_flujo_dep') - base_dep)
        flujo_util = util_neta + dep_amort

        # ── Variaciones acumuladas vs período base ────────────────────────────
        # Activos: aumento usa efectivo → negativo
        var_cxc     = -(_f('_flujo_cxc')          - base_cxc)
        var_imp_rec = -(_f('_flujo_imp_recuperar') - base_imp_rec)
        var_otras   = -(_f('_flujo_otras_cxc')    - base_otras_cxc)
        var_inv     = -(_f('_flujo_inv')          - base_inv)
        var_eq_comp = -(_f('_flujo_eq_comp')      - base_eq_comp)
        # Pasivos: aumento libera efectivo → positivo
        var_prov       =  (_f('_flujo_prov')       - base_prov)
        var_acreedores =  (_f('_flujo_acreedores') - base_acreedores)
        var_imp_pag    =  (_f('_flujo_imp_pagar')  - base_imp_pagar)
        var_otros_p    =  (_f('_flujo_otros_pas')  - base_otros_pas)
        # Capital social: aumento = entrada de efectivo → positivo
        var_cap_soc =  (_f('_flujo_cap_social') - base_cap_social)

        # Ajustes a resultados de ejercicios anteriores: variación de Resultados
        # Acumulados vs base, menos el resultado del año base (que se traspasa a
        # resultados acumulados y no es movimiento de efectivo). Replica
        # =+Balance!J34-Balance!$D$35.
        ajustes = (_f('_flujo_res_acum') - base_res_acum) - base_util_neta

        # ── Subtotales ────────────────────────────────────────────────────────
        cambio_cxc      = var_cxc + var_imp_rec + var_otras
        cambio_inv      = var_inv
        cambio_pasivos  = var_prov + var_acreedores + var_imp_pag + var_otros_p
        cap_trabajo     = cambio_cxc + cambio_inv + cambio_pasivos
        flujo_operativo = flujo_util + cap_trabajo

        otros_activos_lp = 0.0      # sin otras cuentas LP en el catálogo actual
        flujo_inversion  = var_eq_comp + otros_activos_lp
        flujo_op_inv     = flujo_operativo + flujo_inversion

        # Crédito bancario (préstamo): variación del saldo vs el período base.
        credito_bancario = (_f('_flujo_credito_banc') - base_credito_banc)
        dividendos       = 0.0      # sin dividendos en el catálogo actual
        flujo_financ     = credito_bancario + var_cap_soc + ajustes + dividendos

        flujo_neto  = flujo_op_inv + flujo_financ
        saldo_final = flujo_neto + base_efectivo

        # Amarre: saldo bancos = efectivo real del período; diferencia debe ≈ 0.
        saldo_bancos = _f('_flujo_efectivo')
        diferencia   = saldo_final - saldo_bancos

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
            'Ajustes a resultados de ejercicios anteriores':           ajustes,
            'Pago de dividendos':                                      dividendos,
            'Flujo de efectivo de actividades de financiamiento':      flujo_financ,
            'Flujo de efectivo neto':                                  flujo_neto,
            'Saldo al inicio':                                         base_efectivo,
            'Saldo final':                                             saldo_final,
            'Saldo bancos':                                            saldo_bancos,
            'Diferencia':                                              diferencia,
        })

    return flujo_finales


def calcular_flujo_mensual(raw_sorted):
    """
    Flujo de Efectivo MENSUAL (método indirecto, variación mes vs mes).

    A diferencia de calcular_flujo (que compara cada período contra el período
    base = 2025), aquí cada período se compara contra el período INMEDIATO
    ANTERIOR:
      - Saldo al inicio = efectivo del mes anterior.
      - Utilidad = utilidad del mes (variación de la utilidad acumulada vs el mes
        anterior). Al cambiar de año se reinicia: el primer mes del año toma su
        utilidad acumulada directa (no se le resta el acumulado del año previo).
      - Cambios en activos/pasivos = variación del saldo vs el mes anterior.

    Replica las hojas 'Flujo mensual' del Excel de referencia.
    """
    flujo_finales = []

    if raw_sorted.empty:
        return flujo_finales

    filas = [row for _, row in raw_sorted.iterrows()]

    for i, row in enumerate(filas):
        mes = row['Mes']

        def _f(k, r=row):
            return float(r[k]) if pd.notna(r.get(k)) else 0.0

        # Período base = el inmediato anterior. El primer registro (2025) se
        # compara consigo mismo (todas las variaciones = 0), igual que la base
        # del flujo acumulado.
        prev = row if i == 0 else filas[i - 1]

        def _p(k, r=prev):
            return float(r[k]) if pd.notna(r.get(k)) else 0.0

        # ── Utilidad neta del mes (con reinicio al cambiar de año) ────────────
        mismo_anio = (i != 0) and (row.get('_anio') == prev.get('_anio'))
        if mismo_anio:
            util_neta = _f('_flujo_util_neta') - _p('_flujo_util_neta')
        else:
            # Primer mes del año (o período base): la utilidad acumulada ya es
            # la del mes.
            util_neta = _f('_flujo_util_neta')

        # ── Dep & Amort del mes = negativo de la variación de la dep. acumulada
        dep_amort  = -(_f('_flujo_dep') - _p('_flujo_dep'))
        flujo_util = util_neta + dep_amort

        # ── Variaciones vs mes anterior ──────────────────────────────────────
        # Activos: aumento usa efectivo → negativo
        var_cxc     = -(_f('_flujo_cxc')           - _p('_flujo_cxc'))
        var_imp_rec = -(_f('_flujo_imp_recuperar') - _p('_flujo_imp_recuperar'))
        var_otras   = -(_f('_flujo_otras_cxc')     - _p('_flujo_otras_cxc'))
        var_inv     = -(_f('_flujo_inv')           - _p('_flujo_inv'))
        var_eq_comp = -(_f('_flujo_eq_comp')       - _p('_flujo_eq_comp'))
        # Pasivos: aumento libera efectivo → positivo
        var_prov       =  (_f('_flujo_prov')       - _p('_flujo_prov'))
        var_acreedores =  (_f('_flujo_acreedores') - _p('_flujo_acreedores'))
        var_imp_pag    =  (_f('_flujo_imp_pagar')  - _p('_flujo_imp_pagar'))
        var_otros_p    =  (_f('_flujo_otros_pas')  - _p('_flujo_otros_pas'))
        # Capital social: aumento = entrada de efectivo → positivo
        var_cap_soc =  (_f('_flujo_cap_social') - _p('_flujo_cap_social'))

        # Ajustes a resultados de ejercicios anteriores: variación de Resultados
        # Acumulados vs mes anterior. Al cambiar de año se descuenta el resultado
        # del año previo (traspaso contable, no es efectivo).
        ajustes = (_f('_flujo_res_acum') - _p('_flujo_res_acum'))
        if (i != 0) and not mismo_anio:
            ajustes -= _p('_flujo_util_neta')

        # ── Subtotales ───────────────────────────────────────────────────────
        cambio_cxc      = var_cxc + var_imp_rec + var_otras
        cambio_inv      = var_inv
        cambio_pasivos  = var_prov + var_acreedores + var_imp_pag + var_otros_p
        cap_trabajo     = cambio_cxc + cambio_inv + cambio_pasivos
        flujo_operativo = flujo_util + cap_trabajo

        otros_activos_lp = 0.0
        flujo_inversion  = var_eq_comp + otros_activos_lp
        flujo_op_inv     = flujo_operativo + flujo_inversion

        # Crédito bancario (préstamo): variación del saldo vs el mes anterior.
        credito_bancario = (_f('_flujo_credito_banc') - _p('_flujo_credito_banc'))
        dividendos       = 0.0
        flujo_financ     = credito_bancario + var_cap_soc + ajustes + dividendos

        flujo_neto   = flujo_op_inv + flujo_financ
        saldo_inicio = _p('_flujo_efectivo')      # efectivo del mes anterior
        saldo_final  = flujo_neto + saldo_inicio

        # Amarre: saldo bancos = efectivo real del período; diferencia debe ≈ 0.
        saldo_bancos = _f('_flujo_efectivo')
        diferencia   = saldo_final - saldo_bancos

        flujo_finales.append({
            'Mes': mes, 'Tipo_Reporte': 'Flujo Mensual',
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
            'Ajustes a resultados de ejercicios anteriores':           ajustes,
            'Pago de dividendos':                                      dividendos,
            'Flujo de efectivo de actividades de financiamiento':      flujo_financ,
            'Flujo de efectivo neto':                                  flujo_neto,
            'Saldo al inicio':                                         saldo_inicio,
            'Saldo final':                                             saldo_final,
            'Saldo bancos':                                            saldo_bancos,
            'Diferencia':                                              diferencia,
        })

    return flujo_finales