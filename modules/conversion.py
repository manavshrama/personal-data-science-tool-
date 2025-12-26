import streamlit as st
import pandas as pd
import io


def conversion_page():
    st.header("Conversion tools")
    df = st.session_state.get('df')
    st.write("Upload a file or use the session dataset for conversion.")

    uploaded = st.file_uploader("Upload file to convert (CSV, TXT, JSON, XLSX)", type=["csv","txt","json","xlsx"] , key='conv')
    if uploaded is not None:
        try:
            # Reuse upload parser to benefit from delimiter detection and encoding fallbacks
            from .upload import _read_file
            df, meta = _read_file(uploaded)
            st.write(df.head())
            _show_downloads(df)
        except Exception as e:
            st.error(f"Conversion error: {e}")

    if df is not None:
        st.subheader('Session dataset')
        st.write(df.head())
        _show_downloads(df)


def _show_downloads(df: pd.DataFrame):
    # CSV
    csv_buf = io.StringIO()
    df.to_csv(csv_buf, index=False)
    csv_bytes = csv_buf.getvalue().encode('utf-8')
    st.download_button('Download CSV', data=csv_bytes, file_name='data.csv', mime='text/csv')

    # TSV
    tsv_buf = io.StringIO()
    df.to_csv(tsv_buf, index=False, sep='\t')
    st.download_button('Download TSV', data=tsv_buf.getvalue().encode('utf-8'), file_name='data.tsv', mime='text/tab-separated-values')

    # JSON
    json_buf = io.StringIO()
    df.to_json(json_buf, orient='records', force_ascii=False)
    st.download_button('Download JSON', data=json_buf.getvalue().encode('utf-8'), file_name='data.json', mime='application/json')

    # Excel
    bytes_buf = io.BytesIO()
    try:
        df.to_excel(bytes_buf, index=False, engine='openpyxl')
        bytes_buf.seek(0)
        st.download_button('Download Excel (.xlsx)', data=bytes_buf.read(), file_name='data.xlsx', mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    except Exception:
        st.warning('Excel export currently requires openpyxl. See README.')
