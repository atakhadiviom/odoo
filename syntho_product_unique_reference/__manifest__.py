{
    'name': 'Unique Product Ref',
    'version': '20.0.1.2.0',
    'summary': 'Prevent duplicate product internal references',
    'description': """
Product Unique Internal Reference
=================================

Prevent two products from sharing the same Internal Reference (SKU), so
product references stay reliable for searching, reporting and integrations.

Features
--------
* Enforces a unique Internal Reference (default_code) on product variants
* Also blocks duplicates inside the same save batch
* Empty references are allowed: products without a SKU are not affected
* Raises a Validation Error naming the duplicated reference when saving a
  duplicate

How it works
------------
1. Each product keeps its own Internal Reference, for example CH-01.
2. Saving another product with the same reference raises a Validation Error.
3. Change the reference to a new unique value or leave it empty to save.

Video tutorial: https://www.youtube.com/watch?v=QIJ55u7QvMo

Requires Odoo 20.0 with the standard Products (product) module.
""",
    'author': 'atakhadivi.com',
    'category': 'Sales/Sales',
    'website': 'https://atakhadivi.com/',
    'depends': ['product'],
    'images': [
        'static/description/unique_reference_overview.png',
        'static/description/products_list.png',
        'static/description/duplicate_error.png',
    ],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'price': 0,
    'currency': 'USD',
}
