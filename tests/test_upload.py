import pandas as pd
from modules.upload import _read_file
import io


def test_csv_read():
    content = io.BytesIO(b"a,b,c\n1,2,3\n4,5,6")
    content.name = 'test.csv'
    df, meta = _read_file(content)
    assert isinstance(df, pd.DataFrame)
    assert df.shape == (2,3)
    assert meta.get('detected_delimiter') == ','


def test_ndjson_read():
    content = io.BytesIO(b'{"a":1,"b":2}\n{"a":3,"b":4}')
    content.name = 'test.json'
    df, meta = _read_file(content)
    assert isinstance(df, pd.DataFrame)
    assert df.shape == (2,2)
    assert meta.get('format') == 'ndjson'


def test_semicolon_delimiter():
    content = io.BytesIO(b"a;b;c\n1;2;3\n")
    content.name = 'test.txt'
    df, meta = _read_file(content)
    assert isinstance(df, pd.DataFrame)
    assert df.shape[0] == 1
    assert meta.get('detected_delimiter') == ';'
