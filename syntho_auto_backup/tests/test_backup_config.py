import os
import pathlib
import shutil
import tempfile
from unittest.mock import patch, mock_open

from odoo.tests.common import TransactionCase


class TestBackupConfig(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.config_model = cls.env['auto.backup.config']
        cls.env['ir.config_parameter'].sudo().set_str('auto_backup.base_dir', '/tmp')
        cls.config_model.search([]).unlink()  # Clear existing configs
        cls.config_model.create({
            'name': 'Test Zip',
            'folder': '/tmp/backup_zip',
            'format': 'zip'
        })
        cls.config_model.create({
            'name': 'Test Dump',
            'folder': '/tmp/backup_dump',
            'format': 'dump'
        })

    @patch('os.makedirs')
    @patch('subprocess.run')
    @patch('odoo.addons.syntho_auto_backup.models.backup_config.dump_db')
    @patch('builtins.open', new_callable=mock_open)
    def test_schedule_backup(self, mock_file, mock_dump_db, mock_run, mock_makedirs):
        mock_run.return_value.returncode = 0
        self.config_model.schedule_backup()

        # Verify makedirs was called for both formats
        self.assertEqual(mock_makedirs.call_count, 2)

        # Verify subprocess.run was called for 'dump' format
        self.assertTrue(mock_run.called)
        args, kwargs = mock_run.call_args
        self.assertEqual(args[0][0], 'pg_dump')
        self.assertTrue(kwargs.get('capture_output'))
        self.assertIn('--', args[0])
        file_arg = next(arg for arg in args[0] if arg.startswith('--file='))
        self.assertTrue(file_arg.startswith('--file=/'))

        # Verify Odoo's dump was called for 'zip' format
        self.assertTrue(mock_dump_db.called)
        self.assertEqual(mock_dump_db.call_args[0][2], 'zip')

        # Verify open was called for 'zip' format file writing
        self.assertTrue(mock_file.called)

    @patch('os.makedirs')
    @patch('odoo.addons.syntho_auto_backup.models.backup_config.dump_db',
           side_effect=Exception('Test Backup Error'))
    @patch('builtins.open', new_callable=mock_open)
    @patch('odoo.addons.syntho_auto_backup.models.backup_config._logger.error')
    def test_schedule_backup_zip_exception(self, mock_logger_error, mock_file,
                                           mock_dump_db, mock_makedirs):
        # We only want to test the zip backup exception, so clear dump configs
        self.config_model.search([('format', '=', 'dump')]).unlink()

        self.config_model.schedule_backup()

        # Verify open was called since it happens before the dump
        self.assertTrue(mock_file.called)

        # Verify that Odoo's dump was called and raised the exception
        self.assertTrue(mock_dump_db.called)

        # The cron keeps going and logs the failure with the config name
        self.assertTrue(mock_logger_error.called)
        message = mock_logger_error.call_args[0][0]
        self.assertIn('Unexpected error during backup execution', message)
        self.assertEqual(mock_logger_error.call_args[0][1], 'Test Zip')

    @patch('os.makedirs')
    @patch('odoo.addons.syntho_auto_backup.models.backup_config.dump_db')
    @patch('builtins.open', new_callable=mock_open)
    def test_backup_now_reports_success(self, mock_file, mock_dump_db,
                                        mock_makedirs):
        config = self.config_model.search([('format', '=', 'zip')], limit=1)
        action = config.action_backup_now()
        self.assertEqual(action['tag'], 'display_notification')
        self.assertTrue(config.last_backup)
        self.assertTrue(config.last_backup_file.startswith(
            self.env.cr.dbname))


class TestRetentionSafety(TransactionCase):
    """Cleanup must never touch another database's files."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.config_model = cls.env['auto.backup.config']
        cls.env['ir.config_parameter'].sudo().set_str('auto_backup.base_dir', '/tmp')
        cls.folder = tempfile.mkdtemp(prefix='ab_ret_', dir='/tmp')
        cls.db = cls.env.cr.dbname

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.folder, ignore_errors=True)
        super().tearDownClass()

    def test_cleanup_keeps_newest_and_leaves_other_databases(self):
        config = self.config_model.create({
            'name': 'Retention', 'folder': self.folder, 'format': 'zip',
            'max_backups': 2,
        })
        names = [
            f'{self.db}_20260101_010101.zip',
            f'{self.db}_20260102_010101.zip',
            f'{self.db}_20260103_010101.zip',
            f'{self.db}_20260104_010101.zip',
            f'{self.db}_prod_20260104_010101.zip',
            'other_db_20260104_010101.zip',
            f'{self.db}_20260104_010101.dump',
            'notes.zip',
        ]
        for name in names:
            pathlib.Path(self.folder, name).write_text('x')

        removed = config._cleanup_old_backups()

        self.assertEqual(removed, 2)
        left = sorted(os.listdir(self.folder))
        self.assertEqual(left, sorted([
            f'{self.db}_20260103_010101.zip',
            f'{self.db}_20260104_010101.zip',
            f'{self.db}_prod_20260104_010101.zip',
            'other_db_20260104_010101.zip',
            f'{self.db}_20260104_010101.dump',
            'notes.zip',
        ]))

    def test_failed_run_records_last_error(self):
        config = self.config_model.create({
            'name': 'Failing', 'folder': self.folder, 'format': 'zip',
        })
        with patch('odoo.addons.syntho_auto_backup.models.backup_config.dump_db',
                   side_effect=Exception('disk full')):
            config.schedule_backup()
        self.assertIn('disk full', config.last_error or '')

    def test_successful_run_clears_last_error(self):
        config = self.config_model.create({
            'name': 'Working', 'folder': self.folder, 'format': 'zip',
        })
        config.last_error = 'old problem'
        with patch('odoo.addons.syntho_auto_backup.models.backup_config.dump_db'):
            config.schedule_backup()
        self.assertFalse(config.last_error)


class TestSettingsToggles(TransactionCase):

    def test_daily_job_toggle(self):
        cron = self.env.ref('syntho_auto_backup.cron_auto_backup')
        cron.sudo().active = False
        settings = self.env['res.config.settings'].create({
            'auto_backup_daily': True})
        settings.execute()
        self.assertTrue(cron.active)
        settings = self.env['res.config.settings'].create({
            'auto_backup_daily': False})
        settings.execute()
        self.assertFalse(cron.active)

    def test_backup_folder_is_saved_as_parameter(self):
        settings = self.env['res.config.settings'].create({
            'auto_backup_base_dir': '/tmp/ab_settings_dir'})
        settings.execute()
        self.assertEqual(
            self.env['ir.config_parameter'].sudo().get_str(
                'auto_backup.base_dir'), '/tmp/ab_settings_dir')
        self.assertIn('ab_settings_dir',
                      self.env['res.config.settings'].create({}).auto_backup_base_dir)
