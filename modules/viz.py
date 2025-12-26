import streamlit as st
import plotly.express as px
import folium
from streamlit_folium import st_folium
from .utils import is_lat_lon_columns


def viz_page():
    st.header('Visualizations')
    df = st.session_state.get('df')
    if df is None:
        st.info('Upload a dataset first.')
        return

    cols = df.columns.tolist()
    x = st.selectbox('X column', options=[None]+cols)
    y = st.selectbox('Y column', options=[None]+cols)

    if st.button('Bar chart'):
        if x is None or y is None:
            st.warning('Select both X and Y')
        else:
            fig = create_bar_chart(df, x, y)
            st.plotly_chart(fig, use_container_width=True)

    if st.button('Map (lat & lon)'):
        lat, lon = is_lat_lon_columns(df)
        if lat and lon:
            m = create_latlon_map(df, lat, lon)
            st_folium(m, width=700)
        else:
            st.warning('Could not detect latitude/longitude columns')


# Programmatic helpers for chatbot to call

def create_bar_chart(df, x, y):
    return px.bar(df, x=x, y=y)


def create_histogram(df, column, bins=30):
    return px.histogram(df, x=column, nbins=bins)


def create_boxplot(df, column):
    return px.box(df, y=column)


def create_latlon_map(df, lat_col, lon_col):
    m = folium.Map(location=[df[lat_col].dropna().mean(), df[lon_col].dropna().mean()], zoom_start=4)
    for _, r in df.dropna(subset=[lat_col, lon_col]).iterrows():
        folium.CircleMarker([r[lat_col], r[lon_col]], radius=3).add_to(m)
    return m


def create_point_heatmap(df, lat_col, lon_col, radius=8):
    """Return a Folium map with a simple circle heatmap of point data."""
    m = folium.Map(location=[df[lat_col].dropna().mean(), df[lon_col].dropna().mean()], zoom_start=4)
    for _, r in df.dropna(subset=[lat_col, lon_col]).iterrows():
        folium.CircleMarker([r[lat_col], r[lon_col]], radius=radius, color='#d73027', fill=True, fill_opacity=0.6).add_to(m)
    return m


def create_choropleth_countries(df, country_col, value_col, color_scale='Viridis'):
    """Create a Plotly choropleth keyed by country names or ISO3 codes.

    Note: uses Plotly's built-in mapping; country names should be recognizable (e.g., 'United States', 'India')."""
    agg = df.groupby(country_col)[value_col].sum().reset_index()
    fig = px.choropleth(agg, locations=country_col, locationmode='country names', color=value_col, color_continuous_scale=color_scale)
    fig.update_layout(margin=dict(l=0,r=0,t=30,b=0))
    return fig


def create_choropleth_us_states(df, state_col, value_col):
    """Create a US state choropleth if state abbreviations or full names are provided.

    Accepts state abbreviations (e.g., 'CA') and sets locationmode='USA-states'."""
    agg = df.groupby(state_col)[value_col].sum().reset_index()
    # try to detect if values look like state abbreviations (2 letters)
    sample = agg[state_col].dropna().astype(str)
    if sample.str.len().isin([2]).mean() > 0.5:
        fig = px.choropleth(agg, locations=state_col, locationmode='USA-states', color=value_col, scope='usa')
    else:
        # fallback to country-like choropleth with 'locationmode' as country names (not ideal for states)
        fig = px.choropleth(agg, locations=state_col, color=value_col, color_continuous_scale='Viridis')
    fig.update_layout(margin=dict(l=0,r=0,t=30,b=0))
    return fig


def create_aggregate_chart(df, group_col, agg_specs, chart='bar', time_group=None):
    """Create aggregate chart.

    agg_specs: list of dicts: [{'agg_col': 'sales', 'agg_func': 'sum', 'label': 'sum(sales)'}]
    time_group: optional granularity like 'month' if grouping on a datetime column
    """
    func_map = {'sum': 'sum', 'avg': 'mean', 'mean': 'mean', 'count': 'count', 'min': 'min', 'max': 'max'}

    df2 = df.copy()
    if time_group and pd.api.types.is_datetime64_any_dtype(df2[group_col]):
        if time_group == 'month':
            df2[group_col] = df2[group_col].dt.to_period('M').dt.to_timestamp()
        elif time_group == 'year':
            df2[group_col] = df2[group_col].dt.to_period('Y').dt.to_timestamp()
        elif time_group == 'quarter':
            df2[group_col] = df2[group_col].dt.to_period('Q').dt.to_timestamp()

    agg_dict = {}
    labels = []
    for spec in agg_specs:
        col = spec['agg_col']
        func = func_map.get(spec.get('agg_func', 'sum'), 'sum')
        label = spec.get('label', f"{func}({col})")
        agg_dict[label] = (col, func)
        labels.append(label)

    agg = df2.groupby(group_col).agg(**agg_dict).reset_index()

    # produce chart
    if chart == 'bar':
        fig = px.bar(agg, x=group_col, y=labels)
    elif chart == 'line':
        fig = px.line(agg, x=group_col, y=labels)
    elif chart == 'pie' and len(labels) == 1:
        fig = px.pie(agg, names=group_col, values=labels[0])
    else:
        # fallback to bar
        fig = px.bar(agg, x=group_col, y=labels)

    return fig

