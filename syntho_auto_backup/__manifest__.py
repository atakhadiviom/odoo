{
    'name': 'Auto Backup',
    'version': '20.0.1.2.0',
    'summary': 'Schedule Odoo database backups to your server and Google Drive',
    'description': """
Auto Backup
===========

Schedule automatic backups of your Odoo database to a folder on your server
and optionally upload each finished backup to your Google Drive.

Features
--------
* Auto Backup configurations: name, backup directory, format (Zip or Dump)
  and Keep Backups
* Zip uses Odoo's built-in database dump (database and filestore); Dump runs
  pg_dump in custom format (database only)
* Back Up Now button on each configuration, with Last Backup, Last Backup File
  and Last Error fields
* Google Drive upload: connect one Google account with your own Google Cloud
  OAuth Client ID, Client Secret and redirect URI
* Upload to Google Drive runs after the local backup is written and stores
  the Drive link on the configuration
* Settings > Auto Backup tab: Run daily switch, Backup folder, Google Drive
  connection, Client ID, Client Secret and Redirect URI
* Keep Backups removes older copies of this database from the backup folder
  so only the newest N files stay (0 keeps every file)
* Backup directories must stay inside the folder set in the system parameter
  auto_backup.base_dir (default /var/lib/odoo/backups)
* Files are written as <database>_<YYYYMMDD_HHMMSS>.<zip|dump>

Setup
-----
1. Open Settings > Auto Backup and set the Backup folder. Switch on Run daily
   if you want scheduled backups; the Automatic Database Backup scheduled
   action is created inactive and this switch enables it.
2. For Google Drive: create a Google Cloud project, enable the Google Drive
   API, create an OAuth client (Web application) and add the Redirect URI
   shown on the Settings > Auto Backup tab. Paste the Client ID and Client
   Secret, save, then click Connect Google Drive.
3. Open Auto Backup > Backup Configurations and create a configuration:
   name, backup directory, format, Keep Backups, and tick Upload to Google
   Drive if you want a copy in Drive. Use Back Up Now to test it.

Video tutorial: https://www.youtube.com/watch?v=0F993hFrAJI

Notes
-----
* Google Drive uses the drive.file scope: the app only sees the files it
  creates. The refresh token is stored in a system parameter.
* While the OAuth app in Google Cloud is in Testing mode, Google expires the
  refresh token after 7 days and uploads stop until you reconnect. Publish
  the OAuth app or reconnect when needed.
* For Dump format, pg_dump must be installed and able to connect to the
  database using the Odoo process environment. In Docker setups where Odoo
  and PostgreSQL are separate containers, set PGHOST, PGUSER and PGPASSWORD
  for the Odoo service; if pg_dump cannot connect, no dump file is written.
* Requires Odoo 20.0.
""",
    'author': 'atakhadivi.com',
    'category': 'Administration',
    'website': 'https://atakhadivi.com/',
    'depends': ['base', 'base_setup'],
    'data': [
        'security/ir.access.csv',
        'data/config_data.xml',
        'data/cron_data.xml',
        'views/backup_config_views.xml',
        'views/res_config_settings_views.xml',
    ],
    'images': [
        'static/description/auto_backup_overview.png',
        'static/description/auto_backup_settings.png',
        'static/description/backup_configurations.png',
        'static/description/backup_form.png',
    ],
    'pre_init_hook': 'pre_init_hook',
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'price': 0,
    'currency': 'USD',
}
