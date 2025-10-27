# models/purchase_order.py
from odoo import models, fields

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'
    
    sale_order_id = fields.Many2one(
        'sale.order',
        string='Sale Order',
        readonly=True,
        help='Sale Order yang membuat PO ini'
    )