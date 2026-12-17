# Thawani Payment

**Version:** 20.0.1.4.0 | **License:** LGPL-3 | **Author:** atakhadivi.com

Accept Thawani Pay payments on your Odoo eCommerce website. The provider
creates a Thawani checkout session, redirects the customer to Thawani Pay,
and verifies the checkout session with Thawani before confirming the Odoo
payment transaction.

## Features

- Adds Thawani as a payment provider in Odoo
- Hosted checkout on Thawani Pay: `checkout.thawani.om` in live mode,
  `uatcheckout.thawani.om` in test mode
- Creates a checkout session with the transaction reference and the amount
  converted to OMR (minor units)
- Includes the Card payment method for the provider
- Verifies the checkout session before marking the transaction as done,
  canceled or failed

## Data sent to Thawani

The checkout session request includes the transaction reference, order amount
(converted to OMR), customer name and the related sale order reference when
available.

## Video tutorial

https://www.youtube.com/watch?v=GZRBU5Vjx4U

## Requirements

- Odoo 20.0 with Invoicing (`account`), Payment (`payment`) and eCommerce
  (`website_sale`) installed
- A Thawani merchant account with a Secret Key and a Publishable Key
- OMR active as a currency

## Notes

- The provider is installed unpublished in test mode. Enter your Secret Key
  and Publishable Key on the provider form, publish it and enable Live mode
  when you are ready to accept payments.
- The cards accepted are those enabled on your Thawani merchant account.
- Live payments were not tested with real merchant credentials in the demo
  environment; test your checkout with your own Thawani test keys before
  going live.
