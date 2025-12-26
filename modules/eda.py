import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import plotly.express as px
import io


@st.cache_data
def _compute_correlation(num_df: pd.DataFrame, method: str = 'pearson') -> pd.DataFrame:
    return num_df.corr(method=method)


def eda_page():
    st.header('Exploratory Data Analysis')
    df = st.session_state.get('df')
    if df is None:
        st.info('No dataset in session. Upload one first.')
        return

    # Preview controls
    st.subheader('Preview')
    cols = df.columns.tolist()
    n = st.number_input('Rows to preview', min_value=1, max_value=min(1000, max(10, df.shape[0])), value=5)
    st.write(df.head(n))
    if st.checkbox('Show tail'):
        t = st.number_input('Rows to show from tail', min_value=1, max_value=min(1000, max(10, df.shape[0])), value=5, key='tail_n')
        st.write(df.tail(t))

    # Describe / summary
    if st.button('Show describe()'):
        desc = df.describe(include='all')
        st.dataframe(desc)
        _download_df_as_csv(desc, 'describe.csv')

    # Missing values
    st.subheader('Missing values')
    if st.button('Show missing value matrix'):
        _missing_matrix(df)

    mv_table = (df.isna().sum()).to_frame(name='missing_count')
    mv_table['missing_pct'] = (mv_table['missing_count'] / len(df)) * 100
    st.dataframe(mv_table)
    if st.button('Show columns with > 0% missing'):
        st.write(mv_table[mv_table['missing_count'] > 0])

    # Correlation
    st.subheader('Correlation')
    num = df.select_dtypes(include=[np.number])
    if num.shape[1] >= 2:
        corr_method = st.selectbox('Correlation method', ['pearson', 'spearman', 'kendall'])
        if st.button('Show correlation heatmap'):
            _corr_heatmap(num, method=corr_method)
    else:
        st.info('Not enough numeric columns for correlation.')

    # Distributions
    st.subheader('Distributions')
    num_cols = num.columns.tolist()
    choices = st.multiselect('Select numeric columns', options=num_cols, default=num_cols[:3])
    plot_type = st.selectbox('Plot type', ['histogram', 'kde', 'box', 'violin'])
    bins = st.slider('Bins (for histogram)', min_value=5, max_value=200, value=30)
    if st.button('Show distributions'):
        _distributions(df, choices, plot_type, bins)

    # Outliers
    st.subheader('Outliers')
    z_thresh = st.number_input('Z-score threshold', value=3.0, format='%.2f')
    if st.button('Detect outliers (IQR & Z-score)'):
        res = detect_outliers(df, z_thresh=z_thresh)
        st.write(res['summary'])
        if st.checkbox('Show sample outlier rows'):
            st.write(res['rows'].head(50))


def _download_df_as_csv(df: pd.DataFrame, fname: str):
    buf = io.StringIO()
    df.to_csv(buf)
    st.download_button('Download CSV', buf.getvalue().encode('utf-8'), file_name=fname, mime='text/csv')


def _missing_matrix(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(10, max(3, int(len(df) / 50))))
    sns.heatmap(df.isnull(), cbar=False, yticklabels=False, cmap='viridis')
    st.pyplot(fig)


def _corr_heatmap(num_df: pd.DataFrame, method: str = 'pearson'):
    corr = _compute_correlation(num_df, method)
    # Use plotly for interactive heatmap
    fig = px.imshow(corr, text_auto=True, color_continuous_scale='RdBu', origin='lower')
    fig.update_layout(width=800, height=600)
    st.plotly_chart(fig, use_container_width=True)


def _distributions(df: pd.DataFrame, cols: list, plot_type: str, bins: int = 30):
    if not cols:
        st.warning('No columns selected')
        return
    for c in cols:
        data = df[c].dropna()
        if plot_type == 'histogram':
            fig = px.histogram(df, x=c, nbins=bins, marginal='rug')
        elif plot_type == 'kde':
            fig = px.density_contour(df, x=c) if len(data) > 2 else px.histogram(df, x=c, nbins=bins)
        elif plot_type == 'box':
            fig = px.box(df, y=c)
        elif plot_type == 'violin':
            fig = px.violin(df, y=c, box=True, points='outliers')
        else:
            fig = px.histogram(df, x=c)
        st.plotly_chart(fig, use_container_width=True)


def detect_outliers(df: pd.DataFrame, z_thresh: float = 3.0):
    num = df.select_dtypes(include=[np.number]).copy()
    res = {'iqr': {}, 'zscore': {}, 'rows': pd.DataFrame(), 'summary': {}}

    if num.empty:
        res['summary'] = {'message': 'No numeric columns for outlier detection'}
        return res

    # IQR method
    Q1 = num.quantile(0.25)
    Q3 = num.quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    iqr_flags = ((num < lower) | (num > upper))
    res['iqr'] = iqr_flags.sum().to_dict()

    # Z-score method
    mean = num.mean()
    std = num.std()
    z = ((num - mean).abs() / std)
    z_flags = (z > z_thresh)
    res['zscore'] = z_flags.sum().to_dict()

    # Rows flagged by either method
    any_flags = iqr_flags | z_flags
    rows = df[any_flags.any(axis=1)]
    res['rows'] = rows

    res['summary'] = {
        'total_rows': len(df),
        'rows_flagged': len(rows),
        'iqr_counts': res['iqr'],
        'zscore_counts': res['zscore']
    }

    return res
