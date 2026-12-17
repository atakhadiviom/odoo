import datetime
import logging
import os
import re
import subprocess

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError

try:  # Odoo <= 19
    from odoo.service.db import dump_db as _legacy_dump_db
except ImportError:  # Odoo 20+
    _legacy_dump_db = None


def dump_db(db_name, stream, backup_format):
    """Call Odoo's database dump with the signature of both 19 and 20."""
    if _legacy_dump_db is not None:
        return _legacy_dump_db(db_name, stream, backup_format)
    from odoo.modules.db import dump
    return dump(db_name, stream, backup_format=backup_format)


_logger = logging.getLogger(__name__)


class BackupConfig(models.Model):
    _name = 'auto.backup.config'
    _description = 'Backup Configuration'

    name = fields.Char('Name', required=True)
    folder = fields.Char('Backup Directory', required=True)
    format = fields.Selection([
        ('zip', 'Zip'),
        ('dump', 'Dump')
    ], string='Format', default='zip')
    max_backups = fields.Integer(
        'Keep Backups', default=10,
        help='How many backup files to keep in the backup directory. '
             '0 keeps every file.')
    upload_drive = fields.Boolean('Upload to Google Drive')
    drive_folder = fields.Char(
        'Google Drive Folder', default='Odoo Backups',
        help='Folder in your Google Drive. Created if it does not exist.')
    drive_web_link = fields.Char(
        'Drive Link', readonly=True, copy=False,
        help='Link to the last backup uploaded to Google Drive.')
    last_backup = fields.Datetime('Last Backup', readonly=True, copy=False)
    last_backup_file = fields.Char('Last Backup File', readonly=True, copy=False)
    last_error = fields.Text(
        'Last Error', readonly=True, copy=False,
        help='Why the last scheduled run failed. Empty when the last run '
             'worked.')

    @api.constrains('folder')
    def _check_folder_path(self):
        for record in self:
            if not record.folder:
                continue

            base_dir = self.env['ir.config_parameter'].sudo().get_str(
                'auto_backup.base_dir', '/var/lib/odoo/backups')
            abs_base_dir = os.path.abspath(base_dir)
            abs_folder = os.path.abspath(record.folder)

            try:
                if os.path.commonpath([abs_base_dir, abs_folder]) != abs_base_dir:
                    raise ValidationError(
                        f"Backup directory must be within {abs_base_dir}")
            except ValueError:
                raise ValidationError(
                    f"Backup directory must be within {abs_base_dir}")

    def _backup_file_path(self, date_str=None):
        self.ensure_one()
        date_str = date_str or datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        db_name = self.env.cr.dbname
        filename = f"{db_name}_{date_str}.{self.format}"
        return os.path.abspath(os.path.join(self.folder, filename))

    def _run_backup(self):
        """Write one backup file for this config and return its path."""
        self.ensure_one()
        self._check_folder_path()
        os.makedirs(self.folder, exist_ok=True)
        filepath = self._backup_file_path()
        db_name = self.env.cr.dbname

        try:
            if self.format == 'dump':
                result = subprocess.run(
                    ['pg_dump', '--format=c', f'--file={filepath}', '--',
                     db_name],
                    capture_output=True, text=True)
                if result.returncode:
                    raise UserError(
                        'pg_dump failed: %s'
                        % (result.stderr.strip() or result.returncode))
            else:
                with open(filepath, 'wb') as stream:
                    dump_db(db_name, stream, 'zip')
        except Exception:
            # Do not leave a half-written file that looks like a backup.
            try:
                if os.path.exists(filepath) and os.path.getsize(filepath) == 0:
                    os.remove(filepath)
            except OSError:
                pass
            raise
        _logger.info('Backup of %s written to %s', db_name, filepath)
        return filepath

    def _backup_name_pattern(self):
        """Match only files this module writes for this database, so a
        database called `odoo` never touches the backups of `odoo_prod`."""
        self.ensure_one()
        db_name = re.escape(self.env.cr.dbname)
        fmt = re.escape(self.format or 'zip')
        return re.compile(rf'{db_name}_\d{{8}}_\d{{6}}\.{fmt}$')

    def _cleanup_old_backups(self):
        self.ensure_one()
        keep = self.max_backups or 0
        if keep <= 0:
            return 0
        pattern = self._backup_name_pattern()
        try:
            names = [name for name in os.listdir(self.folder)
                     if pattern.fullmatch(name)]
        except OSError:
            return 0
        names.sort(reverse=True)
        removed = 0
        for name in names[keep:]:
            try:
                os.remove(os.path.join(self.folder, name))
                removed += 1
            except OSError as exc:
                _logger.warning('Could not remove old backup %s: %s', name, exc)
        return removed

    def _upload_to_drive(self, filepath):
        self.ensure_one()
        drive = self.env['auto.backup.google.drive']
        data = drive.upload_file(
            filepath,
            os.path.basename(filepath),
            self.drive_folder or 'Odoo Backups')
        self.write({
            'drive_web_link': data.get('webViewLink') or False,
        })
        return data

    def _keep_last_error(self, message, clear_drive_link=False):
        """Record a failure outside the current transaction: the button raises,
        which rolls this transaction back, so a plain write would vanish."""
        self.ensure_one()
        vals = {'last_error': message}
        if clear_drive_link:
            # the old link points at an older file; do not show it as this run's
            vals['drive_web_link'] = False
        try:
            with self.env.registry.cursor() as cr:
                self.with_env(self.env(cr=cr)).write(vals)
        except Exception as exc:  # never hide the original failure
            _logger.warning('Could not record last_error: %s', exc)

    def action_backup_now(self):
        """Back up this configuration immediately, then upload if asked."""
        self.ensure_one()
        try:
            filepath = self._run_backup()
        except Exception as exc:
            _logger.error('Manual backup failed: %s', exc)
            self._keep_last_error(str(exc))
            raise UserError(f'The backup failed: {exc}') from exc

        message = 'Backup written to %s' % os.path.basename(filepath)
        if self.upload_drive:
            try:
                self._upload_to_drive(filepath)
            except UserError as exc:
                _logger.error('Drive upload failed: %s', exc)
                message = 'Upload to Google Drive failed: %s' % exc
                self._keep_last_error(message, clear_drive_link=True)
                raise
            except Exception as exc:
                _logger.error('Drive upload failed: %s', exc)
                message = 'Upload to Google Drive failed: %s' % exc
                self._keep_last_error(message, clear_drive_link=True)
                raise UserError(f'The upload to Google Drive failed: {exc}') from exc
            message = '%s and uploaded to Google Drive' % message

        removed = self._cleanup_old_backups()
        if removed:
            message += '. %s old file(s) removed' % removed
        self.write({
            'last_backup': fields.Datetime.now(),
            'last_backup_file': os.path.basename(filepath),
            'last_error': False,
        })
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Backup finished',
                'message': message,
                'type': 'success',
                'sticky': False,
                'next': {'type': 'ir.actions.client', 'tag': 'soft_reload'},
            },
        }

    def action_open_drive_link(self):
        self.ensure_one()
        if not self.drive_web_link:
            raise UserError('No backup has been uploaded to Google Drive yet.')
        return {
            'type': 'ir.actions.act_url',
            'url': self.drive_web_link,
            'target': 'new',
        }

    @api.model
    def schedule_backup(self):
        configs = self.search([])
        if not configs:
            return

        for config in configs:
            try:
                filepath = config._run_backup()
            except Exception as exc:
                _logger.error(
                    'Unexpected error during backup execution for config %s: %s',
                    config.name, exc)
                config.write({'last_error': str(exc)})
                continue

            error = False
            if config.upload_drive:
                try:
                    config._upload_to_drive(filepath)
                except Exception as exc:
                    _logger.error(
                        'Upload to Google Drive failed for config %s: %s',
                        config.name, exc)
                    error = ('Backup written, but the upload to Google Drive '
                             'failed: %s' % exc)

            config._cleanup_old_backups()
            config.write({
                'last_backup': fields.Datetime.now(),
                'last_backup_file': os.path.basename(filepath),
                'last_error': error,
            })
