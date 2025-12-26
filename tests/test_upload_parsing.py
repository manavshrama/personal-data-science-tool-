import io
from modules import upload


class DummyUpload(io.BytesIO):
    def __init__(self, b, name):
        super().__init__(b)
        self.name = name


def test_read_csv_detect_delimiter():
    csv = 'a,b,c\n1,2,3\n'
    u = DummyUpload(csv.encode('utf-8'), 'test.csv')
    df, meta = upload._read_file(u)
    assert df is not None
    assert meta.get('detected_delimiter') == ','


def test_read_ndjson():
    nd = b'{"a":1}\n{"a":2}\n'
    u = DummyUpload(nd, 'data.json')
    df, meta = upload._read_file(u)
    assert df is not None
    assert meta.get('format') in ('ndjson','json')


def test_read_messy_delimiters_fallback():
    txt = b'city;sales;profit\nNew York;100;20\n'
    u = DummyUpload(txt, 'messy.txt')
    df, meta = upload._read_file(u)
    assert df is not None
    assert meta.get('detected_delimiter') in (';',',','\t','|')


def test_read_excel():
    import pandas as pd
    df_test = pd.DataFrame({'a': [1, 2], 'b': [3, 4]})
    bio = io.BytesIO()
    df_test.to_excel(bio, index=False)
    bio.seek(0)
    u = DummyUpload(bio.read(), 'test.xlsx')
    df, meta = upload._read_file(u)
    assert df is not None
    assert 'sheets' in meta
    assert meta['sheets'] == ['Sheet1']
