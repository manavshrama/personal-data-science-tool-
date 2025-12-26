import streamlit as st
import pandas as pd
from modules.chatbot import _match_intent, handle_intent


def test_match_histogram_intent():
    assert _match_intent('create histogram of sales') == 'show column distributions'


def test_match_bar_intent():
    assert _match_intent('create bar chart of revenue by city') == 'create bar chart'


def test_handle_intent_histogram_with_column():
    df = pd.DataFrame({'sales':[1,2,3], 'city':['A','B','C']})
    t, payload = handle_intent('show column distributions', 'create histogram of sales', df)
    assert t == 'plot' and payload.get('type') == 'histogram' and payload.get('column') == 'sales'


def test_handle_intent_map_detect():
    df = pd.DataFrame({'latitude':[1,2], 'longitude':[3,4]})
    t, payload = handle_intent('plot map', 'plot latitude longitude map', df)
    assert t == 'map' and payload.get('lat') == 'latitude' and payload.get('lon') == 'longitude'
