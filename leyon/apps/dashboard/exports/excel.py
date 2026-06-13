"""Excel (.xlsx) export using openpyxl."""
from django.http import HttpResponse
from io import BytesIO


def export(headers, rows, filename, title='Report'):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    except ImportError:
        return HttpResponse(
            'openpyxl not installed. Run: pip install openpyxl',
            content_type='text/plain', status=500)

    wb = Workbook()
    ws = wb.active
    ws.title = title[:31]

    # Title row
    ws['A1'] = 'LEYON SPORTS LIMITED'
    ws['A1'].font = Font(name='Calibri', size=18, bold=True, color='E11822')
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))

    ws['A2'] = 'PLAY HARD. WE HANDLE THE REST.'
    ws['A2'].font = Font(name='Calibri', size=9, italic=True, color='666666')
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(headers))

    ws['A3'] = title
    ws['A3'].font = Font(name='Calibri', size=14, bold=True)
    ws.merge_cells(start_row=3, start_column=1, end_row=3, end_column=len(headers))

    # Headers
    header_fill = PatternFill(start_color='0D0D0D', end_color='0D0D0D', fill_type='solid')
    header_font = Font(name='Calibri', size=11, bold=True, color='FFFFFF')
    border = Border(
        left=Side(style='thin', color='CCCCCC'),
        right=Side(style='thin', color='CCCCCC'),
        top=Side(style='thin', color='CCCCCC'),
        bottom=Side(style='thin', color='CCCCCC'),
    )

    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=5, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='left', vertical='center')
        cell.border = border

    # Data
    for row_idx, row_data in enumerate(rows, start=6):
        for col_idx, value in enumerate(row_data, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.border = border
            if row_idx % 2 == 0:
                cell.fill = PatternFill(start_color='F9FAFB', end_color='F9FAFB', fill_type='solid')

    # Auto-size columns
    for col_idx in range(1, len(headers) + 1):
        col_letter = ws.cell(row=5, column=col_idx).column_letter
        max_len = max([len(str(headers[col_idx-1]))] +
                      [len(str(row[col_idx-1])) for row in rows[:50]])
        ws.column_dimensions[col_letter].width = min(max(max_len + 2, 12), 50)

    ws.row_dimensions[1].height = 28
    ws.row_dimensions[5].height = 22

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)

    resp = HttpResponse(
        buf.read(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    resp['Content-Disposition'] = f'attachment; filename="{filename}.xlsx"'
    return resp
