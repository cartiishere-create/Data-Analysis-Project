
from io import BytesIO
from reportlab.pdfgen import canvas


def make_pdf_report(df, missing, duplicates):
    output = BytesIO()

    pdf = canvas.Canvas(output)
    pdf.setTitle("Data Quality Report")

    pdf.drawString(50, 800, "Data Quality Report")
    pdf.drawString(50, 770, f"Total Rows: {len(df)}")
    pdf.drawString(50, 745, f"Total Columns: {len(df.columns)}")
    pdf.drawString(50, 720, f"Exact Duplicates: {duplicates}")
    pdf.drawString(
        50, 695,
        f"Missing Cells: {int(df.isna().sum().sum())}"
    )

    pdf.save()
    return output.getvalue()
