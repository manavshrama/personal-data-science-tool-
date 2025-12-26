import pandas as pd
import streamlit as st
from modules.chatbot import _match_intent, handle_intent


def test_aggregate_intent_match():
    assert _match_intent('group by city and sum(sales) as bar chart') == 'aggregate'


def test_handle_aggregate_intent():
    st.session_state['df'] = pd.DataFrame({'city': ['A','A','B'], 'sales':[10,20,5]})
    t, payload = handle_intent('aggregate', 'group by city and sum(sales) as bar chart')
    assert t == 'plot'
    assert payload['type'] == 'aggregate'
    assert payload['group_col'] == 'city'
    assert payload['agg_col'] == 'sales'
    assert payload['agg_func'] in ['sum','avg','mean','count','min','max']
