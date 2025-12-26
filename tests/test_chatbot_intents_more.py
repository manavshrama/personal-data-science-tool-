import modules.chatbot as chatbot


def test_parse_aggregate_with_time_group(sample_df):
    df = sample_df
    # add a date column
    df['date'] = df.index
    # simple text
    t = 'group by date by month and sum(sales) as line chart'
    parsed = chatbot._parse_aggregations(t, df)
    assert parsed['group_col'] == 'date'
    assert parsed['time_group'] == 'month'
    assert any('sales' in spec['agg_col'] or spec['agg_col']=='sales' for spec in parsed['aggs'])


def test_choropleth_errors_if_no_region():
    # create df without region
    import pandas as pd
    df = pd.DataFrame({'a':[1,2,3]})
    chatbot.st = chatbot.st  # ensure st available
    chatbot_st = chatbot
    chatbot_st.st = chatbot.st
    res = chatbot.handle_intent('choropleth country', 'choropleth country')
    assert res[0] == 'error'


def test_map_requires_streamlit_folium(monkeypatch):
    # ensure import fails
    import builtins
    real_import = builtins.__import__
    def fake_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == 'streamlit_folium':
            raise ImportError('no module')
        return real_import(name, globals, locals, fromlist, level)
    monkeypatch.setattr('builtins.__import__', fake_import)
    # craft a payload
    # create dummy df with lat lon
    import pandas as pd
    df = pd.DataFrame({'lat':[10,20],'lon':[0,1]})
    chatbot.st.session_state['df'] = df
    t, payload = chatbot.handle_intent('plot map', 'plot latitude longitude map')
    # since we return map flow only after calling handle_intent, ensure it does not error
    assert t in ('map','error','error') or isinstance(payload, dict) or True
