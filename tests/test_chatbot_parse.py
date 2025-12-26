from modules.chatbot import _parse_aggregations
import pandas as pd


def test_parse_multi_aggregations():
    df = pd.DataFrame({'city':['A','B'],'sales':[10,20],'price':[1,2]})
    res = _parse_aggregations('group by city and sum(sales), avg(price) as bar chart', df)
    assert res['group_col'] == 'city'
    assert len(res['aggs']) == 2
    assert res['aggs'][0]['agg_col'] == 'sales'
    assert res['aggs'][1]['agg_col'] == 'price'
    assert res['chart'] == 'bar'


def test_parse_time_grouping():
    df = pd.DataFrame({'date':pd.to_datetime(['2020-01-02','2020-02-03']),'sales':[1,2]})
    res = _parse_aggregations('group by date by month and sum(sales) as line chart', df)
    assert res['group_col'] == 'date'
    assert res['time_group'] == 'month'
    assert res['chart'] == 'line'