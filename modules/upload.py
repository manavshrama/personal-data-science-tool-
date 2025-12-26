import streamlit as st
import pandas as pd
import io
import csv
from .utils import detect_delimiter, try_decode

ALLOWED_TYPES = ["csv", "txt", "json", "xlsx"]


def _read_file(uploaded):
    """Read uploaded file and return (DataFrame, metadata).

    Metadata includes detected delimiter, encoding, sheet names for Excel, or format hints.
    """
    name = getattr(uploaded, 'name', '').lower()
    raw = uploaded.read()
    uploaded.seek(0)

    try:
        if name.endswith(('.csv', '.txt')):
            with st.spinner('Parsing text file...'):
                text = try_decode(raw)
                delimiter = detect_delimiter(text)
                # Use python engine for flexible parsing and support irregular delimiters
                df = pd.read_csv(io.StringIO(text), delimiter=delimiter, engine='python')
                return df, {'detected_delimiter': delimiter}

        elif name.endswith('.json'):
            with st.spinner('Parsing JSON...'):
                text = try_decode(raw)
                # Try standard JSON then newline-delimited JSON
                try:
                    df = pd.read_json(io.StringIO(text))
                    return df, {'format': 'json'}
                except ValueError:
                    df = pd.read_json(io.StringIO(text), lines=True)
                    return df, {'format': 'ndjson'}

        elif name.endswith('.xlsx'):
            with st.spinner('Reading Excel file...'):
                bio = io.BytesIO(raw)
                xls = pd.ExcelFile(bio)
                sheets = xls.sheet_names
                # Read first sheet by default
                df = pd.read_excel(bio, sheet_name=sheets[0])
                return df, {'sheets': sheets}

        else:
            # Fallback: attempt CSV parser
            with st.spinner('Parsing file...'):
                text = try_decode(raw)
                delimiter = detect_delimiter(text)
                df = pd.read_csv(io.StringIO(text), delimiter=delimiter, engine='python')
                return df, {'detected_delimiter': delimiter}

    except Exception as e:
        st.error(f"Failed to parse file: {e}")
        return None, {}


def upload_page():
    st.header("Upload dataset")
    uploaded = st.file_uploader("Upload CSV / Excel / TXT / JSON", type=["csv", "xlsx", "txt", "json"])
    if uploaded is not None:
        df, meta = _read_file(uploaded)
        if df is not None:
            st.session_state['df'] = df
            st.session_state['df_meta'] = meta or {}
            st.session_state['dataset_name'] = uploaded.name
            st.success("File loaded into session")
            st.write(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}")
            st.write(df.head())

            # Show detected delimiter and allow manual override for text-like files
            if uploaded.name.lower().endswith(('.csv', '.txt')):
                detected = meta.get('detected_delimiter', ',')
                options = [detected, ',', '\t', ';', '|']
                options = list(dict.fromkeys(options))
                sel = st.selectbox('Detected delimiter (override if incorrect)', options=options, index=0)
                if sel != detected:
                    try:
                        text = try_decode(uploaded.read())
                        uploaded.seek(0)
                        df = pd.read_csv(io.StringIO(text), delimiter=sel, engine='python')
                        st.session_state['df'] = df
                        st.info(f"Re-parsed using delimiter: '{sel}'")
                        st.write(df.head())
                    except Exception as e:
                        st.error(f"Failed to re-parse with delimiter '{sel}': {e}")

            if st.button("Show data types and missing value counts"):
                st.write(df.dtypes)
                st.write(df.isna().sum())

            # Offer quick downloads
            from . import conversion as _conv
            _conv._show_downloads(df)

    if st.session_state.get('df') is not None:
        if st.button('Clear dataset'):
            st.session_state['df'] = None
            st.session_state['df_meta'] = {}
            st.session_state['dataset_name'] = None
            st.success('Dataset cleared')
