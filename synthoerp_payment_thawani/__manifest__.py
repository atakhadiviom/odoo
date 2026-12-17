{
    'name': 'Thawani Payment',
    'category': 'Accounting/Payment Provider',
    'version': '20.0.1.4.0',
    'summary': 'Accept Thawani Pay checkout payments in Odoo',
    'description': """
Thawani Payment
===============

Accept Thawani Pay payments on your Odoo eCommerce website. The provider
creates a Thawani checkout session, redirects the customer to Thawani Pay,
and verifies the checkout session with Thawani before confirming the Odoo
payment transaction.

Features
--------
* Adds Thawani as a payment provider in Odoo (Invoicing > Configuration >
  Payment Providers)
* Hosted checkout: customers pay on Thawani Pay, not inside Odoo
* Creates a checkout session with the transaction reference and the amount
  converted to OMR (minor units)
* Includes the Card payment method for the provider
* Test mode uses https://uatcheckout.thawani.om; Live mode uses
  https://checkout.thawani.om
* Verifies the checkout session before marking the transaction as done,
  canceled or failed
* Runs on the standard payment module; no extra Python packages

Data sent to Thawani
--------------------
The checkout session request includes the transaction reference, order amount
(converted to OMR), customer name and the related sale order reference when
available.

Video tutorial: https://www.youtube.com/watch?v=GZRBU5Vjx4U

Requirements
------------
* Odoo 20.0 with Invoicing (account), Payment (payment) and eCommerce
  (website_sale) installed
* A Thawani merchant account with a Secret Key and a Publishable Key
* OMR active as a currency

Notes
-----
* The provider is installed unpublished in test mode. Enter your Secret Key
  and Publishable Key on the provider form, publish it and enable Live mode
  when you are ready to accept payments.
* The cards accepted are those enabled on your Thawani merchant account.
* Live payments were not tested with real merchant credentials in the demo
  environment; test your checkout with your own Thawani test keys before
  going live.
""",
    'author': 'atakhadivi.com',
    'depends': ['payment', 'website_sale'],
    'data': [
        'views/payment_thawani_templates.xml',
        'views/payment_views.xml',
        'data/payment_provider_data.xml',
    ],
    'images': [
        'static/description/thawani_payment_overview.png',
        'static/description/payment_providers.png',
        'static/description/thawani_credentials.png',
        'static/description/thawani_payment_methods.png',
    ],
    'application': True,
    'post_init_hook': 'post_init_hook',
    'uninstall_hook': 'uninstall_hook',
    'installable': True,
    'license': 'LGPL-3',
    'price': 0,
    'currency': 'USD',
    'website': 'https://atakhadivi.com/',
}
