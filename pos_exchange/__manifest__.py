{
    'name': 'POS Exchange',
    'version': '20.0.1.4.0',
    'summary': 'Exchange products in Point of Sale on one refund receipt',
    'description': """
POS Exchange
============

Let cashiers exchange a product in Point of Sale on one refund receipt instead
of completing a separate refund and a new sale. Start a refund from a paid
order, add the replacement product to the same receipt, and settle only the
net price difference.

Features
--------
* Adds replacement products to a POS refund receipt alongside the returned item
* Payment screen shows the net amount: pay the difference, refund the balance,
  or settle at $0 for an equal-value exchange
* Keeps the returned and replacement items together on one receipt
* Keeps line signs consistent on the exchange receipt: refunded lines are
  negative, replacement lines are positive, and they add up to the net total
* Uses the standard POS refund flow; no new menus or configuration
* Lightweight JavaScript patch on the POS order rule that blocks positive lines
  on refund orders

Example: a customer returns a $189 office chair and takes a $420 study desk.
The same refund receipt totals $231.00 and the customer pays $231.00.

Video tutorial: https://www.youtube.com/watch?v=mX4hvBlmzpM

Requirements: Odoo 20.0 with Point of Sale (point_of_sale).
    """,
    'category': 'Point of Sale',
    'author': 'atakhadivi.com',
    'website': 'https://atakhadivi.com/',
    'depends': ['point_of_sale'],
    'license': 'LGPL-3',
    'assets': {
        'point_of_sale._assets_pos': [
            'pos_exchange/static/src/js/patches/pos_order_patch.js',
        ],
    },
    'images': [
        'static/description/pos_exchange_overview.png',
        'static/description/exchange_order.png',
        'static/description/exchange_payment.png',
    ],
    'installable': True,
    'application': False,
    'price': 0,
    'currency': 'USD',
}
