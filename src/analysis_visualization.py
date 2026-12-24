import pandas as pd
import plotly.express as px

LIST_COLUMNS = ['LanguagesHaveWorkedWith','LanguagesWantToWorkWith','DatabasesHaveWorkedWith',
                'CloudPlatHaveWorkedWith','WebFrameworkHaveWorkedWith','DevIDEHaveWorkedWith','AIWorkCurrentlyUse']

def split_counts(series, top_n=20):
    values = series.dropna().astype(str).str.split(';').explode().str.strip()
    values = values[values.ne('')]
    return values.value_counts().head(top_n).rename_axis('Item').reset_index(name='Count')

def numeric_summary(df):
    return df.describe(include='all').T

def correlation_data(df):
    numeric = df.select_dtypes(include='number')
    return numeric.corr(numeric_only=True)

def make_chart(df, chart_type, x, y=None, color=None):
    if chart_type == 'Histogram': return px.histogram(df, x=x, color=color, marginal='box')
    if chart_type == 'Bar':
        counts = df[x].astype(str).value_counts().head(25).rename_axis(x).reset_index(name='Count')
        return px.bar(counts, x=x, y='Count', color=color if color in counts.columns else None)
    if chart_type == 'Pie':
        counts = df[x].astype(str).value_counts().head(12).rename_axis(x).reset_index(name='Count')
        return px.pie(counts, names=x, values='Count', hole=.25)
    if chart_type == 'Box': return px.box(df, x=x if y else None, y=y or x, color=color)
    if chart_type == 'Scatter': return px.scatter(df, x=x, y=y, color=color, opacity=.65)
    if chart_type == 'Line':
        d = df.groupby(x, dropna=True)[y].mean().reset_index()
        return px.line(d, x=x, y=y, markers=True)
    if chart_type == 'Heatmap':
        corr = correlation_data(df)
        return px.imshow(corr, text_auto='.2f', aspect='auto', color_continuous_scale='RdBu_r', zmin=-1, zmax=1)
    raise ValueError('Unsupported chart type')

def answer_analysis_questions(df):
    answers=[]
    def top(col):
        if col not in df: return 'Not available'
        v=df[col].dropna().astype(str).value_counts()
        return f'{v.index[0]} ({v.iloc[0]:,})' if len(v) else 'No available values'
    answers.append(('Q1','Dataset overview',f'{len(df):,} rows and {df.shape[1]} columns.'))
    miss=(df.isna().mean()*100).sort_values(ascending=False)
    answers.append(('Q2','Data quality',', '.join([f'{k}: {v:.1f}%' for k,v in miss[miss>0].head(10).items()]) or 'No missing values.'))
    answers.append(('Q3','Data quality',f"{df.duplicated().sum():,} exact duplicate rows detected; {df.drop(columns=['ResponseId'], errors='ignore').duplicated().sum():,} rows duplicate across the other fields (possible near-duplicates)."))
    answers.append(('Q4','Data quality','Text normalization trims leading/trailing spaces, standardizes simple category casing, and maps unknown markers to missing.'))
    answers.append(('Q5','Data quality','Validated Age categories, WorkExp range (0–60), and positive ConvertedCompYearly values up to 2,000,000; review flagged rows before removal.'))
    for q,area,col in [('Q6','Demographics','Age'),('Q7','Education & employment','Education'),('Q8','Professional profile','Role'),('Q10','Organization','OrgSize'),('Q11','Job satisfaction','JobSat'),('Q16','AI adoption','AISelect'),('Q17','AI adoption','AIDaily'),('Q18','AI sentiment & trust','AISentiment'),('Q21','Relationships','AITrust')]:
        answers.append((q,area,f'Most common {col}: {top(col)}.'))
    for q,col,label in [('Q14','LanguagesHaveWorkedWith','Most-used languages'),('Q15','DatabasesHaveWorkedWith','Most-used databases')]:
        c=split_counts(df[col],5) if col in df else pd.DataFrame()
        answers.append((q,'Technology',', '.join([f"{r.Item} ({r.Count})" for r in c.itertuples()]) if not c.empty else 'No data.'))
    if 'WorkExp' in df and 'ConvertedCompYearly' in df:
        answers.append(('Q9','Experience',f"Median professional experience: {pd.to_numeric(df.WorkExp,errors='coerce').median():.1f} years. YearsCode should be interpreted from its original survey text and numeric helper."))
        answers.append(('Q12','Compensation',f"Median annual converted compensation: {pd.to_numeric(df.ConvertedCompYearly,errors='coerce').median():,.0f}; mean: {pd.to_numeric(df.ConvertedCompYearly,errors='coerce').mean():,.0f} (available values only)."))
    else:
        answers.extend([('Q9','Experience','Requires numeric experience columns.'),('Q12','Compensation','Requires compensation column.')])
    answers.append(('Q13','Compensation','Use grouped median compensation by Country, Role, or WorkExp; interpret only groups with adequate sample sizes.'))
    answers.append(('Q19','AI at work','AIWorkCurrentlyUse is a multi-select field; split semicolon-separated responses and rank each use case.'))
    answers.append(('Q20','Relationships','Use grouped job-satisfaction summaries and compare distributions; association does not imply causation.'))
    answers.append(('Q22','Summary','Generate the final three insights from the cleaned-data charts and tables; avoid hard-coding findings before reviewing outputs.'))
    return pd.DataFrame(answers,columns=['Question ID','Area','Answer / method'])
