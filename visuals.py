from io import BytesIO

import pandas as pd
import plotly.express as px
from reportlab.pdfgen.canvas import Canvas


def chart(frame, kind, x, y):
    points = pd.DataFrame({"horizontal": frame[x], "vertical": frame[y]}).dropna()
    if points.empty:
        return None
    if kind == "Mean by group":
        points = points.groupby("horizontal", as_index=False, sort=False)["vertical"].mean()
        points = points.nlargest(20, "vertical")
        points["horizontal"] = points.horizontal.astype(str)
        fig = px.bar(points, x="horizontal", y="vertical")
        fig.update_xaxes(type="category")
        return fig.update_layout(xaxis_title=x, yaxis_title=f"Mean of {y}",
                                 title="Highest group averages · up to 20 groups")
    plot = px.line if kind == "Line" else px.scatter
    fig = plot(points.iloc[:5000], x="horizontal", y="vertical")
    return fig.update_layout(xaxis_title=x, yaxis_title=y,
                             title="First 5,000 complete pairs in file order")


def pdf_report(report, rows, repeats, missing, dedup):
    buffer = BytesIO()
    pdf = Canvas(buffer, pagesize=(595, 842))
    pdf.setTitle("DataLens | Column report")
    positions = [32, 192, 267, 340, 416, 506]
    for index, (name, row) in enumerate(report.iterrows()):
        if index % 30 == 0:
            if index:
                pdf.showPage()
            pdf.setFillColor("#09685f")
            pdf.setFont("Helvetica-Bold", 22)
            pdf.drawString(32, 788, "DataLens   /   Column report")
            pdf.setFont("Helvetica", 11)
            pdf.drawString(32, 757, f"{rows:,} rows    |    {len(report)} columns    |    {repeats:,} repeated copies")
            pdf.drawString(32, 735, f"Missing values: {missing}    |    Remove duplicates: {dedup}")
            pdf.setFont("Helvetica-Bold", 10)
            for pos, title in zip(positions, ["Column", "Type", "Missing", "Missing %", "Distinct", "IQR flags"]):
                pdf.drawString(pos, 700, title)
            pdf.setFont("Helvetica", 9)
            pdf.drawString(32, 53, "IQR flags count values outside the quartiles by more than 1.5 times the interquartile range.")
            pdf.drawRightString(560, 32, f"DataLens    /    {index // 30 + 1}")
            pdf.setFillColor("#192c40")
        cells = [name, row["Type"], row["Missing"], row["Missing %"], row["Distinct"], row["IQR flags"]]
        for pos, end, value in zip(positions, positions[1:] + [580], cells):
            label = "—" if pd.isna(value) else " ".join(str(value).split())[:90]
            while pdf.stringWidth(label, "Helvetica", 9) > end - pos - 12:
                label = label[:-1]
            pdf.drawString(pos, 676 - 20 * (index % 30), label)
    pdf.save()
    return buffer.getvalue()
