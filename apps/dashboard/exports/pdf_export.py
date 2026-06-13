"""PDF export using ReportLab — Leyon branded."""
from io import BytesIO
from django.http import HttpResponse
from django.utils import timezone


def export(headers, rows, filename, title='Report'):
    try:
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.lib.colors import HexColor, white
        from reportlab.lib.enums import TA_LEFT, TA_CENTER
        from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                         Table, TableStyle, PageBreak)
        from reportlab.pdfgen import canvas
    except ImportError:
        return HttpResponse('reportlab not installed', status=500)

    RED = HexColor('#E11822')
    BLACK = HexColor('#0D0D0D')
    GRAY_50 = HexColor('#F9FAFB')
    GRAY_300 = HexColor('#D1D5DB')

    buf = BytesIO()
    use_landscape = len(headers) > 6
    pagesize = landscape(A4) if use_landscape else A4

    doc = SimpleDocTemplate(buf, pagesize=pagesize,
        leftMargin=15*mm, rightMargin=15*mm,
        topMargin=30*mm, bottomMargin=18*mm)

    def on_page(canv, doc):
        canv.saveState()
        w, h = pagesize
        # Top band
        canv.setFillColor(BLACK)
        canv.rect(0, h - 22*mm, w, 22*mm, fill=1, stroke=0)
        canv.setFillColor(RED)
        canv.rect(0, h - 23*mm, w, 1*mm, fill=1, stroke=0)
        # Brand
        canv.setFillColor(white)
        canv.setFont('Helvetica-Bold', 14)
        canv.drawString(15*mm, h - 13*mm, 'LEY')
        canv.setFillColor(RED)
        canv.drawString(15*mm + 22, h - 13*mm, 'ON')
        canv.setFillColor(white)
        canv.setFont('Helvetica', 8)
        canv.drawString(15*mm, h - 18*mm, 'SPORTS LIMITED')
        canv.drawRightString(w - 15*mm, h - 13*mm, title)
        canv.setFont('Helvetica', 7)
        canv.drawRightString(w - 15*mm, h - 18*mm,
            f'Generated: {timezone.now().strftime("%d %b %Y %H:%M")}')
        # Footer
        canv.setStrokeColor(GRAY_300)
        canv.line(15*mm, 14*mm, w - 15*mm, 14*mm)
        canv.setFillColor(HexColor('#6B7280'))
        canv.setFont('Helvetica', 8)
        canv.drawString(15*mm, 9*mm, '© Leyon Sports Limited')
        canv.drawCentredString(w / 2, 9*mm, f'Page {doc.page}')
        canv.setFillColor(RED)
        canv.setFont('Helvetica-Bold', 8)
        canv.drawRightString(w - 15*mm, 9*mm, 'PLAY HARD. WE HANDLE THE REST.')
        canv.restoreState()

    elements = []
    styles = getSampleStyleSheet()
    elements.append(Paragraph(f'<b>{title} Export</b>',
        ParagraphStyle('t', fontName='Helvetica-Bold', fontSize=18, textColor=BLACK)))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph(f'Total Records: {len(rows)}',
        ParagraphStyle('s', fontName='Helvetica', fontSize=10, textColor=HexColor('#6B7280'))))
    elements.append(Spacer(1, 10))

    # Table
    data = [headers] + [[str(c)[:40] for c in row] for row in rows]
    col_count = len(headers)
    page_width = (pagesize[0] - 30*mm)
    col_width = page_width / col_count
    table = Table(data, colWidths=[col_width] * col_count, repeatRows=1)
    style = [
        ('BACKGROUND', (0,0), (-1,0), BLACK),
        ('TEXTCOLOR', (0,0), (-1,0), white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 9),
        ('FONTSIZE', (0,1), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('GRID', (0,0), (-1,-1), 0.3, GRAY_300),
        ('LINEBELOW', (0,0), (-1,0), 1.5, RED),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(('BACKGROUND', (0,i), (-1,i), GRAY_50))
    table.setStyle(TableStyle(style))
    elements.append(table)

    doc.build(elements, onFirstPage=on_page, onLaterPages=on_page)
    buf.seek(0)

    resp = HttpResponse(buf.read(), content_type='application/pdf')
    resp['Content-Disposition'] = f'attachment; filename="{filename}.pdf"'
    return resp
