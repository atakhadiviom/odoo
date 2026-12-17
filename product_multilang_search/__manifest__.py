{
    'name': 'Product Multilang Search',
    'version': '20.0.1.2.0',
    'summary': 'Search products by translated name on quotations, purchase orders and more',
    'description': """
Product Multi-Language Search
=============================

Find products on order lines and other product fields even when you type a
translated product name in a different language than the user interface.

For example, with the interface in English, typing the Arabic word for
"chair" on a quotation line still returns the chair products. The search
checks the active language first, then every other installed and active
language, removes duplicates and keeps current-language matches at the top.

Features
--------
* Extends product search (product.template and product.product) for every
  screen that searches products, including sales order lines and purchase
  order lines
* Matches translated product names from all installed and active languages
* Keeps matches in the current interface language first
* No configuration after install; uses standard Odoo translations

Example: a product is named "Ergonomic Office Chair" in English and has an
Arabic translation. With the interface in English, typing the Arabic word
for "chair" on a sales order line or a request for quotation finds it.

Video tutorial: https://www.youtube.com/watch?v=nqtd0oDfjdE

Requirements: Odoo 20.0 with the standard product module. Install the target
languages in Settings and add translated product names with the standard
Odoo translation button on the product name.
""",
    'author': 'atakhadivi.com',
    'category': 'Sales/Sales',
    'website': 'https://atakhadivi.com/',
    'depends': ['product'],
    'images': [
        'static/description/multilang_search_overview.png',
        'static/description/quotation_arabic_search.png',
        'static/description/purchase_arabic_search.png',
    ],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'price': 0,
    'currency': 'USD',
}
