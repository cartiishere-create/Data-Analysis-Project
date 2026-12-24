import streamlit as st
import pandas as pd
import plotly.express as px
from src.data_management import load_dataset, quality_report, clean_dataset, impute_missing, detect_outliers_iqr
from src.analysis_visualization import split_counts, numeric_summary, correlation_data, make_chart, answer_analysis_questions, LIST_COLUMNS
from src.preprocessing_export import encode_columns, scale_columns, to_csv_bytes, to_excel_bytes
from src.helpers import make_pdf_report

st.set_page_config(page_title='Developer Survey Analytics',page_icon='📊',layout='wide')
st.title('📊 Stack Overflow Developer Survey 2026')
st.caption('Interactive data cleaning, exploratory analysis, visualization and preprocessing platform')
with st.sidebar:
    st.header('Dataset')
    uploaded=st.file_uploader('Upload CSV or Excel',type=['csv','xlsx','xls'])
    st.caption('The project dataset is loaded automatically when no file is uploaded.')
try:
    raw=load_dataset(uploaded)
except Exception as e:
    st.error(f'Could not load dataset: {e}'); st.stop()
missing,duplicates,near_duplicates=quality_report(raw)
cleaned=clean_dataset(raw)
page=st.sidebar.radio('Navigate',['Dashboard','Data Explorer','Data Cleaning','EDA & Visualization','Preprocessing & Export','Analysis Questions'])
if page=='Dashboard':
    st.subheader('Dataset overview')
    a,b,c,d=st.columns(4); a.metric('Rows',f'{len(raw):,}'); b.metric('Columns',raw.shape[1]); c.metric('Exact duplicates',f'{duplicates:,}'); d.metric('Cells missing',f'{int(raw.isna().sum().sum()):,}')
    st.metric('Near-duplicate rows (excluding ResponseId)', f'{near_duplicates:,}')
    st.subheader('Missing values overview')
    st.dataframe(missing,use_container_width=True,hide_index=True)
    st.plotly_chart(px.bar(missing.head(15),x='Column',y='Missing %',title='Top 15 columns by missing percentage'),use_container_width=True)
    st.subheader('Dataset preview'); st.dataframe(raw.head(20),use_container_width=True)
elif page=='Data Explorer':
    st.subheader('Explore the dataset')
    col=st.selectbox('Choose a column',raw.columns)
    st.write('Data type:',str(raw[col].dtype),'| Unique values:',raw[col].nunique(dropna=True),'| Missing:',int(raw[col].isna().sum()))
    st.dataframe(raw[col].value_counts(dropna=False).head(50).rename('Count').reset_index(),use_container_width=True)
    st.subheader('Descriptive statistics'); st.dataframe(numeric_summary(raw),use_container_width=True)
elif page=='Data Cleaning':
    st.subheader('Data quality and cleaning')
    c1,c2,c3=st.columns(3); drop=c1.checkbox('Remove exact duplicates',True); norm=c2.checkbox('Normalize text and unknown markers',True); numeric=c3.checkbox('Validate numeric/anomalous values',True)
    result=clean_dataset(raw,drop,norm,numeric)
    st.write(f'Original rows: {len(raw):,} | After selected cleaning: {len(result):,}')
    st.dataframe(result.head(30),use_container_width=True)
    st.subheader('Missing value treatment')
    strategy=st.selectbox('Imputation strategy',['Keep missing','Median','Mean','Mode'])
    imputed=impute_missing(result,strategy)
    st.caption('Mean/Median are applied to numeric columns; Mode can also be applied to categorical columns. Keep missing is safest when missingness has meaning.')
    st.subheader('IQR outlier detection')
    numeric_cols=result.select_dtypes(include='number').columns.tolist()
    if numeric_cols:
        outcol=st.selectbox('Numeric column',numeric_cols); flags=detect_outliers_iqr(result[outcol]); st.metric('IQR flagged rows',int(flags.sum())); st.dataframe(result.loc[flags,[outcol]].head(100),use_container_width=True)
    st.download_button('Download cleaned CSV',to_csv_bytes(imputed),'cleaned_dataset.csv','text/csv')
    st.download_button('Download cleaned Excel',to_excel_bytes(imputed),'cleaned_dataset.xlsx')
elif page=='EDA & Visualization':
    st.subheader('Exploratory Data Analysis')
    chart=st.selectbox('Chart type',['Bar','Histogram','Pie','Box','Scatter','Line','Heatmap'])
    numeric_cols=cleaned.select_dtypes(include='number').columns.tolist(); categorical_cols=cleaned.select_dtypes(exclude='number').columns.tolist()
    if chart=='Heatmap':
        corr=correlation_data(cleaned)
        if corr.empty: st.info('No numeric columns available for correlation.')
        else:
            heat=px.imshow(corr,text_auto='.2f',aspect='auto',color_continuous_scale='RdBu_r',zmin=-1,zmax=1)
            st.plotly_chart(heat,use_container_width=True)
            st.download_button('Download heatmap (HTML)',heat.to_html(full_html=True,include_plotlyjs='cdn'),'correlation_heatmap.html','text/html')
    else:
        x=st.selectbox('X axis',categorical_cols+numeric_cols)
        y=None
        if chart in ['Scatter','Line','Box']:
            y=st.selectbox('Y axis',numeric_cols if numeric_cols else cleaned.columns.tolist())
        color=st.selectbox('Color grouping',['None']+categorical_cols)
        try:
            fig=make_chart(cleaned,chart,x,y,None if color=='None' else color)
            st.plotly_chart(fig,use_container_width=True)
            st.download_button('Download chart (HTML)',fig.to_html(full_html=True,include_plotlyjs='cdn'),f'{chart.lower()}_chart.html','text/html')
        except Exception as e: st.warning(f'Chart could not be generated for this selection: {e}')
    st.subheader('Multi-select technology analysis')
    tech=st.selectbox('Technology field',LIST_COLUMNS)
    if tech in raw:
        counts=split_counts(raw[tech],25); techfig=px.bar(counts,x='Count',y='Item',orientation='h',title=f'Top values: {tech}'); st.plotly_chart(techfig,use_container_width=True); st.download_button('Download technology chart (HTML)',techfig.to_html(full_html=True,include_plotlyjs='cdn'),'technology_frequency.html','text/html'); st.dataframe(counts,use_container_width=True)
    st.subheader('Correlation matrix'); st.dataframe(correlation_data(cleaned),use_container_width=True)
elif page=='Preprocessing & Export':
    st.subheader('Encoding and scaling')
    cats=cleaned.select_dtypes(exclude='number').columns.tolist(); nums=cleaned.select_dtypes(include='number').columns.tolist()
    chosen=st.multiselect('Categorical columns to encode',cats[:30]); enc=st.selectbox('Encoding method',['One-Hot Encoding','Label Encoding'])
    encoded=encode_columns(cleaned,chosen,enc) if chosen else cleaned.copy()
    scale=st.multiselect('Numeric columns to scale',encoded.select_dtypes(include='number').columns.tolist())
    scaler=st.selectbox('Scaling method',['StandardScaler','MinMaxScaler'])
    processed=scale_columns(encoded,scale,scaler) if scale else encoded
    st.write(f'Output shape: {processed.shape[0]:,} rows × {processed.shape[1]} columns')
    st.dataframe(processed.head(30),use_container_width=True)
    st.download_button('Download processed CSV',to_csv_bytes(processed),'preprocessed_dataset.csv','text/csv')
    st.download_button('Download processed Excel',to_excel_bytes(processed),'preprocessed_dataset.xlsx')
    st.download_button('Download PDF quality report',make_pdf_report(cleaned,quality_report(raw)[0],duplicates),'data_analysis_report.pdf','application/pdf')
elif page=='Analysis Questions':
    st.subheader('Answers and methods for the 22 questions in the workbook')
    st.info('Answers are calculated from the currently loaded data where possible. Some questions require interpreting grouped charts and should be finalized after reviewing the results.')
    st.dataframe(answer_analysis_questions(cleaned),use_container_width=True,hide_index=True)
    st.subheader('Country / role compensation comparison')
    if {'Country','ConvertedCompYearly'}.issubset(cleaned.columns):
        tmp=cleaned.copy(); tmp['ConvertedCompYearly']=pd.to_numeric(tmp['ConvertedCompYearly'],errors='coerce')
        group=tmp.groupby('Country')['ConvertedCompYearly'].agg(['count','median','mean']).query('count >= 10').sort_values('median',ascending=False).head(20).reset_index()
        st.dataframe(group,use_container_width=True)
    st.subheader('Job satisfaction by work experience')
    if {'WorkExp','JobSat'}.issubset(cleaned.columns):
        st.dataframe(cleaned.groupby('WorkExp')['JobSat'].agg(['count','mean','median']).reset_index().head(50),use_container_width=True)
