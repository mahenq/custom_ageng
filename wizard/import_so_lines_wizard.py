import base64
import io
from odoo import models, fields, api
from odoo.exceptions import ValidationError

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
except ImportError:
    openpyxl = None


class ImportSOLinesWizard(models.TransientModel):
    _name = 'import.so.lines.wizard'
    _description = 'Wizard untuk Import SO Lines dari Excel'

    sale_order_id = fields.Many2one(
        'sale.order',
        string='Sales Order',
        required=True,
        readonly=True,
        default=lambda self: self.env.context.get('active_id')
    )
    
    file_data = fields.Binary(
        string='Upload File Excel',
        required=True,
        help='Upload file Excel dengan format: Product Code | Qty | Unit Price'
    )
    
    file_name = fields.Char(string='File Name')

    def action_import_lines(self):
        """Import SO Lines dari Excel"""
        self.ensure_one()
        
        if not openpyxl:
            raise ValidationError('Library openpyxl tidak terinstall. Install dengan: pip install openpyxl')
        
        if not self.file_data:
            raise ValidationError('File Excel harus diupload!')
        
        try:
            # Decode base64 file
            file_content = base64.b64decode(self.file_data)
            workbook = openpyxl.load_workbook(io.BytesIO(file_content))
            sheet = workbook.active
            
            success_count = 0
            error_lines = []
            
            for row_num, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
                if not any(row):  # Skip empty rows
                    continue
                
                try:
                    product_code = str(row[0]).strip() if row[0] else ''
                    qty = float(row[1]) if row[1] else 0
                    unit_price = float(row[2]) if row[2] else 0
                    
                    if not product_code:
                        error_lines.append(f'Baris {row_num}: Product Code kosong')
                        continue
                    
                    if qty <= 0:
                        error_lines.append(f'Baris {row_num}: Quantity harus lebih dari 0')
                        continue
                    
                    # Cari product
                    product = self.env['product.product'].search([
                        ('default_code', '=', product_code)
                    ], limit=1)
                    
                    if not product:
                        error_lines.append(f'Baris {row_num}: Product "{product_code}" tidak ditemukan')
                        continue
                    
                    # Create SO Line
                    self.env['sale.order.line'].create({
                        'order_id': self.sale_order_id.id,
                        'product_id': product.id,
                        'name': product.name,
                        'product_uom_qty': qty,
                        'product_uom': product.uom_id.id,
                        'price_unit': unit_price if unit_price > 0 else product.list_price,
                    })
                    success_count += 1
                    
                except Exception as e:
                    error_lines.append(f'Baris {row_num}: {str(e)}')
            
            # Prepare message
            message = f'✓ Import berhasil: {success_count} lines ditambahkan'
            
            if error_lines:
                message += f'\n\n⚠ Error pada {len(error_lines)} baris:\n' + '\n'.join(error_lines[:10])
                if len(error_lines) > 10:
                    message += f'\n... dan {len(error_lines) - 10} error lainnya'
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Import Selesai',
                    'message': message,
                    'type': 'success' if success_count > 0 else 'warning',
                    'sticky': True,
                }
            }
            
        except Exception as e:
            raise ValidationError(f'Error membaca file Excel: {str(e)}')

    def action_download_template(self):
        """Download template Excel untuk import"""
        self.ensure_one()
        
        if not openpyxl:
            raise ValidationError('Library openpyxl tidak terinstall.')
        
        # Create workbook
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.title = 'SO Lines Template'
        
        # Header style
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        header_alignment = Alignment(horizontal="center", vertical="center")
        
        # Headers
        headers = ['Product Code', 'Quantity', 'Unit Price']
        for col_num, header in enumerate(headers, start=1):
            cell = sheet.cell(row=1, column=col_num)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_alignment
        
        # Set column widths
        sheet.column_dimensions['A'].width = 20
        sheet.column_dimensions['B'].width = 15
        sheet.column_dimensions['C'].width = 15
        
        # Example data
        example_data = [
            ['PROD001', 10, 50000],
            ['PROD002', 5, 75000],
            ['PROD003', 20, 100000],
        ]
        
        for row_num, data in enumerate(example_data, start=2):
            for col_num, value in enumerate(data, start=1):
                cell = sheet.cell(row=row_num, column=col_num)
                cell.value = value
                if col_num in [2, 3]:  # Quantity and Price columns
                    cell.number_format = '#,##0.00'
        
        # Save to BytesIO
        output = io.BytesIO()
        workbook.save(output)
        output.seek(0)
        
        # Return download action
        return {
            'type': 'ir.actions.act_url',
            'url': f'data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{base64.b64encode(output.read()).decode()}',
            'target': 'self',
        }