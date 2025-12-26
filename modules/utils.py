import csv


def try_decode(raw: bytes) -> str:
    """Attempt common decodings and return text string."""
    for enc in ('utf-8-sig', 'utf-8', 'latin-1'):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    # As a last resort, replace errors
    return raw.decode('utf-8', errors='replace')


def detect_delimiter(text: str) -> str:
    try:
        sniffer = csv.Sniffer()
        dialect = sniffer.sniff(text[:4096])
        return dialect.delimiter
    except Exception:
        # Fallback heuristics
        if '\t' in text:
            return '\t'
        if ';' in text:
            return ';'
        if '|' in text:
            return '|'
        return ','


def is_lat_lon_columns(df):
    lat = [c for c in df.columns if 'lat' in c.lower() or 'latitude' in c.lower()]
    lon = [c for c in df.columns if 'lon' in c.lower() or 'longitude' in c.lower()]
    return (lat[0] if lat else None, lon[0] if lon else None)


def detect_region_column(df):
    """Detect a likely region column (country/state/region) from column names and basic value checks."""
    candidates = [c for c in df.columns if any(k in c.lower() for k in ['country','state','region','country_name','countryname'])]
    if not candidates:
        # look for short columns with many unique string values that look like names
        text_cols = [c for c in df.columns if df[c].dtype == 'object' and df[c].nunique() > 1 and df[c].nunique() < len(df)*0.9]
        if text_cols:
            # prefer columns with 'name' or 'location' in name
            for c in text_cols:
                if any(k in c.lower() for k in ['name','location','area']):
                    return c
            return text_cols[0]
    else:
        return candidates[0]
    return None
