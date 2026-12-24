# Stack Overflow Developer Survey 2026 — Data Analysis Platform

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run `python -m venv .venv` then activate it.
4. Run `pip install -r requirements.txt`.
5. Run `streamlit run app.py`.

The included workbook is loaded by default. You can also upload a CSV or Excel file from the sidebar. For Excel uploads, the app reads the `Student Dataset` sheet.

## Main features
- Dashboard and data-quality profile
- Data explorer and descriptive statistics
- Text normalization, duplicate removal, numeric validation and missing-value treatment
- IQR outlier detection
- Bar, histogram, pie, box, scatter, line and correlation heatmap visualizations
- Multi-select technology frequency analysis
- Label encoding, one-hot encoding, StandardScaler and MinMaxScaler
- CSV, Excel and PDF quality report downloads
- A view mapped to the 22 questions in the workbook

## Important data notes
The workbook contains 4 sheets: `Student Dataset`, `Data Dictionary`, `Analysis Questions`, and `Preprocessing Notes`. The application analyzes the `Student Dataset` sheet and uses the other sheets as project documentation/reference. Cleaning is performed on a working copy; the original workbook is not overwritten.

## Limitations to verify
- Multi-select survey fields are semicolon-separated; the technology frequency view splits these into individual responses.
- `YearsCode` includes survey-style text responses. The app retains the original field and adds a numeric helper during cleaning; inspect the mapping before using it in statistical claims.
- Correlation is calculated only for numeric columns and does not establish causation.
- The PDF report is a quality snapshot, not a full narrative report of every analysis question.
- Test all pages and exports on the team's machine before submission.
