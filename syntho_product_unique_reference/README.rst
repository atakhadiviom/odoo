Product Unique Internal Reference
=================================

**Version:** 20.0.1.1.0 | **License:** LGPL-3 | **Author:** atakhadivi.com

Prevent two products from sharing the same Internal Reference (SKU).

Features
--------

- Enforces a unique Internal Reference (``default_code``) on product variants
- Also blocks duplicates inside the same save batch
- Empty references are allowed
- Raises a Validation Error naming the duplicated reference

Requirements
------------

Odoo 20.0 with the standard Products (``product``) module.
