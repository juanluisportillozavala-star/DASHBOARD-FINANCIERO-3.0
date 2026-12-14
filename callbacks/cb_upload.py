"""
callbacks/cb_upload.py
======================
Callback de carga de archivos Excel (balanzas).
Procesa cada archivo, calcula indicadores y flujo de efectivo,
y almacena el resultado en dcc.Store para el resto de callbacks.
"""

import pandas as pd
from dash import Input, Output, State, html

from core.config import obtener_clave_orden
from core.procesador import procesar_archivo_bytes
from core.indicadores import calcular_indicadores
from core.flujo import calcular_flujo, calcular_flujo_mensual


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
            (c, n)
            for c, n in zip(upload_contents, upload_names)
            if n.lower().endswith(".xlsx")
        ]

        for content, name in valid_files:
            try:
                acum, mens, bal, ind = procesar_archivo_bytes(content, name)
                resultados.extend([acum, mens, bal, ind])

            except Exception as e:
                return (
                    None,
                    html.Div(
                        f"Error procesando {name}: {e}",
                        style={"color": "#EF4444"}
                    ),
                    []
                )

        df_raw = pd.DataFrame(resultados)

        # ==========================================================
        # Datos base para Indicadores y Flujo
        # ==========================================================

        raw = (
            df_raw[df_raw["Tipo_Reporte"] == "_IndRaw"]
            .copy()
            .sort_values(
                "Mes",
                key=lambda s: s.map(obtener_clave_orden)
            )
            .reset_index(drop=True)
        )

        # ==========================================================
        # Indicadores
        # ==========================================================

        indicadores_finales = calcular_indicadores(raw)

        # ==========================================================
        # Flujo de efectivo
        # ==========================================================

        flujo_finales = calcular_flujo(raw)

        # ==========================================================
        # Flujo de efectivo MENSUAL (mes vs mes)
        # ==========================================================

        flujo_mensual_finales = calcular_flujo_mensual(raw)

        # ==========================================================
        # Ensamblar DataFrame final
        # ==========================================================

        df_sin_raw = df_raw[df_raw["Tipo_Reporte"] != "_IndRaw"]

        df_ind = pd.DataFrame(indicadores_finales)

        df_flu = (
            pd.DataFrame(flujo_finales)
            if flujo_finales
            else pd.DataFrame()
        )

        df_flu_mensual = (
            pd.DataFrame(flujo_mensual_finales)
            if flujo_mensual_finales
            else pd.DataFrame()
        )

        df = pd.concat(
            [df_sin_raw, df_ind, df_flu, df_flu_mensual],
            ignore_index=True
        )

        # ==========================================================
        # Ordenar cronológicamente
        # ==========================================================

        df = (
            df.assign(
                _orden=df["Mes"].map(obtener_clave_orden)
            )
            .sort_values(
                ["_orden", "Tipo_Reporte"]
            )
            .drop(columns="_orden")
            .reset_index(drop=True)
        )

        # ==========================================================
        # Reordenar columnas
        # ==========================================================

        cols = df.columns.tolist()

        if "Mes" in cols:
            cols.insert(0, cols.pop(cols.index("Mes")))

        if "Tipo_Reporte" in cols:
            cols.insert(0, cols.pop(cols.index("Tipo_Reporte")))

        df = df[cols]

        # ==========================================================
        # Opciones del filtro de meses
        # ==========================================================

        meses_unicos = sorted(
            df["Mes"].unique(),
            key=obtener_clave_orden
        )

        mes_options = [
            {
                "label": mes,
                "value": mes
            }
            for mes in meses_unicos
        ]

        # ==========================================================
        # Mensaje de éxito
        # ==========================================================

        status_msg = html.Div(
            f"✓ {len(valid_files)} archivos procesados con éxito.",
            style={
                "color": "#10B981",
                "padding": "10px 0"
            }
        )

        return (
            df.to_json(
                date_format="iso",
                orient="split"
            ),
            status_msg,
            mes_options,
        )