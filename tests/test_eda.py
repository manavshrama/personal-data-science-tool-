import pandas as pd
from modules.eda import detect_outliers


def test_detect_outliers_simple():
    df = pd.DataFrame({'a':[1,2,3,100], 'b':[10,11,12,13]})
    res = detect_outliers(df, z_thresh=2.0)
    assert 'summary' in res
    assert res['summary']['rows_flagged'] >= 1


def test_no_numeric_columns():
    df = pd.DataFrame({'x':['a','b','c']})
    res = detect_outliers(df)
    assert res['summary']['message'] == 'No numeric columns for outlier detection'
