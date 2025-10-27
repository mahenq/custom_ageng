# models/sale_order.py
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class SaleOrder(models.Model):
    _inherit = 'sale.order'
    
    request_vendor_id = fields.Many2one(
        'res.partner',
        string='Request Vendor',
        domain="[('supplier_rank', '>', 0)]"
    )
    contract_number = fields.Char(string='No Kontrak')  
    with_po = fields.Boolean(string='With PO', default=False)
    purchase_order_ids = fields.One2many(
        'purchase.order',
        'sale_order_id',
        string='Purchase Orders',
        readonly=True
    )
    
    def action_create_po(self):
        """Create Purchase Order from Sales Order"""
        self.ensure_one()
        
        if not self.request_vendor_id:
            raise ValidationError(_('Please select Request Vendor first!'))
        
        if not self.order_line:
            raise ValidationError(_('Please add order lines first!'))
        
        po_vals = {
            'partner_id': self.request_vendor_id.id,
            'partner_ref': self.name,
            'origin': self.name,
            'sale_order_id': self.id,
            'order_line': []
        }
        
        for line in self.order_line:
            if line.product_id and line.product_id.type in ['product', 'consu']:
                po_line_vals = {
                    'product_id': line.product_id.id,
                    'name': line.name,
                    'product_qty': line.product_uom_qty,
                    'product_uom': line.product_uom.id,
                    'price_unit': line.price_unit,
                    'date_planned': fields.Datetime.now(),
                }
                po_vals['order_line'].append((0, 0, po_line_vals))
        
        if not po_vals['order_line']:
            raise ValidationError(_('No valid products to create PO!'))
        
        po = self.env['purchase.order'].create(po_vals)
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Success'),
                'message': _('Purchase Order %s created successfully!') % po.name,
                'type': 'success',
                'next': {
                    'type': 'ir.actions.act_window',
                    'res_model': 'purchase.order',
                    'res_id': po.id,
                    'views': [[False, 'form']],
                },
            }
        }
    
    def action_confirm(self):
        """Override confirm untuk validasi No Kontrak"""
        for order in self:
            if order.contract_number:   
                existing = self.search([
                    ('contract_number', '=', order.contract_number),   
                    ('id', '!=', order.id),
                    ('state', 'in', ['sale', 'done'])
                ], limit=1)
                
                if existing:
                    raise ValidationError(
                        _('No Kontrak "%s" sudah pernah diinputkan sebelumnya pada SO: %s!') 
                        % (order.contract_number, existing.name)
                    )
        
        return super(SaleOrder, self).action_confirm()