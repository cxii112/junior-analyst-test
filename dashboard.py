import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output
import pandas as pd
import plotly.express as px
import numpy as np

# Загрузка данных
report = pd.read_csv('report_fixed.csv', sep=';', parse_dates=[
    'flight_start', 'flight_end', 'last_active_month', 'report_generated_at'
])

report['project_ids'] = report['project_ids'].astype(str)

# Списки для фильтров
status_options = [{'label': s, 'value': s} for s in report['status'].unique()]
service_options = [{'label': s, 'value': s} for s in report['service_type'].unique()]

percentile_options = [
    {'label': '50% (медиана)', 'value': 0.50},
    {'label': '75%', 'value': 0.75},
    {'label': '80%', 'value': 0.80},
    {'label': '85%', 'value': 0.85},
    {'label': '90%', 'value': 0.90},
    {'label': '95%', 'value': 0.95},
    {'label': '99%', 'value': 0.99},
]

app = dash.Dash(__name__)

app.layout = html.Div([
    html.H1("📊 Дашборд по флайтам", style={'textAlign': 'center'}),

    # Фильтры
    html.Div([
        html.Div([
            html.Label("Статус:"),
            dcc.Dropdown(
                id='status-filter',
                options=status_options,
                multi=True,
                value=[s for s in report['status'].unique()],
                placeholder="Выберите статусы"
            )
        ], style={'width': '30%', 'display': 'inline-block', 'padding': '10px'}),
        html.Div([
            html.Label("Тип услуги:"),
            dcc.Dropdown(
                id='service-filter',
                options=service_options,
                multi=True,
                value=[s for s in report['service_type'].unique()],
                placeholder="Выберите услуги"
            )
        ], style={'width': '30%', 'display': 'inline-block', 'padding': '10px'}),
        html.Div([
            html.Label("Дополнительный перцентиль:"),
            dcc.Dropdown(
                id='percentile-selector',
                options=percentile_options,
                value=0.90,
                clearable=False,
                style={'width': '100%'}
            )
        ], style={'width': '30%', 'display': 'inline-block', 'padding': '10px'})
    ], style={'marginBottom': '20px'}),

    # Карточки метрик
    html.Div([
        html.Div([
            html.H3(id='prolongation-metric', children="Доля пролонгации: 0%"),
            html.Div(id='prolongation-count', style={'fontSize': '12px', 'color': 'gray'})
        ], style={'width': '18%', 'display': 'inline-block', 'backgroundColor': '#f8f9fa', 'padding': '15px', 'borderRadius': '10px', 'textAlign': 'center'}),
        html.Div([
            html.H3(id='return-metric', children="Доля возвратов: 0%"),
            html.Div(id='return-count', style={'fontSize': '12px', 'color': 'gray'})
        ], style={'width': '18%', 'display': 'inline-block', 'backgroundColor': '#f8f9fa', 'padding': '15px', 'borderRadius': '10px', 'textAlign': 'center'}),
        html.Div([
            html.H3(id='retention-metric', children="Средний % удержания: 0%"),
            html.Div(id='retention-count', style={'fontSize': '12px', 'color': 'gray'})
        ], style={'width': '18%', 'display': 'inline-block', 'backgroundColor': '#f8f9fa', 'padding': '15px', 'borderRadius': '10px', 'textAlign': 'center'}),
        html.Div([
            html.H3(id='extra-percentile-metric', children="p90: 0%"),
            html.Div(id='extra-count', style={'fontSize': '12px', 'color': 'gray'})
        ], style={'width': '18%', 'display': 'inline-block', 'backgroundColor': '#f8f9fa', 'padding': '15px', 'borderRadius': '10px', 'textAlign': 'center'}),
        html.Div([
            html.H3(id='total-flights-metric', children="Всего флайтов: 0"),
        ], style={'width': '18%', 'display': 'inline-block', 'backgroundColor': '#f8f9fa', 'padding': '15px', 'borderRadius': '10px', 'textAlign': 'center'}),
    ], style={'display': 'flex', 'justifyContent': 'space-around', 'marginBottom': '20px'}),

    # Графики
    html.Div([
        html.Div([
            dcc.Graph(id='pie-chart')
        ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top'}),
        html.Div([
            dcc.Graph(id='bar-chart')
        ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top'})
    ]),

    html.Div([
        dcc.Graph(id='monthly-chart')
    ]),

    html.Div([
        dcc.Graph(id='return-chart')
    ]),

    html.Div([
        dcc.Graph(id='retention-boxplot')
    ]),

    html.Div([
        dcc.Graph(id='retention-histogram')
    ]),

    html.Hr(),
    html.H3("📊 Процент удержания (фактическая длительность / term_months) по статусам"),
    dash_table.DataTable(
        id='retention-table',
        columns=[
            {"name": "Статус", "id": "status"},
            {"name": "Среднее, %", "id": "mean"},
            {"name": "p80, %", "id": "p80"},
            {"name": "p90, %", "id": "p90"},
            {"name": "Доп. перцентиль, %", "id": "extra_percentile"},
            {"name": "min, %", "id": "min"},
            {"name": "max, %", "id": "max"},
            {"name": "Кол-во записей", "id": "count"}
        ],
        style_table={'overflowX': 'auto'},
        style_cell={'textAlign': 'left', 'fontSize': '12px'}
    ),

    html.Hr(),
    html.H3("📋 Таблица флайтов (все записи)"),
    dash_table.DataTable(
        id='data-table',
        columns=[{"name": i, "id": i} for i in report.columns],
        page_size=30,
        style_table={'overflowX': 'auto'},
        style_cell={'textAlign': 'left', 'fontSize': '12px'}
    ),

    html.Hr(),
    html.H3("🔄 Клиенты с возвратами"),
    dash_table.DataTable(
        id='return-table',
        columns=[
            {"name": "client_id", "id": "client_id"},
            {"name": "Количество флайтов", "id": "total_flights"},
            {"name": "Количество возвратов", "id": "return_count"},
            {"name": "Список флайтов (разрывы)", "id": "details"}
        ],
        page_size=10,
        style_table={'overflowX': 'auto'},
        style_cell={'textAlign': 'left', 'fontSize': '12px'}
    )
], style={'padding': '20px'})

# Callback
@app.callback(
    [Output('prolongation-metric', 'children'),
     Output('return-metric', 'children'),
     Output('retention-metric', 'children'),
     Output('extra-percentile-metric', 'children'),
     Output('total-flights-metric', 'children'),
     Output('prolongation-count', 'children'),
     Output('return-count', 'children'),
     Output('retention-count', 'children'),
     Output('extra-count', 'children'),
     Output('pie-chart', 'figure'),
     Output('bar-chart', 'figure'),
     Output('monthly-chart', 'figure'),
     Output('return-chart', 'figure'),
     Output('retention-boxplot', 'figure'),
     Output('retention-histogram', 'figure'),
     Output('retention-table', 'data'),
     Output('data-table', 'data'),
     Output('return-table', 'data')],
    [Input('status-filter', 'value'),
     Input('service-filter', 'value'),
     Input('percentile-selector', 'value')]
)
def update_dashboard(selected_statuses, selected_services, extra_percentile):
    filtered = report[
        (report['status'].isin(selected_statuses)) &
        (report['service_type'].isin(selected_services))
    ].copy()
    
    total_flights = len(filtered)
    if filtered.empty:
        empty_fig = px.pie(title="Нет данных")
        empty_fig2 = px.bar(title="Нет данных")
        empty_fig3 = px.bar(title="Нет данных")
        empty_fig4 = px.bar(title="Нет данных")
        empty_fig5 = px.box(title="Нет данных")
        empty_fig6 = px.histogram(title="Нет данных")
        return ("Доля пролонгации: 0%", "Доля возвратов: 0%", "Средний % удержания: 0%", f"p{int(extra_percentile*100)}: 0%",
                "Всего флайтов: 0", "", "", "", "",
                empty_fig, empty_fig2, empty_fig3, empty_fig4, empty_fig5, empty_fig6, [], [], [])

    # Пролонгация
    prolongation = (filtered['status'] == 'пролонгировано').mean()
    prolongation_text = f"Доля пролонгации: {prolongation:.1%}"
    prolongation_count = f"({(filtered['status'] == 'пролонгировано').sum()} из {total_flights})"

    # Возвраты
    clients = filtered.sort_values(['client_id', 'flight_start'])
    return_clients = set()
    return_details = []
    for client_id, group in clients.groupby('client_id'):
        group = group.sort_values('flight_start')
        flights = group.to_dict('records')
        gap_count = 0
        details = []
        for i in range(1, len(flights)):
            prev_end = flights[i-1]['flight_end']
            curr_start = flights[i]['flight_start']
            diff_months = (curr_start.year - prev_end.year) * 12 + (curr_start.month - prev_end.month)
            if diff_months > 1:
                gap_count += 1
                details.append(f"разрыв между {prev_end.strftime('%Y-%m')} и {curr_start.strftime('%Y-%m')}")
        if gap_count > 0:
            return_clients.add(client_id)
            return_details.append({
                'client_id': client_id,
                'total_flights': len(flights),
                'return_count': gap_count,
                'details': '; '.join(details)
            })
    total_clients = clients['client_id'].nunique()
    return_rate = len(return_clients) / total_clients if total_clients > 0 else 0
    return_text = f"Доля возвратов: {return_rate:.1%}"
    return_count = f"({len(return_clients)} из {total_clients} клиентов)"

    # Удержание
    filtered['months_active'] = (filtered['last_active_month'].dt.year - filtered['flight_start'].dt.year) * 12 + \
                                (filtered['last_active_month'].dt.month - filtered['flight_start'].dt.month) + 1
    filtered['retention_pct'] = (filtered['months_active'] / filtered['term_months']) * 100
    filtered['retention_pct'] = filtered['retention_pct'].clip(upper=100)

    mean_ret = filtered['retention_pct'].mean()
    p80_ret = filtered['retention_pct'].quantile(0.80)
    p90_ret = filtered['retention_pct'].quantile(0.90)
    extra_ret = filtered['retention_pct'].quantile(extra_percentile)
    retention_text = f"Средний % удержания: {mean_ret:.1f}%"
    extra_text = f"p{int(extra_percentile*100)}: {extra_ret:.1f}%"
    retention_count = f"(n={len(filtered)})"
    extra_count = f"(n={len(filtered)})"

    # Таблица по статусам
    retention_stats = filtered.groupby('status')['retention_pct'].agg([
        ('mean', 'mean'),
        ('p80', lambda x: x.quantile(0.80)),
        ('p90', lambda x: x.quantile(0.90)),
        ('extra_percentile', lambda x: x.quantile(extra_percentile)),
        ('min', 'min'),
        ('max', 'max'),
        ('count', 'count')
    ]).reset_index()
    retention_stats['mean'] = retention_stats['mean'].round(1)
    retention_stats['p80'] = retention_stats['p80'].round(1)
    retention_stats['p90'] = retention_stats['p90'].round(1)
    retention_stats['extra_percentile'] = retention_stats['extra_percentile'].round(1)
    retention_stats['min'] = retention_stats['min'].round(1)
    retention_stats['max'] = retention_stats['max'].round(1)
    retention_table_data = retention_stats.to_dict('records')

    # Boxplot
    fig_box = px.box(filtered, x='status', y='retention_pct', title='Распределение % удержания по статусам',
                     labels={'retention_pct': '% от срока услуги'}, range_y=[0,100])

    # Гистограмма
    fig_hist = px.histogram(filtered, x='retention_pct', color='status', nbins=20,
                            title='Распределение % удержания (по статусам)',
                            labels={'retention_pct': '% от срока услуги', 'count': 'Количество записей'},
                            barmode='overlay', opacity=0.7)

    # Остальные графики
    status_counts = filtered['status'].value_counts().reset_index()
    status_counts.columns = ['status', 'count']
    fig_pie = px.pie(status_counts, values='count', names='status', title='Распределение статусов')

    service_status = filtered.groupby(['service_type', 'status']).size().reset_index(name='count')
    fig_bar = px.bar(service_status, x='service_type', y='count', color='status', title='Статусы по услугам',
                     barmode='group')

    monthly = filtered.groupby(filtered['flight_start'].dt.to_period('M')).size().reset_index(name='count')
    monthly['flight_start'] = monthly['flight_start'].dt.to_timestamp()
    fig_month = px.bar(monthly, x='flight_start', y='count', title='Количество флайтов по месяцам начала')

    filtered_sorted = filtered.sort_values(['client_id', 'flight_start'])
    filtered_sorted['prev_end'] = filtered_sorted.groupby('client_id')['flight_end'].shift(1)
    filtered_sorted['gap'] = (filtered_sorted['flight_start'] - filtered_sorted['prev_end']).dt.days / 30
    filtered_sorted['is_return'] = (filtered_sorted['gap'] > 1) & (~filtered_sorted['prev_end'].isna())
    return_flights = filtered_sorted[filtered_sorted['is_return']]
    if not return_flights.empty:
        return_monthly = return_flights.groupby(return_flights['flight_start'].dt.to_period('M')).size().reset_index(name='count')
        return_monthly['flight_start'] = return_monthly['flight_start'].dt.to_timestamp()
        fig_return = px.bar(return_monthly, x='flight_start', y='count', title='Возвраты по месяцам (начало флайта после разрыва)')
    else:
        fig_return = px.bar(title='Нет возвратов')

    table_data = filtered.to_dict('records')

    return (prolongation_text, return_text, retention_text, extra_text, f"Всего флайтов: {total_flights}",
            prolongation_count, return_count, retention_count, extra_count,
            fig_pie, fig_bar, fig_month, fig_return, fig_box, fig_hist,
            retention_table_data, table_data, return_details)


if __name__ == '__main__':
    app.run(debug=True)