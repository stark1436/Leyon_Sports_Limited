"""Word (.docx) export using python-docx."""
from io import BytesIO
from django.http import HttpResponse
from django.utils import timezone


def export(headers, rows, filename, title='Report'):
    try:
        from docx import Document
        from docx.shared import Pt, RGBColor, Inches, Cm
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.oxml.ns import qn
        from docx.oxml import OxmlElement
    except ImportError:
        return HttpResponse(
            'python-docx not installed. Run: pip install python-docx',
            content_type='text/plain', status=500)

    doc = Document()

    # Brand heading
    h = doc.add_paragraph()
    run = h.add_run('LEYON SPORTS LIMITED')
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = RGBColor(0xE1, 0x18, 0x22)

    tag = doc.add_paragraph()
    tag_run = tag.add_run('PLAY HARD. WE HANDLE THE REST.')
    tag_run.italic = True
    tag_run.font.size = Pt(9)
    tag_run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    # Title
    title_p = doc.add_heading(f'{title} Export', 1)

    # Subtitle
    sub = doc.add_paragraph()
    sub_run = sub.add_run(
        f'Generated: {timezone.now().strftime("%d %b %Y %H:%M")}  '
        f'·  Total Records: {len(rows)}')
    sub_run.font.size = Pt(9)
    sub_run.font.color.rgb = RGBColor(0x6B, 0x72, 0x80)

    doc.add_paragraph()  # spacer

    # Table
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Light Grid Accent 1'

    # Headers
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ''
        p = hdr_cells[i].paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(10)

    # Data
    for r_idx, row in enumerate(rows, start=1):
        cells = table.rows[r_idx].cells
        for c_idx, val in enumerate(row):
            cells[c_idx].text = str(val)
            for p in cells[c_idx].paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)

    # Footer
    doc.add_paragraph()
    footer = doc.add_paragraph()
    f_run = footer.add_run('© Leyon Sports Limited · leyonsports.in')
    f_run.font.size = Pt(8)
    f_run.italic = True

    buf = BytesIO()
    doc.save(buf)
    buf.seek(0)

    resp = HttpResponse(buf.read(),
        content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    resp['Content-Disposition'] = f'attachment; filename="{filename}.docx"'
    return resp
