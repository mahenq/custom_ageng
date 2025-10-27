{
    "name": "Custom_Agengg",
    "version": "1.0.0",
    "summary": "Integrasi Sales Order - Purchase Order dengan Import Excel & Template",
    "description": """
Fitur:
- Field tambahan di Sales Order: Request Vendor, No Kontrak, With PO.
- Tombol Create PO (membuat PO draft otomatis).
- Validasi unik No Kontrak saat konfirmasi SO.
- Import SO Lines dari file .xlsx.
- Download Template Excel langsung dari SO form.
    """,
    "author": "Agng",
    "category": "Sales",
    "license": "AGPL-3",
    "depends": ["base", "sale_management", "sale",  "purchase"],
    "data": [
        "security/ir.model.access.csv",
        "views/sale_order_views.xml",
        "views/import_so_lines_wizard.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "external_dependencies": {"python": ["openpyxl"]},
}
