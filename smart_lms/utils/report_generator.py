from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def generate_report(data: dict, filename="progress_report.pdf"):
    c = canvas.Canvas(filename, pagesize=A4)
    c.drawString(50, 800, "Smart LMS - Progress Report")

    y = 760
    for key, value in data.items():
        c.drawString(50, y, f"{key}: {value}")
        y -= 30

    c.save()
