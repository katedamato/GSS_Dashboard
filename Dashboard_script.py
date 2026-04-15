import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import plotly.figure_factory as ff
import dash
from dash import dcc, html
from dash.dependencies import Input, Output

# --- DATA LOADING ---
gss = pd.read_csv("https://github.com/jkropko/DS-6001/raw/master/localdata/gss2018.csv",
                 encoding='cp1252', na_values=['IAP','IAP,DK,NA,uncodeable', 'NOT SURE',
                                               'DK', 'IAP, DK, NA, uncodeable', '.a', "CAN'T CHOOSE"])

# --- DATA CLEANING ---
mycols = ['id', 'wtss', 'sex', 'educ', 'region', 'age', 'coninc',
          'prestg10', 'mapres10', 'papres10', 'sei10', 'satjob',
          'fechld', 'fefam', 'fepol', 'fepresch', 'meovrwrk']
gss_clean = gss[mycols]
gss_clean = gss_clean.rename({'wtss':'weight',
                              'educ':'education',
                              'coninc':'income',
                              'prestg10':'job_prestige',
                              'mapres10':'mother_job_prestige',
                              'papres10':'father_job_prestige',
                              'sei10':'socioeconomic_index',
                              'fechld':'relationship',
                              'fefam':'male_breadwinner',
                              'fepol':'men_bettersuited',
                              'fepresch':'child_suffer',
                              'meovrwrk':'men_overwork'}, axis=1)
gss_clean.age = gss_clean.age.replace({'89 or older':'89'})
gss_clean.age = gss_clean.age.astype('float')

df = gss_clean.dropna(subset=['income', 'sex'])

# --- MARKDOWN TEXT ---
markdown_text = """
According to the Economic Policy Institute (EPI), the gender wage gap widened slightly in 2025 
with women being paid 18.6% less than men on average after controlling for race, ethnicity, age, 
marital status, and state. The EPI also found that women are paid less than men across all education 
levels — women with a graduate degree earn less on average than men with only an undergraduate degree. 
Black and Hispanic women experience the largest pay gaps. OXFAM America reported that in 2023 the US 
Census Bureau found the gender pay gap had widened for the first time in 20 years, continuing into 2024 
where the median annual earnings of full-time women workers is $13,570 less than men.

The General Social Survey (GSS) is a national survey of adults in the US which collects demographic, 
behavioral, and attitudinal data covering civil liberties, crime and violence, psychological well-being, 
and more. The GSS enables analysis of the structure and function of society and comparison of the US 
to other nations and subgroups within the US.
"""

# --- REGION MAPPING ---
region_to_states = {
    'new england': ['ME', 'NH', 'VT', 'MA', 'RI', 'CT'],
    'middle atlantic': ['NY', 'NJ', 'PA'],
    'e. nor. central': ['OH', 'IN', 'IL', 'MI', 'WI'],
    'w. nor. central': ['MN', 'IA', 'MO', 'ND', 'SD', 'NE', 'KS'],
    'south atlantic': ['DE', 'MD', 'DC', 'VA', 'WV', 'NC', 'SC', 'GA', 'FL'],
    'e. sou. central': ['KY', 'TN', 'AL', 'MS'],
    'w. sou. central': ['AR', 'LA', 'OK', 'TX'],
    'mountain': ['MT', 'ID', 'WY', 'CO', 'NM', 'AZ', 'UT', 'NV'],
    'pacific': ['WA', 'OR', 'CA', 'AK', 'HI']
}

# --- CLEAN LABELS ---
clean_labels = {
    'satjob': 'Job Satisfaction',
    'relationship': 'Relationship Status',
    'male_breadwinner': 'Gender Roles: Male Breadwinner',
    'men_bettersuited': 'Politics: Men Better Suited',
    'child_suffer': 'Family: Impact on Children',
    'men_overwork': 'Work-Life Balance: Men Overworking'
}

# --- KPI CALCULATIONS ---
kpi_sample_size = len(df)
kpi_median_income = df['income'].median()
kpi_male_pct = round((df['sex'].str.lower() == 'male').mean() * 100, 1)
kpi_female_pct = round((df['sex'].str.lower() == 'female').mean() * 100, 1)

# --- SUMMARY TABLE ---
columns_to_summarize = ['sex', 'income', 'age', 'education', 'job_prestige']
df7 = gss_clean[columns_to_summarize].groupby('sex').mean().reset_index()
pivoted_summary = df7.set_index('sex').T.round(2)
pivoted_summary.columns = pivoted_summary.columns.map({'female': 'Female', 'male': 'Male'})
pivoted_summary.index = pivoted_summary.index.map({
    'income': 'Mean Income',
    'age': 'Mean Age',
    'education': 'Mean Education',
    'job_prestige': 'Mean Job Prestige'
})

table = ff.create_table(pivoted_summary, index=True,
                        colorscale=[[0, '#000000'], [.5, '#E9E5E5'], [1, '#ffffff']])
table.update_layout(
    autosize=True,
    margin=dict(l=0, r=0, t=0, b=0),
    font=dict(size=12) # Increased size slightly for better readability at full width
)
# --- APP ---
external_stylesheets = ['https://stackpath.bootstrapcdn.com/bootswatch/4.5.2/darkly/bootstrap.min.css']
app = dash.Dash(__name__, external_stylesheets=external_stylesheets)
server = app.server  # REQUIRED for PythonAnywhere

# --- LAYOUT ---
app.layout = html.Div([
    html.Div([
        html.H1("GSS Intelligence Suite", className="display-4 text-center mt-4", style={'fontWeight': 'bold'}),
        html.P("Interactive Social & Economic Analytics", className="lead text-center text-info mb-4"),

        dcc.Tabs(id="main-tabs", value='tab-overview', children=[
            dcc.Tab(label='General Overview', value='tab-overview',
                    style={'fontSize': '1.1rem', 'backgroundColor': '#1a1a1a', 'color': '#ccc'},
                    selected_style={'fontSize': '1.1rem', 'fontWeight': 'bold', 'backgroundColor': '#375a7f', 'color': 'white'}),
            dcc.Tab(label='Interactive Explorer', value='tab-interactive',
                    style={'fontSize': '1.1rem', 'backgroundColor': '#1a1a1a', 'color': '#ccc'},
                    selected_style={'fontSize': '1.1rem', 'fontWeight': 'bold', 'backgroundColor': '#375a7f', 'color': 'white'}),
            dcc.Tab(label='Regional Insights', value='tab-map',
                    style={'fontSize': '1.1rem', 'backgroundColor': '#1a1a1a', 'color': '#ccc'},
                    selected_style={'fontSize': '1.1rem', 'fontWeight': 'bold', 'backgroundColor': '#375a7f', 'color': 'white'}),
        ]),
    ], className="container-fluid bg-dark pb-1 shadow"),

    html.Div(id='tabs-content', className="container mt-5")
])

# --- TAB CALLBACK ---
@app.callback(Output('tabs-content', 'children'),
              Input('main-tabs', 'value'))
def render_content(tab):

    if tab == 'tab-overview':
        return html.Div([
            html.Div([
                html.Div([html.Div([
                    html.P("Sample Size", className="text-info mb-1", style={'fontSize': '0.85rem', 'fontWeight': 'bold'}),
                    html.H3(f"{kpi_sample_size:,}", className="text-white mb-0"),
                    html.Small("Total respondents", className="text-muted")
                ], className="card-body text-center")], className="card bg-dark border-info shadow col-md-6"),

                html.Div([html.Div([
                    html.P("Median Income", className="text-info mb-1", style={'fontSize': '0.85rem', 'fontWeight': 'bold'}),
                    html.H3(f"${kpi_median_income:,.0f}", className="text-white mb-0"),
                    html.Small("Across all respondents", className="text-muted")
                ], className="card-body text-center")], className="card bg-dark border-info shadow col-md-6"),

                html.Div([html.Div([
                    html.P("Male Respondents", className="text-info mb-1", style={'fontSize': '0.85rem', 'fontWeight': 'bold'}),
                    html.H3(f"{kpi_male_pct}%", className="text-white mb-0"),
                    html.Small("of total sample", className="text-muted")
                ], className="card-body text-center")], className="card bg-dark border-info shadow col-md-6"),

                html.Div([html.Div([
                    html.P("Female Respondents", className="text-info mb-1", style={'fontSize': '0.85rem', 'fontWeight': 'bold'}),
                    html.H3(f"{kpi_female_pct}%", className="text-white mb-0"),
                    html.Small("of total sample", className="text-muted")
                ], className="card-body text-center")], className="card bg-dark border-info shadow col-md-6"),
            ], className="row g-3 mb-5"),

            html.Div([
                html.H4("Analysis Background", className="card-header bg-info text-white"),
                html.Div([dcc.Markdown(markdown_text)], className="card-body")
            ], className="card mb-5 shadow"),

            html.Div([
                html.H4("Summary Statistics", className="card-header bg-primary text-white"),
                html.Div([dcc.Graph(figure=table, config={'displayModeBar': False})],
                         style={'overflowX': 'auto', 'width': '100%'})
            ], className="card shadow mb-5")
        ])

    elif tab == 'tab-interactive':
        return html.Div([
            html.Div([
                html.H4("Feature Explorer", className="card-header bg-secondary"),
                html.Div([
                    html.Div([
                        html.Label("Topic:", style={'fontWeight': 'bold'}),
                        dcc.Dropdown(
                            id='x-axis-selection',
                            options=[{'label': clean_labels[i], 'value': i} for i in clean_labels.keys()],
                            value='satjob', style={'color': '#222'}
                        ),
                    ], className="col-md-6"),
                    html.Div([
                        html.Label("Demographic:", style={'fontWeight': 'bold'}),
                        dcc.Dropdown(
                            id='color-selection',
                            options=[{'label': i.capitalize(), 'value': i} for i in ['sex', 'region', 'education']],
                            value='sex', style={'color': '#222'}
                        ),
                    ], className="col-md-6"),
                ], className="row card-body"),
            ], className="card mb-4 shadow"),
            html.Div([
                dcc.Loading(type="circle", children=[
                    dcc.Graph(id='dynamic-barplot', config={'displayModeBar': False})
                ])
            ], className="card bg-dark shadow p-2")
        ])

    elif tab == 'tab-map':
        return html.Div([
            html.Div([
                html.H4("Income Distribution by Region & Sex", className="card-header bg-dark text-info"),
                html.Div([
                    html.Label("Filter Map by Gender:", style={'fontWeight': 'bold'}),
                    dcc.Dropdown(
                        id='map-sex-filter',
                        options=[
                            {'label': 'All', 'value': 'all'},
                            {'label': 'Male', 'value': 'male'},
                            {'label': 'Female', 'value': 'female'}
                        ],
                        value='all', style={'color': '#222', 'width': '300px', 'marginBottom': '20px'}
                    ),
                    dcc.Loading(type="circle", children=[
                        dcc.Graph(id='regional-map', config={'displayModeBar': False})
                    ])
                ], className="card-body")
            ], className="card shadow bg-dark border-info")
        ])

# --- BARPLOT CALLBACK ---
@app.callback(
    Output('dynamic-barplot', 'figure'),
    [Input('x-axis-selection', 'value'),
     Input('color-selection', 'value')]
)
def update_barplot(x_col, color_col):
    if not x_col or not color_col:
        return px.bar()
    df_grouped = df.groupby([x_col, color_col]).size().reset_index(name='count')
    title_text = f"Prevalence of {clean_labels[x_col]} by {color_col.capitalize()}"
    fig = px.bar(df_grouped, x=x_col, y='count', color=color_col,
                 barmode='group', template='plotly_dark',
                 title=title_text,
                 color_discrete_sequence=px.colors.qualitative.Pastel)
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    return fig

# --- MAP CALLBACK ---
@app.callback(
    Output('regional-map', 'figure'),
    Input('map-sex-filter', 'value')
)
def update_map(sex_choice):
    dff = df.copy()
    if sex_choice != 'all':
        dff = dff[dff['sex'].str.lower() == sex_choice]
    map_data = dff.groupby('region')['income'].mean().reset_index()
    rows = []
    for _, row in map_data.iterrows():
        reg = row['region'].lower()
        if reg in region_to_states:
            for state in region_to_states[reg]:
                rows.append({'state': state, 'avg_income': row['income']})
    fig = px.choropleth(pd.DataFrame(rows), locations='state', locationmode="USA-states",
                        color='avg_income', scope="usa", template='plotly_dark',
                        color_continuous_scale="Viridis")
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=0, r=0, t=30, b=0),
        coloraxis_colorbar=dict(title="Avg Income ($)", thickness=15, len=0.7)
    )
    return fig

if __name__ == '__main__':
    app.run(debug=False)