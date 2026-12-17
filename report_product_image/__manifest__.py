{
    'name': 'Product Images on Reports',
    'version': '20.0.1.2.0',
    'summary': 'Show product images on quotations, invoices, and purchase orders',
    'description': """
Product Images on Reports
=========================

Show product thumbnail images on the PDF documents you send to customers and
vendors: quotations and sales orders, customer invoices, and purchase orders.

Features
--------
* Adds an Image column to Quotation / Sale Order PDF reports
* Adds an Image column to Customer Invoice PDF reports
* Adds an Image column to Purchase Order PDF reports
* Prints the image stored on the product; products without an image print
  with an empty image cell
* Pure QWeb template inheritance: no new models, menus or configuration

Video tutorial: https://www.youtube.com/watch?v=evzteG738Xk

Requirements: Odoo 20.0 with Sales (sale), Invoicing (account) and Purchase
(purchase) installed. Product images are taken from the product form.
""",
    'author': 'atakhadivi.com',
    'website': 'https://atakhadivi.com/',
    'category': 'Sales/Sales',
    'depends': ['sale', 'account', 'purchase'],
    'data': [
        'views/sale_report_inherit.xml',
        'views/account_report_inherit.xml',
        'views/purchase_order_inherit.xml',
    ],
    'assets': {
        'web.report_assets_common': [
        'report_product_image/static/src/css/report_product_image.css',
    ],
    },
    'images': [
        'static/description/product_images_overview.png',
        'static/description/quotation_pdf.png',
        'static/description/invoice_pdf.png',
        'static/description/purchase_order_pdf.png',
    ],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'price': 0,
    'currency': 'USD',
}
