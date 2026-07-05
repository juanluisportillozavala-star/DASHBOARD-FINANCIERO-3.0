"""
callbacks/cb_upload.py
======================
Callback de carga de archivos Excel (balanzas).
Procesa cada archivo, calcula indicadores y flujo de efectivo,
y almacena el resultado en dcc.Store para el resto de callbacks.
"""

import io
import pandas as pd
from dash import Input, Output, State, html

from core.config import obtener_clave_orden
from core.procesador import procesar_archivo_bytes
from core.indicadores import calcular_indicadores
from core.flujo import calcular_flujo


def registrar_cb_upload(app):

    @app.callback(
        Output('df-store', 'data'),
        Output('upload-status', 'children'),
        Output('mes-filter', 'options'),
        Input('upload-data', 'contents'),
        State('upload-data', 'filename')
    )
    def handle_upload(upload_contents, upload_names):
        if not upload_contents or not upload_names:
            return None, '', []

        resultados = []
        valid_files = [
            (c, n) for c, n in zip(upload_contents, upload_names)
            if n.lower().endswith('.xlsx')
        ]

        for content, name in valid_files:
            try:
                acum, mens, bal, ind = procesar_archivo_bytes(content, name)
                resultados.extend([acum, mens, bal, ind])
            except Exception as e:
                return None, html.Div(
                    f"Error procesando {name}: {e}",
                    style={'color': '#EF4444'}
                ), []

        df_raw = pd.DataFrame(resultados)

        # ── Extraer filas crudas y ordenar cronológicamente ──────────────────
        raw = df_raw[df_raw['Tipo_Reporte'] == '_IndRaw'].copy()
        raw_sorted = raw.sort_values(
            'Mes', key=lambda s: s.map(obtener_clave_orden)
        ).reset_index(drop=True)

        # ── Calcular Indicadores Financieros ─────────────────────────────────
        indicadores_finales = calcular_indicadores(raw_sorted)

        # ── Calcular Flujo de Efectivo ────────────────────────────────────────
        raw_sorted_flujo = raw.sort_values(
            'Mes', key=lambda s: s.map(obtener_clave_orden)
        ).reset_index(drop=True)
        flujo_finales = calcular_flujo(raw_sorted_flujo)

        # ── Ensamblar DataFrame final ─────────────────────────────────────────
        df_sin_raw = df_raw[df_raw['Tipo_Reporte'] != '_IndRaw']
        df_ind     = pd.DataFrame(indicadores_finales)
        df_flu     = pd.DataFrame(flujo_finales) if flujo_finales else pd.DataFrame()
        df         = pd.concat([df_sin_raw, df_ind, df_flu], ignore_index=True)

        # Reordenar columnas: Mes y Tipo_Reporte al frente
        cols = df.columns.tolist()
        if 'Mes' in cols:
            cols.insert(0, cols.pop(cols.index('Mes')))
        if 'Tipo_Reporte' in cols:
            cols.insert(0, cols.pop(cols.index('Tipo_Reporte')))
        df = df[cols]

        meses_unicos = sorted(df['Mes'].unique(), key=obtener_clave_orden)
        mes_options  = [{'label': m, 'value': m} for m in meses_unicos]

        status_msg = html.Div(
            f'✓ {len(valid_files)} archivos procesados con éxito. Balance calculado con reglas actualizadas.',
            style={'color': '#10B981', 'padding': '10px 0'}
        )
        return df.to_json(date_format='iso', orient='split'), status_msg, mes_options

