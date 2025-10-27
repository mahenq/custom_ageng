from odoo import http
from odoo.http import request
import io

try:
    import openpyxl
except ImportError:
    openpyxl = None


class CustomAgngController(http.Controller):

    @http.route('/custom_agng/download_template', type='http', auth='user')
    def download_template(self, **kwargs):
        """Generate and download Excel template for SO line import."""
        if openpyxl is None:
            return request.not_found()

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Template"
        ws.append(["Product Code", "Quantity", "Unit Price"])
        ws.append(["P0001", 1, 1000])
        ws.append(["P0002", 5, 500])

        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = max_len + 3

        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        data = buf.read()
        buf.close()

        headers = [
            ('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
            ('Content-Disposition', 'attachment; filename="so_import_template.xlsx"')
        ]
        return request.make_response(data, headers)
