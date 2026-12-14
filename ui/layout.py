"""
layout.py
=========
Definición completa del layout del Dashboard Dash.
Incluye: header, zona de carga, filtros, pestañas, paneles de comparación y almacén.
"""

from dash import dcc, html, dash_table

from core.config import logo_base64, estilo_tab, estilo_tab_seleccionada


def crear_layout(app):
    """Asigna app.layout con todos los componentes del dashboard."""

    app.index_string = """
<!DOCTYPE html>
<html>
<head>
    {%metas%}
    <title>Dashboard Financiero Ejecutivo</title>
    {%favicon%}
    {%css%}
    <style>
        html, body, #react-entry-point {
            width: 100%; height: 100%; margin: 0; padding: 0;
            background-color: #F8FAFC;
            font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
        }
        .dash-table-container { width: 100% !important; }
        .Select-control { border: 1px solid #E2E8F0 !important; border-radius: 8px !important; }
        .dash-cell div { overflow: hidden; }
        .dash-cell div span { display: inline; }
    </style>
</head>
<body>
    {%app_entry%}
    <footer>{%config%}{%scripts%}{%renderer%}</footer>
</body>
</html>
"""

    app.layout = html.Div([

        # ── HEADER ──────────────────────────────────────────────────────────────
        html.Div([
            html.Div([
                html.Img(
                    src=f"data:image/png;base64,{logo_base64}" if logo_base64 else "",
                    style={
                        'height': '60px', 'marginRight': '20px', 'display': 'inline-block' if logo_base64 else 'none',
                        'backgroundColor': 'white', 'padding': '5px', 'borderRadius': '6px'
                    }
                ),
                html.Div([
                    html.H2("REPORTE FINANCIERO INTEGRAL", style={
                        'color': '#FFFFFF', 'margin': '0', 'fontWeight': '700',
                        'fontSize': '26px', 'letterSpacing': '0.5px'
                    }),
                    html.Div("Resultados y Posición Financiera (Balance General)", style={
                        'color': '#C9A227', 'fontSize': '13px', 'fontWeight': '5px', 'marginTop': '2px'
                    })
                ], style={'display': 'inline-block', 'verticalAlign': 'middle'})
            ], style={'display': 'flex', 'alignItems': 'center'})
        ], style={
            'background': 'linear-gradient(135deg, #0B2D5B 0%, #1E3A61 100%)',
            'padding': '20px 30px', 'borderRadius': '0px 0px 15px 15px',
            'boxShadow': '0 4px 6px -1px rgba(0,0,0,0.1)', 'marginBottom': '25px',
            'borderBottom': '4px solid #C9A227'
        }),

        # ── ZONA DE CARGA ────────────────────────────────────────────────────────
        html.Div([
            html.Label('Carga de Datos Operativos', style={
                'fontWeight': '700', 'color': '#0B2D5B', 'fontSize': '15px',
                'display': 'block', 'marginBottom': '8px'
            }),
            dcc.Upload(
                id='upload-data',
                children=html.Div([
                    html.Span('📂 ', style={'fontSize': '20px', 'marginRight': '8px'}),
                    'Arrastra o selecciona la carpeta con las balanzas (.xlsx)'
                ]),
                style={
                    'width': '100%', 'height': '65px', 'lineHeight': '65px',
                    'borderWidth': '2px', 'borderStyle': 'dashed', 'borderColor': '#0B2D5B',
                    'borderRadius': '10px', 'textAlign': 'center', 'background': '#FFFFFF',
                    'color': '#0B2D5B', 'fontWeight': '600', 'cursor': 'pointer'
                },
                multiple=True, enable_folder_selection=True, accept='.xlsx'
            )
        ], style={'padding': '0 15px', 'marginBottom': '20px'}),

        html.Div(id='upload-status', style={'padding': '0 15px', 'fontWeight': '600', 'color': '#1E293B'}),

        # ── FILTROS Y CONTROLES ──────────────────────────────────────────────────
        html.Div([
            html.Div([
                html.Label('Filtrar por Mes', style={
                    'fontWeight': '600', 'color': '#1E293B', 'marginBottom': '6px', 'display': 'block'
                }),
                dcc.Dropdown(id='mes-filter', multi=True, placeholder='Todos los meses')
            ], style={'width': '23%', 'display': 'inline-block', 'marginRight': '2%'}),

            html.Div([
                html.Label('Conceptos Visibles', style={
                    'fontWeight': '600', 'color': '#1E293B', 'marginBottom': '6px', 'display': 'block'
                }),
                dcc.Dropdown(id='columns-filter', multi=True, placeholder='Todos los conceptos', value=[])
            ], style={'width': '23%', 'display': 'inline-block', 'marginRight': '2%'}),

            html.Div([
                html.Label('Métrica del Gráfico', style={
                    'fontWeight': '600', 'color': '#1E293B', 'marginBottom': '6px', 'display': 'block'
                }),
                dcc.Dropdown(id='metric-dropdown')
            ], style={'width': '23%', 'display': 'inline-block', 'marginRight': '2%'}),

            html.Div([
                html.Label('Tipo de Vista', style={
                    'fontWeight': '600', 'color': '#1E293B', 'marginBottom': '6px', 'display': 'block'
                }),
                dcc.Dropdown(
                    id='chart-type',
                    options=[
                        {'label': 'Líneas de Tendencia', 'value': 'lines'},
                        {'label': 'Barras Comparativas', 'value': 'bars'}
                    ],
                    value='lines', clearable=False
                )
            ], style={'width': '23%', 'display': 'inline-block'}),
        ], style={
            'margin': '15px', 'padding': '20px', 'background': '#FFFFFF',
            'borderRadius': '12px', 'boxShadow': '0 1px 3px rgba(0,0,0,0.05)'
        }),

        # ── PESTAÑAS PRINCIPALES ─────────────────────────────────────────────────
        dcc.Tabs(id='report-tab', value='acumulado', children=[
            dcc.Tab(label='Estado de Resultados Acumulado', value='acumulado',
                    style=estilo_tab, selected_style=estilo_tab_seleccionada),
            dcc.Tab(label='Estado de Resultados Mensual', value='mensual',
                    style=estilo_tab, selected_style=estilo_tab_seleccionada),
            dcc.Tab(label='Balance General', value='balance',
                    style=estilo_tab, selected_style=estilo_tab_seleccionada),
            dcc.Tab(label='Indicadores Financieros', value='indicadores',
                    style=estilo_tab, selected_style=estilo_tab_seleccionada),
            dcc.Tab(label='Flujo de Efectivo', value='flujo',
                    style=estilo_tab, selected_style=estilo_tab_seleccionada),
            dcc.Tab(label='Flujo de Efectivo Mensual', value='flujo_mensual',
                    style=estilo_tab, selected_style=estilo_tab_seleccionada),
        ], style={'margin': '0 15px'}),

        # ── SUB-SECCIONES DEL BALANCE ────────────────────────────────────────────
        html.Div(id='balance-subtabs-container', children=[
            html.Div([
                html.Label('Secciones del Balance:', style={
                    'fontWeight': '700', 'color': '#0B2D5B', 'marginRight': '12px', 'fontSize': '13px'
                }),
                dcc.Checklist(
                    id='balance-subtab',
                    options=[
                        {'label': '  Activo Circulante',  'value': 'activo_circulante'},
                        {'label': '  Activo Fijo',         'value': 'activo_fijo'},
                        {'label': '  Pasivo Circulante',   'value': 'pasivo_circulante'},
                        {'label': '  Capital Contable',    'value': 'capital_contable'},
                    ],
                    value=['activo_circulante'],
                    inline=True,
                    inputStyle={'marginRight': '5px', 'accentColor': '#0B2D5B'},
                    labelStyle={
                        'marginRight': '16px', 'padding': '8px 16px',
                        'backgroundColor': '#F1F5F9', 'borderRadius': '20px',
                        'border': '1.5px solid #CBD5E1', 'cursor': 'pointer',
                        'fontWeight': '600', 'fontSize': '13px', 'color': '#334155',
                        'display': 'inline-flex', 'alignItems': 'center'
                    },
                )
            ], style={
                'margin': '8px 15px 0 15px', 'padding': '14px 20px',
                'background': '#FFFFFF', 'borderRadius': '10px',
                'boxShadow': '0 1px 3px rgba(0,0,0,0.05)',
                'display': 'flex', 'alignItems': 'center', 'flexWrap': 'wrap', 'gap': '6px'
            })
        ], style={'display': 'none'}),

        # ── CONTENEDOR TABLA Y GRÁFICO ───────────────────────────────────────────
        html.Div([
            html.Div(
                style={
                    'width': '100%', 'marginBottom': '25px', 'background': '#FFFFFF',
                    'borderRadius': '0px 0px 12px 12px', 'padding': '20px',
                    'boxShadow': '0 1px 3px rgba(0,0,0,0.05)', 'borderTop': '1px solid #E2E8F0'
                },
                children=[
                    dash_table.DataTable(
                        id='main-table', page_size=50,
                        fixed_columns={'headers': True, 'data': 1},
                        fixed_rows={'headers': True},
                        merge_duplicate_headers=True,
                        markdown_options={"html": True},
                        style_table={
                            'width': '100%', 'minWidth': '100%',
                            'overflowX': 'auto', 'maxHeight': '600px', 'overflowY': 'auto'
                        },
                        style_cell={
                            'textAlign': 'left', 'padding': '10px 14px',
                            'minWidth': '165px', 'width': '165px', 'maxWidth': '165px',
                            'fontFamily': 'Segoe UI, sans-serif', 'fontSize': '13px',
                            'fontWeight': '700', 'color': '#1E293B',
                            'border': '1px solid #E2E8F0', 'whiteSpace': 'nowrap', 'overflow': 'hidden'
                        },
                        style_cell_conditional=[
                            {
                                'if': {'column_id': 'Concepto'},
                                'textAlign': 'left', 'fontWeight': '800',
                                'color': '#0B2D5B', 'backgroundColor': '#F8FAFC',
                                'minWidth': '230px', 'width': '230px', 'maxWidth': '230px'
                            },
                        ],
                        style_header={
                            'backgroundColor': '#0B2D5B', 'color': 'white',
                            'fontWeight': '700', 'textAlign': 'center',
                            'border': '1px solid #0B2D5B', 'fontSize': '13px'
                        },
                        style_data_conditional=[{'if': {'row_index': 'odd'}, 'backgroundColor': '#F8FAFC'}],
                        sort_action='custom', sort_mode='single', sort_by=[], page_action='native'
                    )
                ]
            ),
            html.Div(id='graph-container', style={
                'width': '100%', 'background': '#FFFFFF',
                'borderRadius': '12px', 'padding': '15px',
                'boxShadow': '0 1px 3px rgba(0,0,0,0.05)'
            })
        ], style={'padding': '0 15px'}),

        # ── PANEL COMPARACIÓN MENSUAL ────────────────────────────────────────────
        html.Div(id='comparacion-container', children=[
            html.Div([
                html.Div([
                    html.Span('⚖️', style={'fontSize': '20px', 'marginRight': '10px'}),
                    html.Span('Comparación entre Meses', style={
                        'fontWeight': '700', 'fontSize': '16px', 'color': '#0B2D5B'
                    })
                ], style={'marginBottom': '16px', 'display': 'flex', 'alignItems': 'center'}),
                html.Div([
                    html.Div([
                        html.Label('Mes Base', style={
                            'fontWeight': '600', 'color': '#1E293B', 'marginBottom': '6px',
                            'display': 'block', 'fontSize': '13px'
                        }),
                        dcc.Dropdown(id='comp-mes-a', placeholder='Selecciona mes base...',
                                     clearable=False, style={'fontWeight': '600'})
                    ], style={'width': '30%', 'display': 'inline-block', 'marginRight': '3%'}),
                    html.Div([
                        html.Label('Mes a Comparar', style={
                            'fontWeight': '600', 'color': '#1E293B', 'marginBottom': '6px',
                            'display': 'block', 'fontSize': '13px'
                        }),
                        dcc.Dropdown(id='comp-mes-b', placeholder='Selecciona mes a comparar...',
                                     clearable=False, style={'fontWeight': '600'})
                    ], style={'width': '30%', 'display': 'inline-block', 'marginRight': '3%'}),
                    html.Div([
                        html.Label(' ', style={'display': 'block', 'marginBottom': '6px'}),
                        html.Button('Comparar', id='btn-comparar', style={
                            'backgroundColor': '#0B2D5B', 'color': 'white',
                            'border': 'none', 'borderRadius': '8px',
                            'padding': '10px 28px', 'fontWeight': '700',
                            'fontSize': '14px', 'cursor': 'pointer',
                            'boxShadow': '0 2px 4px rgba(0,0,0,0.15)'
                        })
                    ], style={'width': '15%', 'display': 'inline-block', 'verticalAlign': 'bottom'}),
                ], style={'marginBottom': '20px'}),
                html.Div(id='comparacion-resultado')
            ], style={
                'background': '#FFFFFF', 'borderRadius': '12px',
                'padding': '24px', 'boxShadow': '0 1px 3px rgba(0,0,0,0.07)',
                'border': '1.5px solid #E2E8F0'
            })
        ], style={'padding': '20px 15px 0 15px', 'display': 'none'}),

        # ── PANEL COMPARACIÓN BALANCE ────────────────────────────────────────────
        html.Div(id='comp-balance-container', children=[
            html.Div([
                html.Div([
                    html.Span('⚖️', style={'fontSize': '20px', 'marginRight': '10px'}),
                    html.Span('Comparación entre Meses — Balance General', style={
                        'fontWeight': '700', 'fontSize': '16px', 'color': '#0B2D5B'
                    })
                ], style={'marginBottom': '16px', 'display': 'flex', 'alignItems': 'center'}),
                html.Div([
                    html.Div([
                        html.Label('Mes Base', style={
                            'fontWeight': '600', 'color': '#1E293B', 'marginBottom': '6px',
                            'display': 'block', 'fontSize': '13px'
                        }),
                        dcc.Dropdown(id='comp-bal-mes-a', placeholder='Selecciona mes base...',
                                     clearable=False, style={'fontWeight': '600'})
                    ], style={'width': '30%', 'display': 'inline-block', 'marginRight': '3%'}),
                    html.Div([
                        html.Label('Mes a Comparar', style={
                            'fontWeight': '600', 'color': '#1E293B', 'marginBottom': '6px',
                            'display': 'block', 'fontSize': '13px'
                        }),
                        dcc.Dropdown(id='comp-bal-mes-b', placeholder='Selecciona mes a comparar...',
                                     clearable=False, style={'fontWeight': '600'})
                    ], style={'width': '30%', 'display': 'inline-block', 'marginRight': '3%'}),
                    html.Div([
                        html.Label(' ', style={'display': 'block', 'marginBottom': '6px'}),
                        html.Button('Comparar', id='btn-comp-balance', style={
                            'backgroundColor': '#0B2D5B', 'color': 'white',
                            'border': 'none', 'borderRadius': '8px',
                            'padding': '10px 28px', 'fontWeight': '700',
                            'fontSize': '14px', 'cursor': 'pointer',
                            'boxShadow': '0 2px 4px rgba(0,0,0,0.15)'
                        })
                    ], style={'width': '15%', 'display': 'inline-block', 'verticalAlign': 'bottom'}),
                ], style={'marginBottom': '20px'}),
                html.Div(id='comp-balance-resultado')
            ], style={
                'background': '#FFFFFF', 'borderRadius': '12px',
                'padding': '24px', 'boxShadow': '0 1px 3px rgba(0,0,0,0.07)',
                'border': '1.5px solid #E2E8F0'
            })
        ], style={'padding': '20px 15px 0 15px', 'display': 'none'}),

        # ── PANEL COMPARACIÓN INDICADORES ────────────────────────────────────────
        html.Div(id='comp-ind-container', children=[
            html.Div([
                html.Div([
                    html.Span('⚖️', style={'fontSize': '20px', 'marginRight': '10px'}),
                    html.Span('Comparación entre Meses — Indicadores Financieros', style={
                        'fontWeight': '700', 'fontSize': '16px', 'color': '#0B2D5B'
                    })
                ], style={'marginBottom': '16px', 'display': 'flex', 'alignItems': 'center'}),
                html.Div([
                    html.Div([
                        html.Label('Mes Base', style={
                            'fontWeight': '600', 'color': '#1E293B', 'marginBottom': '6px',
                            'display': 'block', 'fontSize': '13px'
                        }),
                        dcc.Dropdown(id='comp-ind-mes-a', placeholder='Selecciona mes base...',
                                     clearable=False, style={'fontWeight': '600'})
                    ], style={'width': '30%', 'display': 'inline-block', 'marginRight': '3%'}),
                    html.Div([
                        html.Label('Mes a Comparar', style={
                            'fontWeight': '600', 'color': '#1E293B', 'marginBottom': '6px',
                            'display': 'block', 'fontSize': '13px'
                        }),
                        dcc.Dropdown(id='comp-ind-mes-b', placeholder='Selecciona mes a comparar...',
                                     clearable=False, style={'fontWeight': '600'})
                    ], style={'width': '30%', 'display': 'inline-block', 'marginRight': '3%'}),
                    html.Div([
                        html.Label(' ', style={'display': 'block', 'marginBottom': '6px'}),
                        html.Button('Comparar', id='btn-comp-ind', style={
                            'backgroundColor': '#0B2D5B', 'color': 'white',
                            'border': 'none', 'borderRadius': '8px',
                            'padding': '10px 28px', 'fontWeight': '700',
                            'fontSize': '14px', 'cursor': 'pointer',
                            'boxShadow': '0 2px 4px rgba(0,0,0,0.15)'
                        })
                    ], style={'width': '15%', 'display': 'inline-block', 'verticalAlign': 'bottom'}),
                ], style={'marginBottom': '20px'}),
                html.Div(id='comp-ind-resultado')
            ], style={
                'background': '#FFFFFF', 'borderRadius': '12px',
                'padding': '24px', 'boxShadow': '0 1px 3px rgba(0,0,0,0.07)',
                'border': '1.5px solid #E2E8F0'
            })
        ], style={'padding': '20px 15px 0 15px', 'display': 'none'}),

        # ── PANEL COMPARACIÓN FLUJO ──────────────────────────────────────────────
        html.Div(id='comp-flujo-container', children=[
            html.Div([
                html.Div([
                    html.Span('⚖️', style={'fontSize': '20px', 'marginRight': '10px'}),
                    html.Span('Comparación entre Meses — Flujo de Efectivo', style={
                        'fontWeight': '700', 'fontSize': '16px', 'color': '#0B2D5B'
                    })
                ], style={'marginBottom': '16px', 'display': 'flex', 'alignItems': 'center'}),
                html.Div([
                    html.Div([
                        html.Label('Mes Base', style={
                            'fontWeight': '600', 'color': '#1E293B',
                            'marginBottom': '6px', 'display': 'block', 'fontSize': '13px'
                        }),
                        dcc.Dropdown(id='comp-flujo-mes-a', placeholder='Selecciona mes base...',
                                     clearable=False, style={'fontWeight': '600'})
                    ], style={'width': '30%', 'display': 'inline-block', 'marginRight': '3%'}),
                    html.Div([
                        html.Label('Mes a Comparar', style={
                            'fontWeight': '600', 'color': '#1E293B',
                            'marginBottom': '6px', 'display': 'block', 'fontSize': '13px'
                        }),
                        dcc.Dropdown(id='comp-flujo-mes-b', placeholder='Selecciona mes a comparar...',
                                     clearable=False, style={'fontWeight': '600'})
                    ], style={'width': '30%', 'display': 'inline-block', 'marginRight': '3%'}),
                    html.Div([
                        html.Label(' ', style={'display': 'block', 'marginBottom': '6px'}),
                        html.Button('Comparar', id='btn-comp-flujo', style={
                            'backgroundColor': '#0B2D5B', 'color': 'white',
                            'border': 'none', 'borderRadius': '8px',
                            'padding': '10px 28px', 'fontWeight': '700',
                            'fontSize': '14px', 'cursor': 'pointer',
                            'boxShadow': '0 2px 4px rgba(0,0,0,0.15)'
                        })
                    ], style={'width': '15%', 'display': 'inline-block', 'verticalAlign': 'bottom'}),
                ], style={'marginBottom': '20px'}),
                html.Div(id='comp-flujo-resultado')
            ], style={
                'background': '#FFFFFF', 'borderRadius': '12px', 'padding': '24px',
                'boxShadow': '0 1px 3px rgba(0,0,0,0.07)', 'border': '1.5px solid #E2E8F0'
            })
        ], style={'padding': '20px 15px 0 15px', 'display': 'none'}),

        # ── ALMACÉN DE DATOS ─────────────────────────────────────────────────────
        dcc.Store(id='df-store'),

        # Dispara una sola vez al cargar la página para leer los datos de Supabase.
        dcc.Interval(id='load-trigger', interval=400, n_intervals=0, max_intervals=1),

    ], style={'width': '100%', 'maxWidth': '100%', 'margin': '0', 'boxSizing': 'border-box'})