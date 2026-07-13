"""
callbacks/cb_comparacion.py
===========================
Todos los paneles de comparación entre meses:
  - Mensual       : comp-mes-a / comp-mes-b / btn-comparar
  - Balance       : comp-bal-mes-a / comp-bal-mes-b / btn-comp-balance
  - Indicadores   : comp-ind-mes-a / comp-ind-mes-b / btn-comp-ind
  - Flujo         : comp-flujo-mes-a / comp-flujo-mes-b / btn-comp-flujo
"""

import io
import pandas as pd
import plotly.graph_objs as go
from dash import Input, Output, State, html, dcc, dash_table

from core.config import obtener_clave_orden


# ── Helper: leer DataFrame desde JSON ────────────────────────────────────────

def _leer_df(df_json):
    try:
        return pd.read_json(io.StringIO(df_json), orient='split')
    except Exception:
        return pd.read_json(df_json, orient='split')


# ── Helper: estilos de tabla de comparación ───────────────────────────────────

STYLE_TABLE   = {'overflowX': 'auto', 'borderRadius': '8px', 'border': '1px solid #E2E8F0'}
STYLE_CELL    = {
    'textAlign': 'right', 'padding': '10px 14px',
    'fontFamily': 'Segoe UI, sans-serif', 'fontSize': '13px',
    'fontWeight': '600', 'color': '#1E293B',
    'border': '1px solid #E2E8F0', 'minWidth': '130px', 'whiteSpace': 'nowrap'
}
STYLE_HEADER  = {
    'backgroundColor': '#0B2D5B', 'color': 'white',
    'fontWeight': '700', 'textAlign': 'center',
    'border': '1px solid #0B2D5B', 'fontSize': '13px'
}
STYLE_CONCEPTO = {
    'if': {'column_id': 'Concepto'}, 'textAlign': 'left',
    'fontWeight': '800', 'color': '#0B2D5B',
    'backgroundColor': '#F8FAFC', 'minWidth': '200px'
}

COLS_COMPARACION = ['Concepto', 'mes_a', 'mes_b', 'Diferencia', '% Variación']


def _hacer_tabla(data_tabla, columnas_tabla, style_rows, page_size=20):
    return dash_table.DataTable(
        columns=columnas_tabla,
        data=data_tabla,
        style_table=STYLE_TABLE,
        style_cell=STYLE_CELL,
        style_cell_conditional=[STYLE_CONCEPTO],
        style_header=STYLE_HEADER,
        style_data_conditional=style_rows,
        page_action='native', page_size=page_size
    )


def _titulo_comp(mes_a, mes_b):
    return html.Div(f'{mes_a}  ⚖️  {mes_b}', style={
        'fontWeight': '700', 'color': '#0B2D5B', 'fontSize': '14px',
        'marginBottom': '12px', 'paddingBottom': '8px', 'borderBottom': '2px solid #C9A227'
    })


def _fp(n):
    s = f"{abs(round(n)):,}"
    return f"$ -{s}" if n < 0 else f"$  {s}"


# ── Registro de callbacks ─────────────────────────────────────────────────────

def registrar_cb_comparacion(app):

    # ════════════════════════════════════════════════════════════════════
    # COMPARACIÓN MENSUAL
    # ════════════════════════════════════════════════════════════════════

    @app.callback(
        Output('comparacion-container', 'style'),
        Input('report-tab', 'value')
    )
    def toggle_comparacion(tab):
        base = {'padding': '20px 15px 0 15px'}
        return {**base, 'display': 'block'} if tab == 'mensual' else {**base, 'display': 'none'}

    @app.callback(
        Output('comp-mes-a', 'options'),
        Output('comp-mes-b', 'options'),
        Input('df-store', 'data')
    )
    def poblar_dropdowns_comparacion(df_json):
        if not df_json:
            return [], []
        df = _leer_df(df_json)
        df_mens = df[df['Tipo_Reporte'] == 'Mensual']
        meses = sorted(df_mens['Mes'].unique(), key=obtener_clave_orden)
        opts = [{'label': m, 'value': m} for m in meses]
        return opts, opts

    @app.callback(
        Output('comparacion-resultado', 'children'),
        Input('btn-comparar', 'n_clicks'),
        State('df-store', 'data'),
        State('comp-mes-a', 'value'),
        State('comp-mes-b', 'value'),
        prevent_initial_call=True
    )
    def generar_comparacion(n_clicks, df_json, mes_a, mes_b):
        if not df_json or not mes_a or not mes_b:
            return html.Div('Selecciona ambos meses para comparar.',
                            style={'color': '#94A3B8', 'padding': '12px', 'fontStyle': 'italic'})
        if mes_a == mes_b:
            return html.Div('Selecciona dos meses diferentes.',
                            style={'color': '#EF4444', 'padding': '12px', 'fontWeight': '600'})

        df = _leer_df(df_json)
        df_mens = df[df['Tipo_Reporte'] == 'Mensual'].drop('Tipo_Reporte', axis=1, errors='ignore')
        df_mens = df_mens.dropna(axis=1, how='all')
        fila_a  = df_mens[df_mens['Mes'] == mes_a]
        fila_b  = df_mens[df_mens['Mes'] == mes_b]

        if fila_a.empty or fila_b.empty:
            return html.Div('No se encontraron datos para los meses seleccionados.',
                            style={'color': '#EF4444', 'padding': '12px'})

        conceptos = [c for c in df_mens.columns if c != 'Mes']
        filas_tabla, graf_conceptos, graf_a, graf_b = [], [], [], []

        for c in conceptos:
            es_pct = '%' in c
            try:
                val_a = float(fila_a[c].values[0])
                val_b = float(fila_b[c].values[0])
            except Exception:
                val_a, val_b = 0.0, 0.0

            if es_pct:
                fmt_a   = f"{val_a * 100:,.2f}%"
                fmt_b   = f"{val_b * 100:,.2f}%"
                diff    = (val_b - val_a) * 100
                fmt_dif = f"{'+' if diff >= 0 else ''}{diff:,.2f} pp"
                color_dif = '#10B981' if diff >= 0 else '#EF4444'
                variacion = '-'
            else:
                fmt_a = _fp(val_a)
                fmt_b = _fp(val_b)
                diff  = val_b - val_a
                fmt_dif = f"$ +{abs(diff):,.0f}" if diff >= 0 else f"$ -{abs(diff):,.0f}"
                color_dif = '#10B981' if diff >= 0 else '#EF4444'
                variacion = f"+{(diff / val_a * 100):,.1f}%" if val_a != 0 else 'N/A'
                graf_conceptos.append(c)
                graf_a.append(val_a)
                graf_b.append(val_b)

            filas_tabla.append({
                'Concepto': c, mes_a: fmt_a, mes_b: fmt_b,
                'Diferencia': fmt_dif, '% Variación': variacion,
                '_color_dif': color_dif, '_es_pct': es_pct
            })

        style_rows = []
        for idx, fila in enumerate(filas_tabla):
            color = fila['_color_dif']
            if fila['_es_pct']:
                style_rows.append({'if': {'row_index': idx}, 'color': '#64748B',
                                   'fontStyle': 'italic', 'backgroundColor': '#F8FAFC'})
            style_rows.append({'if': {'row_index': idx, 'column_id': 'Diferencia'},
                               'color': color, 'fontWeight': '700'})
            style_rows.append({'if': {'row_index': idx, 'column_id': '% Variación'},
                               'color': color, 'fontWeight': '700'})

        data_tabla  = [{k: v for k, v in f.items() if not k.startswith('_')} for f in filas_tabla]
        cols_tabla  = [
            {'name': 'Concepto',    'id': 'Concepto',    'type': 'text'},
            {'name': mes_a,         'id': mes_a,          'type': 'text'},
            {'name': mes_b,         'id': mes_b,          'type': 'text'},
            {'name': 'Diferencia',  'id': 'Diferencia',   'type': 'text'},
            {'name': '% Variación', 'id': '% Variación',  'type': 'text'},
        ]
        tabla = _hacer_tabla(data_tabla, cols_tabla, style_rows)

        fig_comp = go.Figure()
        fig_comp.add_trace(go.Bar(name=mes_a, x=graf_conceptos, y=graf_a,
                                  marker_color='#0B2D5B', marker_line_color='#C9A227', marker_line_width=1.5))
        fig_comp.add_trace(go.Bar(name=mes_b, x=graf_conceptos, y=graf_b,
                                  marker_color='#C9A227', marker_line_color='#0B2D5B', marker_line_width=1.5))
        fig_comp.update_layout(
            title={'text': f'Comparación: {mes_a}  vs  {mes_b}',
                   'font': {'size': 16, 'color': '#0B2D5B', 'family': 'Segoe UI'}},
            barmode='group', plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF',
            xaxis={'gridcolor': '#F1F5F9', 'tickangle': -30},
            yaxis={'gridcolor': '#F1F5F9', 'tickprefix': '$', 'tickformat': ',.0f'},
            legend={'orientation': 'h', 'y': 1.12, 'x': 0.5, 'xanchor': 'center'},
            margin={'t': 70, 'b': 80, 'l': 60, 'r': 20}, height=400
        )
        return html.Div([
            html.Div([_titulo_comp(mes_a, mes_b), tabla], style={'marginBottom': '28px'}),
            dcc.Graph(figure=fig_comp, config={'displayModeBar': False})
        ])

    # ════════════════════════════════════════════════════════════════════
    # COMPARACIÓN BALANCE
    # ════════════════════════════════════════════════════════════════════

    @app.callback(
        Output('comp-balance-container', 'style'),
        Input('report-tab', 'value')
    )
    def toggle_comp_balance(tab):
        base = {'padding': '20px 15px 0 15px'}
        return {**base, 'display': 'block'} if tab == 'balance' else {**base, 'display': 'none'}

    @app.callback(
        Output('comp-bal-mes-a', 'options'),
        Output('comp-bal-mes-b', 'options'),
        Input('df-store', 'data')
    )
    def poblar_dropdowns_comp_balance(df_json):
        if not df_json:
            return [], []
        df = _leer_df(df_json)
        df_bal = df[df['Tipo_Reporte'] == 'Balance']
        meses  = sorted(df_bal['Mes'].unique(), key=obtener_clave_orden)
        opts   = [{'label': m, 'value': m} for m in meses]
        return opts, opts

    @app.callback(
        Output('comp-balance-resultado', 'children'),
        Input('btn-comp-balance', 'n_clicks'),
        State('df-store', 'data'),
        State('comp-bal-mes-a', 'value'),
        State('comp-bal-mes-b', 'value'),
        prevent_initial_call=True
    )
    def generar_comp_balance(n_clicks, df_json, mes_a, mes_b):
        if not df_json or not mes_a or not mes_b:
            return html.Div('Selecciona ambos meses para comparar.',
                            style={'color': '#94A3B8', 'padding': '12px', 'fontStyle': 'italic'})
        if mes_a == mes_b:
            return html.Div('Selecciona dos meses diferentes.',
                            style={'color': '#EF4444', 'padding': '12px', 'fontWeight': '600'})

        df = _leer_df(df_json)
        df_bal = df[df['Tipo_Reporte'] == 'Balance'].drop('Tipo_Reporte', axis=1, errors='ignore')
        df_bal = df_bal.dropna(axis=1, how='all')
        fila_a = df_bal[df_bal['Mes'] == mes_a]
        fila_b = df_bal[df_bal['Mes'] == mes_b]

        if fila_a.empty or fila_b.empty:
            return html.Div('No se encontraron datos para los meses seleccionados.',
                            style={'color': '#EF4444', 'padding': '12px'})

        conceptos = [c for c in df_bal.columns if c != 'Mes']
        filas_tabla, graf_conceptos, graf_a, graf_b = [], [], [], []

        for c in conceptos:
            es_pct = '%' in c
            try:
                val_a = float(fila_a[c].values[0])
                val_b = float(fila_b[c].values[0])
            except Exception:
                val_a, val_b = 0.0, 0.0

            if es_pct:
                fmt_a   = f"{val_a * 100:,.2f}%"
                fmt_b   = f"{val_b * 100:,.2f}%"
                diff    = (val_b - val_a) * 100
                fmt_dif = f"{'+' if diff >= 0 else ''}{diff:,.2f} pp"
                color_dif = '#10B981' if diff >= 0 else '#EF4444'
                variacion = '-'
            else:
                fmt_a = _fp(val_a)
                fmt_b = _fp(val_b)
                diff  = val_b - val_a
                fmt_dif = f"$ +{abs(diff):,.0f}" if diff >= 0 else f"$ -{abs(diff):,.0f}"
                color_dif = '#10B981' if diff >= 0 else '#EF4444'
                variacion = f"+{(diff / val_a * 100):,.1f}%" if val_a != 0 else 'N/A'
                graf_conceptos.append(c)
                graf_a.append(val_a)
                graf_b.append(val_b)

            filas_tabla.append({
                'Concepto': c, mes_a: fmt_a, mes_b: fmt_b,
                'Diferencia': fmt_dif, '% Variación': variacion,
                '_color_dif': color_dif, '_es_pct': es_pct
            })

        style_rows = []
        for idx, fila in enumerate(filas_tabla):
            color = fila['_color_dif']
            if fila['_es_pct']:
                style_rows.append({'if': {'row_index': idx}, 'color': '#64748B',
                                   'fontStyle': 'italic', 'backgroundColor': '#F8FAFC'})
            style_rows.append({'if': {'row_index': idx, 'column_id': 'Diferencia'},
                               'color': color, 'fontWeight': '700'})
            style_rows.append({'if': {'row_index': idx, 'column_id': '% Variación'},
                               'color': color, 'fontWeight': '700'})

        data_tabla = [{k: v for k, v in f.items() if not k.startswith('_')} for f in filas_tabla]
        cols_tabla  = [
            {'name': 'Concepto',    'id': 'Concepto',    'type': 'text'},
            {'name': mes_a,         'id': mes_a,          'type': 'text'},
            {'name': mes_b,         'id': mes_b,          'type': 'text'},
            {'name': 'Diferencia',  'id': 'Diferencia',   'type': 'text'},
            {'name': '% Variación', 'id': '% Variación',  'type': 'text'},
        ]
        tabla = _hacer_tabla(data_tabla, cols_tabla, style_rows, page_size=25)

        CONCEPTOS_GRAF_BAL = ['Total Activo', 'Total Pasivo', 'Total Capital']
        graf_bal_x, graf_bal_a, graf_bal_b = [], [], []
        for c, va, vb in zip(graf_conceptos, graf_a, graf_b):
            if c in CONCEPTOS_GRAF_BAL:
                graf_bal_x.append(c)
                graf_bal_a.append(va)
                graf_bal_b.append(vb)

        fig_comp = go.Figure()
        fig_comp.add_trace(go.Bar(name=mes_a, x=graf_bal_x, y=graf_bal_a,
                                  marker_color='#0B2D5B', marker_line_color='#C9A227', marker_line_width=1.5))
        fig_comp.add_trace(go.Bar(name=mes_b, x=graf_bal_x, y=graf_bal_b,
                                  marker_color='#C9A227', marker_line_color='#0B2D5B', marker_line_width=1.5))
        fig_comp.update_layout(
            title={'text': f'Comparación Balance: {mes_a}  vs  {mes_b}',
                   'font': {'size': 16, 'color': '#0B2D5B', 'family': 'Segoe UI'}},
            barmode='group', plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF',
            xaxis={'gridcolor': '#F1F5F9', 'tickangle': 0},
            yaxis={'gridcolor': '#F1F5F9', 'tickprefix': '$', 'tickformat': ',.0f'},
            legend={'orientation': 'h', 'y': 1.12, 'x': 0.5, 'xanchor': 'center'},
            margin={'t': 70, 'b': 60, 'l': 60, 'r': 20}, height=400
        )
        return html.Div([
            html.Div([_titulo_comp(mes_a, mes_b), tabla], style={'marginBottom': '28px'}),
            dcc.Graph(figure=fig_comp, config={'displayModeBar': False})
        ])

    # ════════════════════════════════════════════════════════════════════
    # COMPARACIÓN INDICADORES
    # ════════════════════════════════════════════════════════════════════

    @app.callback(
        Output('comp-ind-container', 'style'),
        Input('report-tab', 'value')
    )
    def toggle_comp_ind(tab):
        base = {'padding': '20px 15px 0 15px'}
        return {**base, 'display': 'block'} if tab == 'indicadores' else {**base, 'display': 'none'}

    @app.callback(
        Output('comp-ind-mes-a', 'options'),
        Output('comp-ind-mes-b', 'options'),
        Input('df-store', 'data')
    )
    def poblar_dropdowns_comp_ind(df_json):
        if not df_json:
            return [], []
        df = _leer_df(df_json)
        df_ind = df[df['Tipo_Reporte'] == 'Indicadores']
        meses  = sorted(df_ind['Mes'].unique(), key=obtener_clave_orden)
        opts   = [{'label': m, 'value': m} for m in meses]
        return opts, opts

    @app.callback(
        Output('comp-ind-resultado', 'children'),
        Input('btn-comp-ind', 'n_clicks'),
        State('df-store', 'data'),
        State('comp-ind-mes-a', 'value'),
        State('comp-ind-mes-b', 'value'),
        prevent_initial_call=True
    )
    def generar_comp_ind(n_clicks, df_json, mes_a, mes_b):
        if not df_json or not mes_a or not mes_b:
            return html.Div('Selecciona ambos meses para comparar.',
                            style={'color': '#94A3B8', 'padding': '12px', 'fontStyle': 'italic'})
        if mes_a == mes_b:
            return html.Div('Selecciona dos meses diferentes.',
                            style={'color': '#EF4444', 'padding': '12px', 'fontWeight': '600'})

        df = _leer_df(df_json)
        df_ind = df[df['Tipo_Reporte'] == 'Indicadores'].drop('Tipo_Reporte', axis=1, errors='ignore')
        df_ind = df_ind.dropna(axis=1, how='all')
        fila_a = df_ind[df_ind['Mes'] == mes_a]
        fila_b = df_ind[df_ind['Mes'] == mes_b]

        if fila_a.empty or fila_b.empty:
            return html.Div('No se encontraron datos para los meses seleccionados.',
                            style={'color': '#EF4444', 'padding': '12px'})

        DIAS_CONCEPTOS  = {'Días CxC', 'Días CxP', 'Rotación de Inventario', 'Ciclo del Efectivo'}
        PESO_CONCEPTOS  = {'Capital de Trabajo'}
        LIQUIDEZ_CONCEPTOS = {'Razón Circulante', 'Prueba Ácida', 'Razón de Endeudamiento'}

        conceptos = [c for c in df_ind.columns if c != 'Mes']
        filas_tabla = []
        
        # Listas separadas para las dos gráficas
        graf_liq_x, graf_liq_a, graf_liq_b = [], [], []
        graf_ciclo_x, graf_ciclo_a, graf_ciclo_b = [], [], []

        for c in conceptos:
            try:
                val_a = float(fila_a[c].values[0])
                val_b = float(fila_b[c].values[0])
            except Exception:
                val_a, val_b = 0.0, 0.0

            diff = val_b - val_a
            color_dif = '#10B981' if diff >= 0 else '#EF4444'

            # Formateo para la tabla general (se mantiene unida)
            if c in DIAS_CONCEPTOS:
                fmt_a   = f"{round(val_a):,}"
                fmt_b   = f"{round(val_b):,}"
                fmt_dif = f"{'+' if diff >= 0 else ''}{round(diff):,} días"
                variacion = f"+{(diff / val_a * 100):,.1f}%" if val_a != 0 else 'N/A'
                # Agregamos datos a la gráfica de ciclo
                graf_ciclo_x.append(c)
                graf_ciclo_a.append(val_a)
                graf_ciclo_b.append(val_b)
            elif c in PESO_CONCEPTOS:
                fmt_a   = _fp(val_a)
                fmt_b   = _fp(val_b)
                fmt_dif = f"$ +{abs(round(diff)):,}" if diff >= 0 else f"$ -{abs(round(diff)):,}"
                variacion = f"+{(diff / val_a * 100):,.1f}%" if val_a != 0 else 'N/A'
            elif c in LIQUIDEZ_CONCEPTOS:
                fmt_a   = f"{val_a:,.4f}"
                fmt_b   = f"{val_b:,.4f}"
                fmt_dif = f"{'+' if diff >= 0 else ''}{diff:,.4f}"
                variacion = f"+{(diff / val_a * 100):,.1f}%" if val_a != 0 else 'N/A'
                # Agregamos datos a la gráfica de liquidez
                graf_liq_x.append(c)
                graf_liq_a.append(val_a)
                graf_liq_b.append(val_b)
            else:
                fmt_a   = f"{val_a:,.4f}"
                fmt_b   = f"{val_b:,.4f}"
                fmt_dif = f"{'+' if diff >= 0 else ''}{diff:,.4f}"
                variacion = f"+{(diff / val_a * 100):,.1f}%" if val_a != 0 else 'N/A'

            filas_tabla.append({
                'Concepto': c, mes_a: fmt_a, mes_b: fmt_b,
                'Diferencia': fmt_dif, '% Variación': variacion, '_color': color_dif
            })

        # Estilos y creación de la tabla
        style_rows = [{'if': {'row_index': 'odd'}, 'backgroundColor': '#F8FAFC'}]
        for idx, fila in enumerate(filas_tabla):
            style_rows.append({'if': {'row_index': idx, 'column_id': 'Diferencia'},
                               'color': fila['_color'], 'fontWeight': '700'})
            style_rows.append({'if': {'row_index': idx, 'column_id': '% Variación'},
                               'color': fila['_color'], 'fontWeight': '700'})

        data_tabla = [{k: v for k, v in f.items() if k != '_color'} for f in filas_tabla]
        cols_tabla = [
            {'name': 'Concepto',    'id': 'Concepto',    'type': 'text'},
            {'name': mes_a,         'id': mes_a,          'type': 'text'},
            {'name': mes_b,         'id': mes_b,          'type': 'text'},
            {'name': 'Diferencia',  'id': 'Diferencia',   'type': 'text'},
            {'name': '% Variación', 'id': '% Variación',  'type': 'text'},
        ]
        tabla = _hacer_tabla(data_tabla, cols_tabla, style_rows)

        # ==========================================
        # GRÁFICA 1: RAZONES DE LIQUIDEZ
        # ==========================================
        fig_liq = go.Figure()
        fig_liq.add_trace(go.Bar(name=mes_a, x=graf_liq_x, y=graf_liq_a,
                                  marker_color='#0B2D5B', marker_line_color='#C9A227', marker_line_width=1.5))
        fig_liq.add_trace(go.Bar(name=mes_b, x=graf_liq_x, y=graf_liq_b,
                                  marker_color='#C9A227', marker_line_color='#0B2D5B', marker_line_width=1.5))
        fig_liq.update_layout(
            barmode='group', plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF',
            xaxis={'gridcolor': '#F1F5F9'},
            yaxis={'gridcolor': '#F1F5F9', 'tickformat': ',.2f'},
            legend={'orientation': 'h', 'y': 1.12, 'x': 0.5, 'xanchor': 'center'},
            margin={'t': 40, 'b': 40, 'l': 40, 'r': 20}, height=350
        )

        # ==========================================
        # GRÁFICA 2: CICLO DEL EFECTIVO (DÍAS)
        # ==========================================
        fig_ciclo = go.Figure()
        fig_ciclo.add_trace(go.Bar(name=mes_a, x=graf_ciclo_x, y=graf_ciclo_a,
                                  marker_color='#0B2D5B', marker_line_color='#C9A227', marker_line_width=1.5))
        fig_ciclo.add_trace(go.Bar(name=mes_b, x=graf_ciclo_x, y=graf_ciclo_b,
                                  marker_color='#C9A227', marker_line_color='#0B2D5B', marker_line_width=1.5))
        fig_ciclo.update_layout(
            barmode='group', plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF',
            xaxis={'gridcolor': '#F1F5F9'},
            yaxis={'gridcolor': '#F1F5F9', 'tickformat': ',.0f', 'ticksuffix': ' d'},
            legend={'orientation': 'h', 'y': 1.12, 'x': 0.5, 'xanchor': 'center'},
            margin={'t': 40, 'b': 40, 'l': 40, 'r': 20}, height=350
        )

        # Estilos para las pestañas de Dash
        tab_style = {
            'borderBottom': '1px solid #E2E8F0',
            'padding': '12px 24px',
            'fontWeight': '600',
            'color': '#64748B',
            'backgroundColor': '#F8FAFC',
            'borderRadius': '8px 8px 0px 0px',
        }

        tab_selected_style = {
            'borderTop': '3px solid #0B2D5B',
            'borderBottom': '3px solid #C9A227',
            'backgroundColor': '#FFFFFF',
            'color': '#0B2D5B',
            'fontWeight': '700',
            'padding': '11px 24px',
            'borderRadius': '8px 8px 0px 0px',
        }

        # Contenedor final con la tabla y las pestañas que agrupan las gráficas
        return html.Div([
            html.Div([_titulo_comp(mes_a, mes_b), tabla], style={'marginBottom': '28px'}),
            dcc.Tabs([
                dcc.Tab(label='Razones de Liquidez', style=tab_style, selected_style=tab_selected_style, children=[
                    html.Div(dcc.Graph(figure=fig_liq, config={'displayModeBar': False}), style={'padding': '20px', 'border': '1px solid #E2E8F0', 'borderTop': 'none'})
                ]),
                dcc.Tab(label='Ciclo del Efectivo', style=tab_style, selected_style=tab_selected_style, children=[
                    html.Div(dcc.Graph(figure=fig_ciclo, config={'displayModeBar': False}), style={'padding': '20px', 'border': '1px solid #E2E8F0', 'borderTop': 'none'})
                ]),
            ], style={'fontFamily': 'Segoe UI, sans-serif'})
        ])

    # ════════════════════════════════════════════════════════════════════
    # COMPARACIÓN FLUJO
    # ════════════════════════════════════════════════════════════════════

    @app.callback(
        Output('comp-flujo-container', 'style'),
        Input('report-tab', 'value')
    )
    def toggle_comp_flujo(tab):
        base = {'padding': '20px 15px 0 15px'}
        return {**base, 'display': 'block'} if tab == 'flujo' else {**base, 'display': 'none'}

    @app.callback(
        Output('comp-flujo-mes-a', 'options'),
        Output('comp-flujo-mes-b', 'options'),
        Input('df-store', 'data')
    )
    def poblar_dropdowns_comp_flujo(df_json):
        if not df_json:
            return [], []
        df = _leer_df(df_json)
        df_flu = df[df['Tipo_Reporte'] == 'Flujo']
        meses  = sorted(df_flu['Mes'].unique(), key=obtener_clave_orden)
        opts   = [{'label': m, 'value': m} for m in meses]
        return opts, opts

    @app.callback(
        Output('comp-flujo-resultado', 'children'),
        Input('btn-comp-flujo', 'n_clicks'),
        State('df-store', 'data'),
        State('comp-flujo-mes-a', 'value'),
        State('comp-flujo-mes-b', 'value'),
        prevent_initial_call=True
    )
    def generar_comp_flujo(n_clicks, df_json, mes_a, mes_b):
        if not df_json or not mes_a or not mes_b:
            return html.Div('Selecciona ambos meses para comparar.',
                            style={'color': '#94A3B8', 'padding': '12px', 'fontStyle': 'italic'})
        if mes_a == mes_b:
            return html.Div('Selecciona dos meses diferentes.',
                            style={'color': '#EF4444', 'padding': '12px', 'fontWeight': '600'})

        df = _leer_df(df_json)
        df_flu = df[df['Tipo_Reporte'] == 'Flujo'].drop('Tipo_Reporte', axis=1, errors='ignore')
        df_flu = df_flu.dropna(axis=1, how='all')
        fila_a = df_flu[df_flu['Mes'] == mes_a]
        fila_b = df_flu[df_flu['Mes'] == mes_b]

        if fila_a.empty or fila_b.empty:
            return html.Div('No se encontraron datos.', style={'color': '#EF4444', 'padding': '12px'})

        GRAF_CONCEPTOS = {
            'Flujo de efectivo de actividades operativas',
            'Flujo de efectivo de actividades de inversión',
            'Flujo de efectivo de actividades de financiamiento',
            'Flujo de efectivo neto', 'Saldo final'
        }

        conceptos = [c for c in df_flu.columns if c != 'Mes']
        filas_tabla, graf_x, graf_a_vals, graf_b_vals = [], [], [], []

        for c in conceptos:
            try:
                val_a = float(fila_a[c].values[0])
                val_b = float(fila_b[c].values[0])
            except Exception:
                val_a, val_b = 0.0, 0.0

            diff      = val_b - val_a
            color_dif = '#10B981' if diff >= 0 else '#EF4444'
            fmt_dif   = f"$ +{abs(round(diff)):,}" if diff >= 0 else f"$ -{abs(round(diff)):,}"
            variacion = f"+{(diff / val_a * 100):,.1f}%" if val_a != 0 else 'N/A'

            filas_tabla.append({
                'Concepto': c, mes_a: _fp(val_a), mes_b: _fp(val_b),
                'Diferencia': fmt_dif, '% Variación': variacion, '_color': color_dif
            })
            if c in GRAF_CONCEPTOS:
                graf_x.append(c)
                graf_a_vals.append(val_a)
                graf_b_vals.append(val_b)

        style_rows = [{'if': {'row_index': 'odd'}, 'backgroundColor': '#F8FAFC'}]
        for idx, fila in enumerate(filas_tabla):
            style_rows.append({'if': {'row_index': idx, 'column_id': 'Diferencia'},
                               'color': fila['_color'], 'fontWeight': '700'})
            style_rows.append({'if': {'row_index': idx, 'column_id': '% Variación'},
                               'color': fila['_color'], 'fontWeight': '700'})

        data_tabla = [{k: v for k, v in f.items() if k != '_color'} for f in filas_tabla]
        cols_tabla = [
            {'name': 'Concepto',    'id': 'Concepto',    'type': 'text'},
            {'name': mes_a,         'id': mes_a,          'type': 'text'},
            {'name': mes_b,         'id': mes_b,          'type': 'text'},
            {'name': 'Diferencia',  'id': 'Diferencia',   'type': 'text'},
            {'name': '% Variación', 'id': '% Variación',  'type': 'text'},
        ]
        # Ajustar el ancho mínimo de Concepto para textos largos del flujo
        style_concepto_flujo = {**STYLE_CONCEPTO, 'minWidth': '280px'}
        tabla = dash_table.DataTable(
            columns=cols_tabla, data=data_tabla,
            style_table=STYLE_TABLE, style_cell=STYLE_CELL,
            style_cell_conditional=[style_concepto_flujo],
            style_header=STYLE_HEADER,
            style_data_conditional=style_rows,
            page_action='native', page_size=20
        )

        fig_comp = go.Figure()
        fig_comp.add_trace(go.Bar(name=mes_a, x=graf_x, y=graf_a_vals,
                                  marker_color='#0B2D5B', marker_line_color='#C9A227', marker_line_width=1.5))
        fig_comp.add_trace(go.Bar(name=mes_b, x=graf_x, y=graf_b_vals,
                                  marker_color='#C9A227', marker_line_color='#0B2D5B', marker_line_width=1.5))
        fig_comp.update_layout(
            title={'text': f'Comparación Flujo: {mes_a}  vs  {mes_b}',
                   'font': {'size': 16, 'color': '#0B2D5B', 'family': 'Segoe UI'}},
            barmode='group', plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF',
            xaxis={'gridcolor': '#F1F5F9', 'tickangle': -15},
            yaxis={'gridcolor': '#F1F5F9', 'tickprefix': '$', 'tickformat': ',.0f'},
            legend={'orientation': 'h', 'y': 1.12, 'x': 0.5, 'xanchor': 'center'},
            margin={'t': 70, 'b': 80, 'l': 60, 'r': 20}, height=420
        )
        return html.Div([
            html.Div([_titulo_comp(mes_a, mes_b), tabla], style={'marginBottom': '28px'}),
            dcc.Graph(figure=fig_comp, config={'displayModeBar': False})
        ])

