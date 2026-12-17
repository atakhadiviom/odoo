Auto Backup
===========

**Version:** 20.0.1.1.0 | **License:** LGPL-3 | **Author:** atakhadivi.com

Schedule automatic backups of your Odoo database to a folder on your server,
in Odoo ZIP format or as a PostgreSQL custom dump.

Features
--------

- Auto Backup configurations under Settings (name, backup directory, format)
- Zip format uses Odoo's built-in database dump
- Dump format runs ``pg_dump`` in custom format (database only)
- Backup directories are restricted to ``auto_backup.base_dir``
  (default ``/var/lib/odoo/backups``)
- Files are written as ``<database>_<YYYYMMDD_HHMMSS>.<zip|dump>``

Setup
-----

1. Open Settings > Technical > Auto Backup and create a configuration.
2. Open Settings > Technical > Scheduled Actions, select "Automatic Database
   Backup" and enable it. The scheduled action is created inactive.
3. Make sure the Odoo process can write to the backup folder. For Dump format,
   ``pg_dump`` must be installed and able to connect to the database.

Notes
-----

- Old backups are not deleted automatically.
- In Docker setups where Odoo and PostgreSQL are separate containers, set
  ``PGHOST``, ``PGUSER`` and ``PGPASSWORD`` for the Odoo service so
  ``pg_dump`` can connect.

Requirements
------------

Odoo 20.0.
