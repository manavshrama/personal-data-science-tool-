import streamlit as st
import re
from . import eda, viz, conversion
from .utils import is_lat_lon_columns, detect_region_column


# Intent keywords and short phrases
INTENTS = {
    'show eda': ['show eda', 'eda', 'explore data', 'summarize dataset', 'summary'],
    'find missing values': ['missing', 'find missing', 'missing values'],
    'plot correlation heatmap': ['correlation', 'heatmap', 'correlation heatmap'],
    'show column distributions': ['distribution', 'distributions', 'histogram', 'show distributions', 'plot histogram'],
    'detect outliers': ['outlier', 'outliers', 'detect outliers'],
    'convert file to excel': ['convert', 'to excel', 'export excel', 'convert to excel', 'export to excel'],
    'plot map': ['map', 'latitude', 'longitude', 'lat', 'lon', 'map of'],
    'choropleth country': ['country map','country choropleth','choropleth','country wise map','country wise choropleth'],
    'choropleth state': ['state map','state choropleth','state wise map','state wise choropleth','us states']
}


def get_help_text():
    """Return markdown-formatted help text describing supported commands."""
    return '''
**Supported commands (examples)**

- `show eda` — show dataset summary and EDA tools (head/describe/missing matrix)
- `find missing values` — list missing counts per column
- `plot correlation heatmap` — render a correlation heatmap for numeric columns
- `show column distributions` — plot histograms for numeric columns
- `detect outliers` — detect and list rows flagged by IQR and Z-score methods
- `convert file to excel` — prepare conversion/download links for the loaded dataset
- `group by <col> and sum(sales) as bar chart` — aggregated charts with group-by and multiple aggs
- `plot latitude longitude map` — create a point map from lat/lon columns
- `choropleth country` / `choropleth state` — render choropleth maps by region using a numeric value column

**Tips**
- Use column names directly in commands, e.g. `histogram of sales` or `sum(sales) by city`.
- Press `/` to focus the quick send input in the sidebar and use Enter to send.
- Use **Ctrl/Cmd+Enter** inside the multi-line chat box to send.
'''


def get_help_html():
    """Convert the simple markdown help text to minimal safe HTML for modal rendering.

    This is a tiny, dependency-free converter that handles **bold**, `inline code`, and lists.
    """
    text = get_help_text()
    # Escape basic HTML characters to be safe
    text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

    # Convert bold **text**
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    # Convert inline code `code`
    text = re.sub(r'`(.+?)`', r'<code>\1</code>', text)
    # Convert lists: lines starting with -
    lines = text.split('\n')
    out = []
    in_list = False
    for ln in lines:
        if ln.strip().startswith('- '):
            if not in_list:
                out.append('<ul>')
                in_list = True
            item = ln.strip()[2:]
            out.append(f'<li class="help-item">{item}</li>')
        else:
            if in_list:
                out.append('</ul>')
                in_list = False
            if ln.strip() == '':
                out.append('<p></p>')
            else:
                out.append(f'<p>{ln.strip()}</p>')
    if in_list:
        out.append('</ul>')
    html = '\n'.join(out)

    # Add example buttons around code snippets for quick autofill
    # Replace list items containing a code span (common for examples) with button html
    html = re.sub(r'<li class="help-item">(.*?<code>(.+?)</code>.*)</li>',
                  r'<li class="help-item"><button class="help-example" data-cmd="\2">\1</button></li>', html)
    return html


def _find_columns_in_text(text: str, df):
    """Return list of columns matching tokens in text (case-insensitive substring match)."""
    if df is None:
        return []
    cols = list(df.columns)
    t = text.lower()
    matches = []
    for c in cols:
        if c.lower() in t:
            matches.append(c)
    # also match patterns like 'column name' or 'column: name'
    # simple tokenize by non-word chars
    tokens = re.findall(r"[\w\-]+", t)
    for tok in tokens:
        for c in cols:
            if tok == c.lower() and c not in matches:
                matches.append(c)
    return matches


def _parse_aggregations(text: str, df):
    """Parse aggregation requests with possible multiple aggs and time group.

    Examples supported:
    - 'group by city and sum(sales) as bar chart'
    - 'group by date by month and sum(sales) as line chart'
    - 'group by city and sum(sales), avg(price) as bar chart'

    Returns dict: {'group_col':..., 'aggs':[{'agg_col', 'agg_func','label'}], 'chart':..., 'time_group':...}
    """
    res = {'aggs': [], 'group_col': None, 'chart': 'bar', 'time_group': None}
    t = text.lower()

    # group column
    m = re.search(r'group by\s+([\w\-]+)', t)
    if m:
        res['group_col'] = m.group(1)
    # time grouping
    tg = re.search(r'by\s+(month|year|quarter)', t)
    if tg:
        res['time_group'] = tg.group(1)

    # chart type
    ch = re.search(r'as\s+(bar|line|pie|map)', t)
    if ch:
        res['chart'] = ch.group(1)

    # find all aggregation functions like sum(col) or sum of col
    aggs = re.findall(r'(sum|avg|mean|count|min|max)\s*\(?\s*([\w\-]+)\s*\)?', t)
    for a in aggs:
        func, col = a
        # map avg to mean
        res['aggs'].append({'agg_func': func, 'agg_col': col, 'label': f"{func}({col})"})

    # fallback: try 'sum of sales' style
    if not res['aggs']:
        ag2 = re.findall(r'(sum|avg|mean|count|min|max)\s+of\s+([\w\-]+)', t)
        for a in ag2:
            func, col = a
            res['aggs'].append({'agg_func': func, 'agg_col': col, 'label': f"{func}({col})"})

    # normalize group_col and agg_col names to actual df columns if possible
    if df is not None:
        if res['group_col']:
            match = next((c for c in df.columns if c.lower() == res['group_col']), None)
            if match:
                res['group_col'] = match
        for spec in res['aggs']:
            match = next((c for c in df.columns if c.lower() == spec['agg_col']), None)
            if match:
                spec['agg_col'] = match

    return res


def _match_intent(text: str):
    t = text.lower()
    # direct keyword match
    for intent, keys in INTENTS.items():
        for k in keys:
            if k in t:
                return intent

    # aggregation patterns: e.g. 'group by city and sum(sales) as bar chart' or 'group by city, sum of sales as bar chart'
    agg_pattern = re.search(r'group by\s+([\w\-]+).*?(sum|avg|mean|count|min|max)\s*\(?([\w\-]+)\)?(?:.*as\s+(bar|line|pie|map))?', t)
    if agg_pattern:
        return 'aggregate'

    # pattern-based parsing
    if re.search(r'plot .* map|latitude|longitude|lat lon', t):
        return 'plot map'
    if re.search(r'plot .* histogram|create histogram|histogram of', t):
        return 'show column distributions'
    if re.search(r'bar chart|create bar chart|plot .* bar', t):
        return 'create bar chart'
    return None


def handle_intent(intent, text, df=None):
    if df is None:
        df = st.session_state.get('df')

    if intent == 'show eda':
        return ('eda', None)

    if intent == 'find missing values':
        if df is None:
            return ('error', 'No dataset loaded')
        return ('table', df.isna().sum())

    if intent == 'plot correlation heatmap':
        return ('plot', {'type': 'correlation'})

    if intent == 'show column distributions':
        cols = _find_columns_in_text(text, df)
        # pick first column if present, otherwise let EDA show UI
        if cols:
            return ('plot', {'type': 'histogram', 'column': cols[0]})
        else:
            return ('plot', {'type': 'distributions'})

    if intent == 'detect outliers':
        if df is None:
            return ('error', 'No dataset loaded')
        return ('table', eda.detect_outliers(df))

    if intent == 'convert file to excel':
        if df is None:
            return ('error', 'No dataset loaded')
        return ('convert', df)

    if intent == 'aggregate':
        parsed = _parse_aggregations(text, df)
        if not parsed['group_col'] or not parsed['aggs']:
            return ('error', 'Could not parse aggregation request or missing columns')
        return ('plot', {'type': 'aggregate', 'group_col': parsed['group_col'], 'aggs': parsed['aggs'], 'chart': parsed.get('chart','bar'), 'time_group': parsed.get('time_group')})

    if intent in ('plot map','choropleth country','choropleth state','create bar chart'):
        # attempt to find lat/lon or columns
        if df is None:
            return ('error', 'No dataset loaded')
        lat, lon = is_lat_lon_columns(df)
        cols = _find_columns_in_text(text, df)

        # choropleth country
        if intent == 'choropleth country':
            region = detect_region_column(df)
            # pick a numerical column to aggregate if mentioned
            aggs = _parse_aggregations(text, df)
            if not region:
                return ('error', 'No region/country column detected')
            if not aggs['aggs']:
                # try to find numeric column
                num = df.select_dtypes(include=['number']).columns
                if len(num) == 0:
                    return ('error', 'No numeric column found to use as value')
                valcol = num[0]
            else:
                valcol = aggs['aggs'][0]['agg_col']
            return ('plot_choropleth', {'type':'country','region':region,'value':valcol})

        # choropleth state
        if intent == 'choropleth state':
            region = detect_region_column(df)
            aggs = _parse_aggregations(text, df)
            if not region:
                return ('error', 'No state/region column detected')
            if not aggs['aggs']:
                num = df.select_dtypes(include=['number']).columns
                if len(num) == 0:
                    return ('error', 'No numeric column found to use as value')
                valcol = num[0]
            else:
                valcol = aggs['aggs'][0]['agg_col']
            return ('plot_choropleth', {'type':'state','region':region,'value':valcol})

        # bar chart with x and y
        if intent == 'create bar chart':
            # try to parse 'bar chart of <y> by <x>' or 'bar chart x y'
            m = re.search(r'bar.* (?:of )?([\w\-]+)(?: by ([\w\-]+))?', text.lower())
            if m:
                ycol = m.group(1)
                xcol = m.group(2) if m.group(2) else None
                # map to actual column names
                xcol_match = next((c for c in df.columns if c.lower() == xcol), None) if xcol else None
                ycol_match = next((c for c in df.columns if c.lower() == ycol), None)
                if ycol_match and xcol_match:
                    return ('plot', {'type': 'bar', 'x': xcol_match, 'y': ycol_match})
            # fallback: if two columns mentioned
            if len(cols) >= 2:
                return ('plot', {'type': 'bar', 'x': cols[1], 'y': cols[0]})
            return ('error', 'Could not determine columns for bar chart')

        # map
        if intent == 'plot map':
            if lat and lon:
                return ('map', {'lat': lat, 'lon': lon})
            # try to see if text contains lat/long columns
            if len(cols) >= 2:
                return ('map', {'lat': cols[0], 'lon': cols[1]})
            return ('error', 'Could not detect latitude/longitude columns')
    return ('error', 'Unknown intent')


def _append_chat(role, text):
    history = st.session_state.get('chat_history', [])
    history.append({'role': role, 'text': text})
    st.session_state['chat_history'] = history


def _render_chat_history(container=None, max_messages=50):
    history = st.session_state.get('chat_history', [])
    if container is None:
        container = st
    container.markdown("<div class='chat-box'>", unsafe_allow_html=True)
    for m in history[-max_messages:]:
        cls = 'chat-user' if m.get('role') == 'user' else 'chat-bot'
        text = m.get('text')
        container.markdown(f"<div class='chat-message {cls}'>{text}</div>", unsafe_allow_html=True)
    container.markdown("</div>", unsafe_allow_html=True)


def _process_command(cmd, container=None):
    """Process a single command and render minimal results into container if provided."""
    intent = _match_intent(cmd)
    if not intent:
        _append_chat('bot', 'No matching intent found')
        return
    t, payload = handle_intent(intent, cmd)

    if t == 'eda':
        _append_chat('bot', 'Showing EDA views')
        if container:
            container.write('Opened EDA views in main area. Switch to EDA page to interact further.')
        return

    if t == 'table':
        _append_chat('bot', 'Displayed table')
        if container:
            container.write(payload)
        return

    if t == 'convert':
        _append_chat('bot', 'Prepared download links for dataset')
        if container:
            container.write('Download buttons prepared in Conversion page or below (see main page).')
        return

    if t == 'plot':
        ptype = payload.get('type')
        if ptype == 'correlation':
            _append_chat('bot', 'Rendered correlation heatmap (main area)')
            eda._corr_heatmap(st.session_state.get('df'))
        elif ptype == 'distributions':
            _append_chat('bot', 'Rendered distributions (main area)')
            eda._distributions(st.session_state.get('df'))
        elif ptype == 'histogram':
            col = payload.get('column')
            if col:
                fig = viz.create_histogram(st.session_state.get('df'), col, bins=30)
                if container:
                    container.plotly_chart(fig, use_container_width=True)
                else:
                    st.plotly_chart(fig, use_container_width=True)
                _append_chat('bot', f'Rendered histogram for {col}')
            else:
                _append_chat('bot', 'No column identified for histogram')
        elif ptype == 'bar':
            fig = viz.create_bar_chart(st.session_state.get('df'), payload['x'], payload['y'])
            if container:
                container.plotly_chart(fig, use_container_width=True)
            else:
                st.plotly_chart(fig, use_container_width=True)
            _append_chat('bot', f'Rendered bar chart {payload["y"]} by {payload["x"]}')
        elif ptype == 'aggregate':
            grp = payload.get('group_col')
            aggs = payload.get('aggs')
            chart = payload.get('chart')
            time_group = payload.get('time_group')
            fig = viz.create_aggregate_chart(st.session_state.get('df'), grp, aggs, chart=chart, time_group=time_group)
            if container:
                container.plotly_chart(fig, use_container_width=True)
            else:
                st.plotly_chart(fig, use_container_width=True)
            _append_chat('bot', f'Rendered aggregated {chart} grouped by {grp}')
        else:
            _append_chat('bot', 'Plot intent routed but no handler found')
        return

    if t == 'map':
        lat = payload.get('lat')
        lon = payload.get('lon')
        m = viz.create_latlon_map(st.session_state.get('df'), lat, lon)
        try:
            st_f = __import__('streamlit_folium', fromlist=['st_folium']).st_folium
        except Exception:
            _append_chat('bot', 'Could not render map: streamlit_folium is not installed')
            if container:
                container.markdown('<div class="alert-warn">Map rendering requires the <code>streamlit-folium</code> package. Install it to view maps.</div>', unsafe_allow_html=True)
            else:
                st.markdown('Map rendering requires the streamlit-folium package. Install it to view maps.')
            return
        if container:
            st_f(m, width=300)
            _append_chat('bot', 'Rendered small map in the widget')
        else:
            st_f(m, width=700)
            _append_chat('bot', 'Rendered map from detected latitude/longitude')
        return

    if t == 'plot_choropleth':
        typ = payload.get('type')
        region = payload.get('region')
        val = payload.get('value')
        if typ == 'country':
            fig = viz.create_choropleth_countries(st.session_state.get('df'), region, val)
            if container:
                container.plotly_chart(fig, use_container_width=True)
            else:
                st.plotly_chart(fig, use_container_width=True)
            _append_chat('bot', f'Rendered country choropleth using {region} and {val}')
            return
        elif typ == 'state':
            fig = viz.create_choropleth_us_states(st.session_state.get('df'), region, val)
            if container:
                container.plotly_chart(fig, use_container_width=True)
            else:
                st.plotly_chart(fig, use_container_width=True)
            _append_chat('bot', f'Rendered state choropleth using {region} and {val}')
            return

    if t == 'error':
        _append_chat('bot', payload)
        return

    _append_chat('bot', f'Intent routed: {intent}')


def chatbot_page():
    st.header('Offline Chatbot')
    st.write('Try commands or use the chat widget in the sidebar for quick access.')

    cmd = st.text_input('Command')
    if st.button('Run') and cmd:
        _append_chat('user', cmd)
        _process_command(cmd)

    # render chat history
    _render_chat_history()
