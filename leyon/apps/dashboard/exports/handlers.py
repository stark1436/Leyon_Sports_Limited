"""
Export handlers - CSV, Excel, PDF, Word.
Graceful fallback when optional libs not installed.
"""
import csv
import io
from datetime import datetime
from django.http import HttpResponse


def export_data(rows, filename_prefix, format='csv'):
    """Universal export dispatcher."""
    if not rows:
        rows = [{'Note': 'No data to export'}]
    timestamp = datetime.now().strftime('%Y-%m-%d')
    filename = f'{filename_prefix}_{timestamp}'

    if format == 'csv':
        return _csv(rows, filename)
    elif format == 'xlsx':
        return _excel(rows, filename)
    elif format == 'pdf':
        return _pdf(rows, filename)
    elif format == 'docx':
        return _word(rows, filename)
    return _csv(rows, filename)


def _csv(rows, filename):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}.csv"'
    writer = csv.DictWriter(response, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    for r in rows:
        writer.writerow(r)
    return response


def _excel(rows, filename):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        wb = Workbook()
        ws = wb.active
        ws.title = 'Data'

        # Header row
        headers = list(rows[0].keys())
        header_fill = PatternFill(start_color='0D0D0D', end_color='0D0D0D', fill_type='solid')
        header_font = Font(name='Calibri', size=11, bold=True, color='FFFFFF')
        red_fill = PatternFill(start_color='E11822', end_color='E11822', fill_type='solid')

        # Brand row (row 1)
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
        cell = ws.cell(row=1, column=1, value='LEYON SPORTS LIMITED — PLAY HARD. WE HANDLE THE REST.')
        cell.font = Font(name='Calibri', size=14, bold=True, color='FFFFFF')
        cell.fill = red_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 28

        # Subheader (row 2)
        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(headers))
        cell = ws.cell(row=2, column=1, value=f'{filename} — Generated {datetime.now().strftime("%d %b %Y, %I:%M %p")}')
        cell.font = Font(name='Calibri', size=9, italic=True, color='6B7280')
        cell.alignment = Alignment(horizontal='center')

        # Column headers (row 3)
        for col, h in enumerate(headers, 1):
            c = ws.cell(row=3, column=col, value=h)
            c.font = header_font
            c.fill = header_fill
            c.alignment = Alignment(horizontal='left', vertical='center')

        # Data rows
        for ri, row in enumerate(rows, 4):
            for ci, h in enumerate(headers, 1):
                ws.cell(row=ri, column=ci, value=row.get(h, ''))

        # Auto-width
        for col in ws.columns:
            try:
                max_len = max(len(str(c.value or '')) for c in col)
                ws.column_dimensions[col[0].column_letter].width = min(max_len + 2, 40)
            except Exception:
                pass

        ws.freeze_panes = 'A4'

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="{filename}.xlsx"'
        wb.save(response)
        return response
    except ImportError:
        # Fallback: return CSV with notice
        response = _csv(rows, filename)
        return response


def _pdf(rows, filename):
    try:
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.colors import HexColor, white, black
        from reportlab.lib.units import mm
        from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                         Paragraph, Spacer, PageBreak)
        from reportlab.lib.styles import ParagraphStyle

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=landscape(A4),
            topMargin=20*mm, bottomMargin=15*mm,
            leftMargin=10*mm, rightMargin=10*mm)
        elements = []

        # Title
        title_style = ParagraphStyle('t', fontName='Helvetica-Bold', fontSize=18,
            textColor=HexColor('#E11822'), spaceAfter=4)
        sub_style = ParagraphStyle('s', fontName='Helvetica', fontSize=9,
            textColor=HexColor('#6B7280'), spaceAfter=14)
        elements.append(Paragraph('LEYON SPORTS LIMITED', title_style))
        elements.append(Paragraph(
            f'{filename} — Generated {datetime.now().strftime("%d %b %Y, %I:%M %p")}',
            sub_style))

        # Table
        headers = list(rows[0].keys())
        data = [headers]
        for r in rows:
            data.append([str(r.get(h, ''))[:60] for h in headers])

        col_count = len(headers)
        page_width = landscape(A4)[0] - 20*mm
        col_width = page_width / col_count

        tbl = Table(data, colWidths=[col_width] * col_count, repeatRows=1)
        tbl.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), HexColor('#0D0D0D')),
            ('TEXTCOLOR', (0,0), (-1,0), white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 9),
            ('FONTSIZE', (0,1), (-1,-1), 8),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('LEFTPADDING', (0,0), (-1,-1), 4),
            ('RIGHTPADDING', (0,0), (-1,-1), 4),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LINEBELOW', (0,0), (-1,0), 2, HexColor('#E11822')),
            ('GRID', (0,1), (-1,-1), 0.3, HexColor('#E5E7EB')),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [white, HexColor('#F9FAFB')]),
        ]))
        elements.append(tbl)

        # Footer
        elements.append(Spacer(1, 10*mm))
        footer = ParagraphStyle('f', fontName='Helvetica', fontSize=7,
            textColor=HexColor('#9CA3AF'), alignment=1)
        elements.append(Paragraph(
            f'© 2025 Leyon Sports Limited · {len(rows)} records · '
            f'PLAY HARD. WE HANDLE THE REST.', footer))

        doc.build(elements)
        pdf_bytes = buf.getvalue()
        buf.close()

        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}.pdf"'
        return response
    except ImportError:
        return _csv(rows, filename)


def _word(rows, filename):
    try:
        from docx import Document
        from docx.shared import RGBColor, Pt, Inches
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        doc = Document()

        # Title
        title = doc.add_heading('LEYON SPORTS LIMITED', level=0)
        for run in title.runs:
            run.font.color.rgb = RGBColor(0xE1, 0x18, 0x22)

        doc.add_paragraph(f'{filename}').italic = True
        doc.add_paragraph(f'Generated: {datetime.now().strftime("%d %b %Y, %I:%M %p")}').italic = True

        # Table
        headers = list(rows[0].keys())
        table = doc.add_table(rows=1, cols=len(headers))
        table.style = 'Light Grid Accent 1'

        hdr_cells = table.rows[0].cells
        for i, h in enumerate(headers):
            hdr_cells[i].text = h
            for paragraph in hdr_cells[i].paragraphs:
                for run in paragraph.runs:
                    run.bold = True

        for r in rows:
            row_cells = table.add_row().cells
            for i, h in enumerate(headers):
                row_cells[i].text = str(r.get(h, ''))

        # Footer
        doc.add_paragraph()
        footer = doc.add_paragraph('© 2025 Leyon Sports Limited · PLAY HARD. WE HANDLE THE REST.')
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER

        buf = io.BytesIO()
        doc.save(buf)
        response = HttpResponse(buf.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        response['Content-Disposition'] = f'attachment; filename="{filename}.docx"'
        return response
    except ImportError:
        return _csv(rows, filename)
