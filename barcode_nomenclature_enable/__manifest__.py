{
    'name': 'Barcode Nomenclature',
    'version': '20.0.1.3.0',
    'summary': 'Create, edit and manage barcode nomenclature rules from the Home Menu',
    'description': """
Barcode Nomenclature
====================

Manage the barcode rules Odoo uses to read product, weight, price and custom
barcodes, right from the Home Menu, without developer mode or technical
settings.

The module adds the Barcode Nomenclatures menu for Inventory Managers and
opens Odoo's standard nomenclature list, rule editor and rule form.

Features
--------
* Barcode Nomenclatures menu in the Home Menu for Inventory Managers
* Create, edit, reorder and delete nomenclatures and their rules from Odoo
* Works with standard EAN-13, weight (prefix 21), price (prefix 23), customer,
  cashier, location, package, lot and product barcode rules
* Add custom prefix rules for your own scales or in-store labels
* Works alongside the built-in GS1 nomenclature and other barcode modules

How it works
------------
1. Open Barcode Nomenclatures from the Home Menu.
2. Open a nomenclature such as Default Nomenclature, or create a new one.
3. Edit a rule or add a line with its name, sequence, type, encoding and
   barcode pattern.

Video tutorial: https://www.youtube.com/watch?v=FI35IMSv9bA

Requirements: Odoo 20.0 with Inventory (stock) and Barcodes installed; the
menu is shown to Inventory Managers.
""",
    'author': 'atakhadivi.com',
    'website': 'https://atakhadivi.com/',
    'category': 'Inventory',
    'depends': ['barcodes', 'stock'],
    'data': ['views/menu_views.xml'],
    'images': [
        'static/description/barcode_nomenclature_overview.png',
        'static/description/nomenclatures_list.png',
        'static/description/nomenclature_rules.png',
        'static/description/edit_weight_rule.png',
    ],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'price': 0,
    'currency': 'USD',
}
