from modules import utils


def test_try_decode_utf8():
    b = 'hello, world'.encode('utf-8')
    assert utils.try_decode(b) == 'hello, world'


def test_detect_delimiter_commas():
    text = 'a,b,c\n1,2,3\n'
    assert utils.detect_delimiter(text) == ','


def test_detect_delimiter_semicolon():
    text = 'a;b;c\n1;2;3\n'
    assert utils.detect_delimiter(text) == ';'


def test_is_lat_lon_columns():
    import pandas as pd
    df = pd.DataFrame({'latitude':[1.0], 'longitude':[2.0], 'city':['X']})
    lat, lon = utils.is_lat_lon_columns(df)
    assert lat == 'latitude' and lon == 'longitude'


def test_detect_region_column():
    import pandas as pd
    df = pd.DataFrame({'country':['US','UK','CA'], 'value':[1,2,3]})
    assert utils.detect_region_column(df) == 'country'
