Auto Backup
===========

**Version:** 20.0.1.3.0 | **License:** LGPL-3 | **Author:** atakhadivi.com

Schedule automatic backups of your Odoo database to a folder on your server,
in Odoo ZIP format or as a PostgreSQL custom dump, and optionally upload each
finished backup to Google Drive.

Features
--------

- Auto Backup configurations under Auto Backup > Backup Configurations, with
  name, backup directory, format (Zip or Dump), Keep Backups and Google Drive
  upload
- Zip format uses Odoo's built-in database dump (database and filestore);
  Dump format runs ``pg_dump`` in custom format (database only)
- Back Up Now button with Last Backup, Last Backup File and Last Error fields
- Settings > Auto Backup tab: Run daily switch, Backup folder, Google Drive
  connection, Client ID, Client Secret and Redirect URI
- Google Drive upload using your own Google Cloud OAuth client; the Drive link
  is stored on the configuration
- Keep Backups removes older copies of this database from the backup folder
  (0 keeps every file)
- Backup directories are restricted to ``auto_backup.base_dir``
  (default ``/var/lib/odoo/backups``)
- Files are written as ``<database>_<YYYYMMDD_HHMMSS>.<zip|dump>``

Setup
-----

1. Open Settings > Auto Backup and set the Backup folder. Switch on Run daily
   if you want scheduled backups; the Automatic Database Backup scheduled
   action is created inactive and this switch enables it.
2. For Google Drive: create a Google Cloud project, enable the Google Drive
   API, create an OAuth client (Web application) and add the Redirect URI
   shown on the Settings > Auto Backup tab. Paste the Client ID and Client
   Secret, save, then click Connect Google Drive.
3. Open Auto Backup > Backup Configurations and create a configuration. Tick
   Upload to Google Drive if you want a copy in Drive, then use Back Up Now to
   test it. See ``OAUTH_SETUP.md`` for the Google Cloud steps.

Video tutorial
--------------

https://www.youtube.com/watch?v=0F993hFrAJI

Notes
-----

- Google Drive uses the ``drive.file`` scope: the app only sees the files it
  creates. The refresh token is stored in a system parameter.
- While the OAuth app in Google Cloud is in Testing mode, Google expires the
  refresh token after 7 days and uploads stop until you reconnect. Publish the
  OAuth app or reconnect when needed.
- For Dump format, ``pg_dump`` must be installed and able to connect to the
  database using the Odoo process environment. In Docker setups where Odoo
  and PostgreSQL are separate containers, set ``PGHOST``, ``PGUSER`` and
  ``PGPASSWORD`` for the Odoo service so ``pg_dump`` can connect.
- When the database is neutralized (for example a staging copy),
  ``data/neutralize.sql`` deletes the stored refresh token, client secret
  and connected account so the copy does not upload to the real Drive.

Requirements
------------

Odoo 20.0.
