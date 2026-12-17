-- Forget the connected Google account on neutralized staging copies:
-- delete the stored OAuth credentials so the copy cannot upload backups
-- to the real Google Drive account.
DELETE FROM ir_config_parameter
    WHERE key IN (
        'auto_backup.google_refresh_token',
        'auto_backup.google_client_secret',
        'auto_backup.google_account'
    );
