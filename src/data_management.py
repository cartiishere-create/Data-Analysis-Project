import pandas as pd
import numpy as np

UNKNOWN = {'unknown', 'n/a', 'na', 'not specified', 'not applicable'}

def load_dataset(uploaded_file=None, default_path='assets/StackOverflow_Developer_Survey_2026_Dataset.xlsx'):
    if uploaded_file is not None:
        name = uploaded_file.name.lower()
        if name.endswith('.csv'):
            return pd.read_csv(uploaded_file)
        if name.endswith(('.xlsx', '.xls')):
            return pd.read_excel(uploaded_file, sheet_name='Student Dataset')
        raise ValueError('Upload a CSV or Excel file.')
    return pd.read_excel(default_path, sheet_name='Student Dataset')

def quality_report(df):
    missing = pd.DataFrame({'Column': df.columns, 'Missing Count': df.isna().sum().values,
                            'Missing %': (df.isna().mean().values * 100).round(2)})
    duplicates = int(df.duplicated().sum())
    compare_cols = [c for c in df.columns if c != 'ResponseId']
    near_duplicates = int(df.duplicated(subset=compare_cols).sum()) if compare_cols else 0
    return missing.sort_values('Missing %', ascending=False), duplicates, near_duplicates

def normalize_text(df):
    out = df.copy()
    for col in out.select_dtypes(include=['object', 'string']).columns:
        out[col] = out[col].map(lambda x: x.strip() if isinstance(x, str) else x)
        # Normalize case only for short single-value categorical fields, not semicolon lists.
        if col not in {'ResponseId'} and not out[col].dropna().astype(str).str.contains(';', regex=False).any():
            out[col] = out[col].map(lambda x: x.title() if isinstance(x, str) and x.lower() not in UNKNOWN else x)
        out[col] = out[col].map(lambda x: np.nan if isinstance(x, str) and x.strip().lower() in UNKNOWN else x)
    return out

def clean_dataset(df, drop_duplicates=True, normalize=True, fix_numeric=True):
    out = df.copy()
    if normalize:
        out = normalize_text(out)
    if drop_duplicates:
        out = out.drop_duplicates().copy()
    if fix_numeric:
        for col in ['WorkExp', 'ConvertedCompYearly', 'Compensation', 'JobSat']:
            if col in out.columns:
                out[col] = pd.to_numeric(out[col], errors='coerce')
        # YearsCode contains valid text ranges such as '< 1' and 'More than 50'; preserve original and add numeric estimate.
        if 'YearsCode' in out.columns:
            raw = out['YearsCode'].astype('string').str.strip()
            mapped = raw.str.extract(r'(-?\d+(?:\.\d+)?)', expand=False)
            out['YearsCodeNumeric'] = pd.to_numeric(mapped, errors='coerce')
        # Age is a survey category, but injected numeric strings are invalid categories.
        if 'Age' in out.columns:
            valid_age = {'under 18 years old','18-24 years old','25-34 years old','35-44 years old',
                         '45-54 years old','55-64 years old','65 years or older','prefer not to say'}
            out['Age'] = out['Age'].map(lambda x: x if pd.isna(x) or str(x).strip().lower() in valid_age else np.nan)
        if 'WorkExp' in out.columns:
            out.loc[(out['WorkExp'] < 0) | (out['WorkExp'] > 60), 'WorkExp'] = np.nan
        if 'ConvertedCompYearly' in out.columns:
            out.loc[(out['ConvertedCompYearly'] <= 0) | (out['ConvertedCompYearly'] > 2_000_000), 'ConvertedCompYearly'] = np.nan
    return out

def impute_missing(df, strategy='Keep missing'):
    out = df.copy()
    if strategy == 'Keep missing':
        return out
    for col in out.columns:
        if out[col].isna().sum() == 0:
            continue
        if pd.api.types.is_numeric_dtype(out[col]):
            if strategy == 'Median': out[col] = out[col].fillna(out[col].median())
            elif strategy == 'Mean': out[col] = out[col].fillna(out[col].mean())
            elif strategy == 'Mode':
                mode = out[col].mode(dropna=True)
                if not mode.empty: out[col] = out[col].fillna(mode.iloc[0])
        elif strategy == 'Mode':
            mode = out[col].mode(dropna=True)
            if not mode.empty: out[col] = out[col].fillna(mode.iloc[0])
    return out

def detect_outliers_iqr(series):
    x = pd.to_numeric(series, errors='coerce').dropna()
    if x.empty: return pd.Series(False, index=series.index)
    q1, q3 = x.quantile([.25,.75]); iqr=q3-q1
    return (pd.to_numeric(series, errors='coerce') < q1-1.5*iqr) | (pd.to_numeric(series, errors='coerce') > q3+1.5*iqr)
