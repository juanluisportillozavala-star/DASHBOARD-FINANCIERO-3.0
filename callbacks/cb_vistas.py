"""
callbacks/cb_vistas.py
======================
Callbacks de visualización principal:
  - toggle_balance_subtabs : muestra/oculta el selector de secciones del balance
  - update_controls        : pobla el dropdown de métricas y columnas visibles
  - update_views           : actualiza la tabla principal y el gráfico
"""

import io
import pandas as pd
import plotly.graph_objs as go
from dash import Input, Output, State, html, dcc, dash_table

from core.config import BALANCE_SECCIONES, obtener_clave_orden, interpretar_mes


# Estilos de la tabla según cuántos meses se muestren.
# Con un solo mes se ajusta al contenido y se centra (no se estira a lo ancho).
_FIXED_NORMAL = {'headers': True, 'data': 1}
_FIXED_COMPACTO = {'headers': True, 'data': 0}
_STYLE_TABLE_NORMAL = {
    'width': '100%', 'minWidth': '100%',
    'overflowX': 'auto', 'maxHeight': '600px', 'overflowY': 'auto'
}
_STYLE_TABLE_COMPACTO = {
    'width': 'auto', 'maxWidth': '640px', 'margin': '0 auto',
    'overflowX': 'auto', 'maxHeight': '600px', 'overflowY': 'auto'
}


# ── Constantes de formato ────────────────────────────────────────────────────

FLUJO_CONCEPTOS = {
    'Utilidad (pérdida) neta', '+ Dep. & Amort.',
    'Flujo de efectivo de la utilidad', 'Cambios en cuentas por cobrar',
    'Cambios en inventarios', 'Cambios en proveedores',
    'Cambios en capital de trabajo', 'Flujo de efectivo de actividades operativas',
    'Cambio en activos fijos', 'Cambio en otros activos de largo plazo',
    'Flujo de efectivo de actividades de inversión',
    'Flujo de efectivo de actividades operativas + inversión',
    'Cambio en crédito bancario', 'Cambio en capital social', 'Pago de dividendos',
    'Flujo de efectivo de actividades de financiamiento',
    'Flujo de efectivo neto', 'Saldo al inicio', 'Saldo final',
}

INDICADORES_RATIO = {'Razón Circulante', 'Prueba Ácida', 'Razón de Endeudamiento'}
INDICADORES_DIAS  = {'Capital de Trabajo', 'Días CxC', 'Días CxP',
                     'Rotación de Inventario', 'Ciclo del Efectivo'}


# ── Funciones de formato ──────────────────────────────────────────────────────

def fmt_peso(num):
    numero_str = f"-{abs(num):,.0f}" if num < 0 else f"{num:,.0f}"
    return (
        '<div style="display:flex;justify-content:space-between;'
        'font-weight:700;width:100%;">'
        f'<span>$</span><span>{numero_str}</span></div>'
    )

def fmt_pct(num):
    return f'<div style="text-align:right;font-weight:700">{num * 100:,.2f}%</div>'

def fmt_ratio(num):
    return f'<div style="text-align:right;font-weight:700">{num:,.4f}</div>'

def fmt_dias(num):
    return f'<div style="text-align:right;font-weight:700">{round(num):,}</div>'


# ── Helpers ───────────────────────────────────────────────────────────────────

def _leer_df(df_json):
    try:
        return pd.read_json(io.StringIO(df_json), orient='split')
    except Exception:
        return pd.read_json(df_json, orient='split')

def _tipo_de_tab(tab):
    mapa = {
        'acumulado': 'Acumulado', 'mensual': 'Mensual',
        'balance': 'Balance', 'indicadores': 'Indicadores', 'flujo': 'Flujo',
        'flujo_mensual': 'Flujo Mensual'
    }
    return mapa.get(tab, 'Acumulado')


# ── Registro de callbacks ─────────────────────────────────────────────────────

def registrar_cb_vistas(app):

    # ── Mostrar/ocultar sub-secciones del balance ──────────────────────────
    @app.callback(
        Output('balance-subtabs-container', 'style'),
        Input('report-tab', 'value')
    )
    def toggle_balance_subtabs(tab):
        if tab == 'balance':
            return {'display': 'block'}
        return {'display': 'none'}

    # ── Actualizar controles de métricas y columnas ────────────────────────
    @app.callback(
        Output('metric-dropdown', 'options'),
        Output('metric-dropdown', 'value'),
        Output('columns-filter', 'options'),
        Output('columns-filter', 'value'),
        Input('df-store', 'data'),
        Input('report-tab', 'value')
    )
    def update_controls(df_json, tab):
        if not df_json:
            return [], None, [], []

        df = _leer_df(df_json)
        filtro_tipo = _tipo_de_tab(tab)
        df = df[df['Tipo_Reporte'] == filtro_tipo].dropna(axis=1, how='all')

        columnas_disponibles = [c for c in df.columns if c not in ['Mes', 'Tipo_Reporte']]
        metric_options = [{'label': m, 'value': m} for m in columnas_disponibles]
        col_options    = [{'label': c, 'value': c} for c in columnas_disponibles]

        if tab == 'balance':
            default_metric = 'Total Activo'
        elif tab in ('indicadores', 'flujo', 'flujo_mensual'):
            default_metric = columnas_disponibles[0] if columnas_disponibles else None
        else:
            default_metric = (
                'Utilidad Neta' if 'Utilidad Neta' in columnas_disponibles
                else (columnas_disponibles[0] if columnas_disponibles else None)
            )

        return metric_options, default_metric, col_options, []

    # ── Actualizar tabla principal y gráfico ───────────────────────────────
    @app.callback(
        Output('main-table', 'columns'),
        Output('main-table', 'data'),
        Output('graph-container', 'children'),
        Output('main-table', 'style_data_conditional'),
        Output('main-table', 'style_table'),
        Output('main-table', 'fixed_columns'),
        Input('df-store', 'data'),
        Input('report-tab', 'value'),
        Input('balance-subtab', 'value'),
        Input('metric-dropdown', 'value'),
        Input('chart-type', 'value'),
        Input('mes-filter', 'value'),
        Input('columns-filter', 'value'),
        Input('main-table', 'sort_by')
    )
    def update_views(df_json, tab, balance_subtab, metric, chart_type,
                     meses, cols_seleccionadas, sort_by):
        if not df_json:
            return [], [], html.Div(
                'Esperando carga...', style={'textAlign': 'center', 'color': '#64748B', 'padding': '20px'}
            ), [], _STYLE_TABLE_NORMAL, _FIXED_NORMAL

        df = _leer_df(df_json)
        filtro_tipo = _tipo_de_tab(tab)
        df = df[df['Tipo_Reporte'] == filtro_tipo].dropna(axis=1, how='all')
        df = df.drop('Tipo_Reporte', axis=1, errors='ignore')

        if meses and len(meses) > 0:
            df = df[df['Mes'].isin(meses)]

        if df.empty:
            return [], [], html.Div(
                'Sin datos con los filtros actuales.', style={'color': '#EF4444', 'textAlign': 'center'}
            ), [], _STYLE_TABLE_NORMAL, _FIXED_NORMAL

        # Con un solo mes la tabla se compacta y se centra.
        compacto = (df['Mes'].nunique() == 1)
        estilo_tabla = _STYLE_TABLE_COMPACTO if compacto else _STYLE_TABLE_NORMAL
        fixed_cols = _FIXED_COMPACTO if compacto else _FIXED_NORMAL

        # Ordenar por mes
        df['_sort_key'] = df['Mes'].apply(obtener_clave_orden)
        if sort_by and len(sort_by) > 0:
            col = sort_by[0]['column_id']
            asc = (sort_by[0]['direction'] == 'asc')
            df = df.sort_values('_sort_key' if col == 'Mes' else col, ascending=asc)
        else:
            df = df.sort_values('_sort_key', ascending=True)
        df = df.drop('_sort_key', axis=1)

        # Filtrar secciones del balance
        if tab == 'balance' and balance_subtab and len(balance_subtab) > 0:
            conceptos_union = []
            for sec in ['activo_circulante', 'activo_fijo', 'pasivo_circulante', 'capital_contable']:
                if sec in balance_subtab:
                    for c in BALANCE_SECCIONES[sec]:
                        if c not in conceptos_union:
                            conceptos_union.append(c)
            cols_disponibles = df.columns.tolist()
            cols_seccion = ['Mes'] + [c for c in conceptos_union if c in cols_disponibles]
            df = df[cols_seccion]

        # Preparar display_df
        display_df = df.copy()
        if cols_seleccionadas and tab != 'balance':
            display_df = display_df[
                ['Mes'] + [c for c in cols_seleccionadas if c in display_df.columns]
            ]
        else:
            cols_finales = display_df.columns.tolist()
            if 'Mes' in cols_finales:
                cols_finales.insert(0, cols_finales.pop(cols_finales.index('Mes')))
            display_df = display_df[cols_finales]

        # Transponer: conceptos como filas, meses como columnas
        display_df = display_df.set_index('Mes').T.reset_index()
        display_df = display_df.rename(columns={'index': 'Concepto'})

        pct_concepto_indices = [
            i for i, r in enumerate(display_df['Concepto'].tolist()) if '%' in str(r)
        ]
        mes_cols = [c for c in display_df.columns if c != 'Concepto']

        # Indicadores: insertar una columna de Variación después de cada mes,
        # replicando el formato Importe/Variación del Excel. La variación de cada
        # mes se mide contra el CIERRE DEL AÑO ANTERIOR (2026 vs cierre 2025,
        # 2027 vs cierre 2026, etc.). Para el año más antiguo no hay base previa.
        if tab == 'indicadores' and mes_cols:
            anio_de = {c: interpretar_mes(c)[1] for c in mes_cols}
            # cierre de cada año = su última columna (mes_cols va en orden cronológico)
            cierre_col = {}
            for c in mes_cols:
                cierre_col[anio_de[c]] = c
            orden = ['Concepto']
            for mcol in mes_cols:
                vcol = f'{mcol} Var'
                a = anio_de[mcol]
                base_col = cierre_col.get(a - 1) if a is not None else None
                if base_col is None:
                    display_df[vcol] = None           # sin cierre del año anterior
                else:
                    display_df[vcol] = (
                        pd.to_numeric(display_df[mcol], errors='coerce')
                        - pd.to_numeric(display_df[base_col], errors='coerce')
                    )
                orden.extend([mcol, vcol])
            display_df = display_df[orden]
            mes_cols = [c for c in display_df.columns if c != 'Concepto']

        for col in mes_cols:
            display_df[col] = display_df[col].astype(object)

        # Formatear celdas
        for i, row_concepto in enumerate(display_df['Concepto'].tolist()):
            es_pct         = '%' in str(row_concepto)
            es_ratio       = row_concepto in INDICADORES_RATIO
            es_dias        = row_concepto in (INDICADORES_DIAS - {'Capital de Trabajo'})
            es_cap_trabajo = row_concepto == 'Capital de Trabajo'

            for col in mes_cols:
                raw = display_df.at[i, col]
                try:
                    if raw is None or (isinstance(raw, float) and pd.isna(raw)):
                        display_df.at[i, col] = '-'
                        continue
                    num = float(raw)
                    if es_pct:
                        display_df.at[i, col] = fmt_pct(num)
                    elif es_ratio:
                        display_df.at[i, col] = fmt_ratio(num)
                    elif es_dias:
                        display_df.at[i, col] = fmt_dias(num)
                    elif es_cap_trabajo:
                        display_df.at[i, col] = fmt_peso(num)
                    else:
                        display_df.at[i, col] = fmt_peso(num)
                except (ValueError, TypeError):
                    display_df.at[i, col] = str(raw) if raw is not None else '-'

        # Definir columnas de la tabla
        columns_table = []
        for c in display_df.columns:
            if tab == 'indicadores':
                # Encabezado de dos niveles: mes arriba, Importe/Variación abajo
                if c == 'Concepto':
                    columns_table.append({"name": ["", "Indicador"], "id": c, "type": "text"})
                elif c.endswith(' Var'):
                    columns_table.append({"name": [c[:-4], "Variación"], "id": c,
                                          "type": "text", "presentation": "markdown"})
                else:
                    columns_table.append({"name": [c, "Importe"], "id": c,
                                          "type": "text", "presentation": "markdown"})
            elif c == 'Concepto':
                columns_table.append({"name": "Concepto", "id": c, "type": "text"})
            else:
                columns_table.append({"name": c, "id": c, "type": "text", "presentation": "markdown"})

        # Construir gráfico
        fig = None
        if metric and metric in df.columns and not df.empty:
            df_graph = df.sort_values(by='Mes', key=lambda x: x.apply(obtener_clave_orden))
            x, y = df_graph['Mes'].tolist(), df_graph[metric].tolist()

            if chart_type == 'lines':
                fig = go.Figure(go.Scatter(
                    x=x, y=y, mode='lines+markers',
                    marker={'size': 9, 'color': '#C9A227', 'line': {'width': 2, 'color': '#0B2D5B'}},
                    line={'color': '#0B2D5B', 'width': 3}
                ))
            else:
                fig = go.Figure(go.Bar(
                    x=x, y=y,
                    marker_color='#0B2D5B',
                    marker_line_color='#C9A227', marker_line_width=1.5
                ))

            fig.update_yaxes(tickformat='.1%' if '%' in metric else '$,')
            fig.update_layout(
                title={'text': f"Evolución de {metric} ({filtro_tipo})",
                       'font': {'size': 18, 'color': '#0B2D5B', 'family': 'Segoe UI'}},
                margin={'t': 50, 'b': 40, 'l': 60, 'r': 40},
                hovermode='x unified',
                plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF',
                xaxis={'gridcolor': '#F1F5F9'}, yaxis={'gridcolor': '#F1F5F9'}
            )

        graph = dcc.Graph(figure=fig, config={'displayModeBar': False}) if fig else html.Div()

        # Estilos condicionales
        style_data_cond = [{'if': {'row_index': 'odd'}, 'backgroundColor': '#F8FAFC'}]
        for idx in pct_concepto_indices:
            style_data_cond.append({
                'if': {'row_index': idx},
                'color': '#64748B', 'fontStyle': 'italic', 'backgroundColor': '#F1F5F9'
            })

        return (columns_table, display_df.to_dict('records'), graph,
                style_data_cond, estilo_tabla, fixed_cols)