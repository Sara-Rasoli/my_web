"""Chart functions adapted from Member 3’s supplied visualization notebook."""

import pandas as pd
import plotly.graph_objects as go
BANDS = ["€500–<15k", "€15k–<40k", "€40k–<80k", "€80k+"]

def summarize(df):
    if df.empty or not df.price.ge(500).all():
        raise ValueError('Supply nonempty EDA data with valid prices from €500.')
    if 'price_currency' in df and (not df.price_currency.dropna().eq('EUR').all()):
        raise ValueError('Use EUR listings only.')

    def group(keys):
        return df.groupby(keys, observed=True).agg(n=('price', 'size'), median=('price', 'median'), mean=('price', 'mean'), age=('age', 'median'), km=('mileage', 'median')).reset_index().sort_values('n', ascending=False)
    years = group(['reg_year']).rename(columns={'reg_year': 'year'})
    tiers = pd.cut(df.price, [0, 15000, 40000, 80000, float('inf')], labels=BANDS, right=False)
    return dict(total=len(df), typical=df.price.median(), tiers=tiers.value_counts().reindex(BANDS, fill_value=0), fuel=df.fuel.value_counts(), country=df.country_code.value_counts(), makes=group(['make']).head(10), models=group(['make', 'model']).head(15), years=years.query('2012 <= year <= 2025 and n >= 50').sort_values('year'))

INK, BLUE, TEAL, GOLD = ("#183247", "#3569A7", "#007C78", "#B87527")
FUEL_COLORS = {"Petrol": "#3569A7", "Gasoline": "#3569A7", "Diesel": "#915C35",
               "Hybrid": "#8058A5", "Hybrid (electric + combustion)": "#8058A5",
               "Electric": "#007C78", "Other": "#677D91", "Unknown": "#A5ACB4"}
COUNTRY_NAMES = {"DE":"Germany","IT":"Italy","NL":"Netherlands","BE":"Belgium",
                 "ES":"Spain","AT":"Austria","FR":"France","LU":"Luxembourg"}

def style_chart(fig):
    """Shared visual styling for all figures, without changing their data."""
    fig.update_layout(
        paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
        font=dict(family="Arial, sans-serif", size=13, color=INK),
        title_font=dict(size=19, color=INK),
        hoverlabel=dict(bgcolor=INK, font_color="#FFFFFF"),
        legend=dict(orientation="h", x=0, y=-0.24, font=dict(size=12)),
        margin=dict(l=45, r=35, t=75, b=95),
        colorway=[TEAL, BLUE, GOLD, "#8058A5", "#677D91"],
    )
    fig.update_xaxes(showgrid=False, automargin=True, zeroline=False, tickfont=dict(size=12))
    fig.update_yaxes(gridcolor="#E5EBF0", automargin=True, zeroline=False, tickfont=dict(size=12))
    return fig

config = dict(displaylogo=False, responsive=True, scrollZoom=False)

def frame(fig, title, x, y='', height=440, controls=False):
    fig.update_layout(template='plotly_white', height=height, title=dict(text='<b>' + title + '</b>', x=0.025, y=0.96, font_size=17), font=dict(family='Arial, sans-serif', size=13, color=INK), margin=dict(l=65, r=55, b=100, t=122 if controls else 78), hoverlabel=dict(bgcolor=INK, font_color='white'), legend=dict(orientation='h', y=-0.22, x=0), plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF')
    fig.update_xaxes(title=x, gridcolor='#DDE6EE', automargin=True, zeroline=False)
    fig.update_yaxes(title=y, automargin=True, zeroline=False)
    return fig

def switch(fig, options):
    buttons = [dict(label=name, method='update', args=[dict(visible=mask)]) for name, mask in options.items()]
    fig.update_layout(updatemenus=[dict(type='buttons', direction='right', x=0, xanchor='left', y=1, yanchor='bottom', pad=dict(b=10), buttons=buttons, font_size=12)])

def price_bands(d):
    s = d['tiers']
    f = go.Figure(go.Bar(x=list(s.index), y=s.tolist(), customdata=(s / d['total']).tolist(), marker_color=[BLUE, TEAL, BLUE, BLUE], text=[f'{v:.1%}' for v in s / d['total']], textposition='outside', cliponaxis=False, hovertemplate='%{x}<br>%{y:,} listings · %{customdata:.2%}<extra></extra>'))
    f.update_yaxes(range=[0, s.max() * 1.25], tickformat=',')
    return frame(f, 'Listings by asking price', 'Price band (EUR)', 'Listings', height=460)

def brands(d):
    m = d['makes'].iloc[::-1]
    f = go.Figure(go.Bar(y=m.make.tolist(), x=m.n.tolist(), orientation='h', marker_color=[TEAL if i >= len(m) - 3 else BLUE for i in range(len(m))], text=[f'{v:.1%}' for v in m.n / d['total']], textposition='outside', customdata=m['median'].tolist(), hovertemplate='%{y} · %{x:,.0f} listings<br>Median €%{customdata:,.0f}<extra></extra>'))
    f.update_xaxes(range=[0, m.n.max() * 1.30], tickformat=',', gridcolor='#E5EBF0')
    f.update_traces(cliponaxis=False)
    return frame(f, 'Leading brands · listing share', 'Listings', height=460)

def gaps(d):
    f = go.Figure()
    for limit in [10, 8]:
        m = d['makes'].head(limit).sort_values('median')
        for col, color, symbol in [('median', TEAL, 'circle'), ('mean', GOLD, 'diamond')]:
            f.add_scatter(x=m[col].tolist(), y=m.make.tolist(), mode='markers', name=col.title(), visible=limit == 10, marker=dict(size=12, color=color, symbol=symbol), customdata=(m['mean'] - m['median']).tolist(), hovertemplate='%{y} · €%{x:,.2f}<br>Mean minus median €%{customdata:,.2f}<extra>%{fullData.name}</extra>')
    switch(f, {'Top 10': [True, True, False, False], 'Top 8': [False, False, True, True]})
    f.update_xaxes(tickprefix='€', tickformat='~s', rangemode='tozero')
    return frame(f, 'Mean and median asking price by brand', 'Asking price', height=570, controls=True)

def models(d):
    m = d['models']
    f = go.Figure()
    for (name, g), color in zip(m.groupby('make', sort=False), [TEAL, BLUE, GOLD, '#80539A'] * 4):
        f.add_scatter(x=g.age.tolist(), y=g['median'].tolist(), name=name, mode='markers', text=(g.make.astype(str) + ' ' + g.model.astype(str)).tolist(), marker=dict(color=color, size=g.n.tolist(), sizemode='area', sizeref=2 * m.n.max() / 48 ** 2, opacity=0.76, line=dict(width=1, color='white')), customdata=g.n.tolist(), hovertemplate='<b>%{text}</b><br>%{customdata:,.0f} listings<br>Median €%{y:,.0f} · %{x} years<extra></extra>')
    f.update_yaxes(tickprefix='€', tickformat='~s')
    return frame(f, 'Top 15 models by listing count', 'Median age (years)', 'Median asking price', 540)

def cohorts(d):
    g = d['years']
    f = go.Figure()
    for col, label, color, fmt in [('median', 'Median price (EUR)', TEAL, '€%{y:,.0f}'), ('km', 'Median mileage (km)', BLUE, '%{y:,.0f} km')]:
        f.add_scatter(x=g.year.tolist(), y=g[col].tolist(), mode='lines+markers', line=dict(color=color, width=3), marker_size=8, visible=col == 'median', name=label, customdata=g.n.tolist(), hovertemplate='%{x} · ' + fmt + '<br>%{customdata:,.0f} listings<extra></extra>')
    switch(f, {'Median price (€)': [True, False], 'Median mileage (km)': [False, True]})
    f.update_xaxes(dtick=1, tickangle=-40, tickformat='d')
    f.update_yaxes(tickformat=',', rangemode='tozero')
    return frame(f, 'Registration cohorts · 2012–2025', 'Registration year (production year fallback)', 'Selected median', 500, True)

def fuels(d):
    s = d['fuel']
    labels = ['Known fuel'] + s.index.tolist()
    f = go.Figure(go.Treemap(labels=labels, parents=[''] + ['Known fuel'] * len(s), values=[s.sum()] + s.tolist(), branchvalues='total', marker_colors=[INK] + [FUEL_COLORS.get(a, '#677D91') for a in s.index], textinfo='label+percent root', textfont_color='white', hovertemplate='%{label}<br>%{value:,} listings · %{percentRoot:.2%}<extra></extra>'))
    return frame(f, 'Fuel mix · known fuel only', '', height=455)

def countries(d):
    s = d['country'].sort_values(ascending=False)
    f = go.Figure(go.Scatter(x=[COUNTRY_NAMES.get(c,c) for c in s.index], y=(s.cumsum() / s.sum()).tolist(), mode='lines+markers+text', text=[f'{p:.1%}' for p in s.cumsum() / s.sum()], textposition='top center', line=dict(color=TEAL, width=3), marker_size=9, fill='tozeroy', fillcolor='rgba(0,123,115,.09)', customdata=[[int(v), v / s.sum()] for v in s], hovertemplate='%{x} · %{customdata[0]:,} listings (%{customdata[1]:.2%})<br>Running share %{y:.2%}<extra></extra>'))
    f.update_yaxes(tickformat='.0%', range=[0, 1.15])
    f.update_xaxes(type='category', range=[-0.5, len(s) - 0.5])
    return frame(f, 'Cumulative listing coverage by country', 'Country · largest inventory first', 'Share of known countries')
