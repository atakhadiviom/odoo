{
    'name': 'Product Brand',
    'version': '20.0.1.2.0',
    'summary': 'Organize products with brand records and logos',
    'description': """
Product Brand
=============

Organize your product catalog by brand. This module adds brand records with a
name, description and logo, and a Brand field on product forms.

Features
--------
* Create brand records with a brand name, description and logo image
* Assign a brand on the product form (General Information tab, after Product
  Category)
* Browse and manage brands from Sales > Products > Product Brands
* All internal users can read brands; Settings administrators create and edit
  them
* No external service or configuration

Example: in the demo catalog, Forma is assigned to the Ergonomic Office Chair,
Oakline to the Oak Study Desk and Lumen to the Brass Table Lamp.

Video tutorial: https://www.youtube.com/watch?v=zF2ONWiGilQ

Requirements: Odoo 20.0 with Sales (sale) and Products (product) installed.
""",
    'author': 'atakhadivi.com',
    'category': 'Sales/Sales',
    'website': 'https://atakhadivi.com/',
    'depends': ['product', 'sale'],
    'data': [
        'security/ir.access.csv',
        'views/product_brand_views.xml',
        'views/product_template_views.xml',
    ],
    'images': [
        'static/description/product_brand_overview.png',
        'static/description/brand_list.png',
        'static/description/brand_form.png',
        'static/description/product_brand_field.png',
    ],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'price': 0,
    'currency': 'USD',
}
