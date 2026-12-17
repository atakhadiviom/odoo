{
    'name': 'Auto Backup',
    'version': '20.0.1.1.0',
    'summary': 'Schedule automatic Odoo database backups to a server folder',
    'description': """
Auto Backup
===========

Schedule automatic backups of your Odoo database and save them to a folder on
your server, in Odoo ZIP format or as a PostgreSQL custom dump.

Features
--------
* Auto Backup menu under Settings to create one or more backup configurations
* Each configuration has a name, a backup directory and a format: Zip or Dump
* Zip uses Odoo's built-in database dump, the same format as Odoo's standard
  backup export
* Dump runs pg_dump in custom format (database only, no filestore)
* Backup directories must stay inside the folder set in the system parameter
  auto_backup.base_dir (default /var/lib/odoo/backups)
* Files are written as <database>_<YYYYMMDD_HHMMSS>.<zip|dump>

Setup
-----
1. Open Settings > Technical > Auto Backup (turn on developer mode if the
   Technical menu is not shown) and create a backup configuration.
2. Open Settings > Technical > Scheduled Actions, select "Automatic Database
   Backup" and enable it. The scheduled action is created inactive, so nothing
   runs automatically until you enable it.
3. Make sure the Odoo process can write to the backup directory.

Notes
-----
* Old backups are not deleted automatically; plan your own cleanup or archive.
* For Dump format, pg_dump must be installed and able to connect to the
  database using the Odoo process environment. In Docker setups where Odoo and
  PostgreSQL are separate containers, set PGHOST, PGUSER and PGPASSWORD for the
  Odoo service; if pg_dump cannot connect, no dump file is written.
* Requires Odoo 20.0.
""",
    'author': 'atakhadivi.com',
    'category': 'Administration',
    'website': 'https://atakhadivi.com/',
    'depends': ['base'],
    'data': [
        'security/ir.access.csv',
        'data/config_data.xml',
        'data/cron_data.xml',
        'views/backup_config_views.xml',
    ],
    'images': [
        'static/description/auto_backup_overview.png',
        'static/description/backup_configurations.png',
        'static/description/backup_form.png',
        'static/description/scheduled_action.png',
    ],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'price': 0,
    'currency': 'USD',
}
