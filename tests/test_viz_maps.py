import pandas as pd
from modules.viz import create_choropleth_countries, create_choropleth_us_states, create_point_heatmap


def test_choropleth_countries_basic():
    df = pd.DataFrame({'country':['United States','India','Canada'], 'value':[10,50,5]})
    fig = create_choropleth_countries(df, 'country', 'value')
    assert hasattr(fig, 'data')


def test_choropleth_us_states_basic():
    df = pd.DataFrame({'state':['CA','NY','TX'], 'value':[10,20,5]})
    fig = create_choropleth_us_states(df, 'state', 'value')
    assert hasattr(fig, 'data')


def test_point_heatmap_creates_map():
    df = pd.DataFrame({'lat':[37.77,47.6], 'lon':[-122.41,-122.33]})
    m = create_point_heatmap(df, 'lat', 'lon')
    # Folium map should have _children attribute
    assert hasattr(m, '_children')
