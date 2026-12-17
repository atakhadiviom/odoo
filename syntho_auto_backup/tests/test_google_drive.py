import os
import tempfile
from unittest.mock import MagicMock, patch

from odoo.exceptions import UserError
from odoo.http import Response
from odoo.tests.common import TransactionCase

from odoo.addons.syntho_auto_backup.controllers import main as controller_main

MODULE_PATH = 'odoo.addons.syntho_auto_backup.models.google_drive'
CLIENT_ID = 'test-client.apps.googleusercontent.com'
CLIENT_SECRET = 'test-secret'


class TestGoogleDrive(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.drive = cls.env['auto.backup.google.drive']
        cls.params = cls.env['ir.config_parameter'].sudo()
        cls.params.set_str('auto_backup.google_client_id', CLIENT_ID)
        cls.params.set_str('auto_backup.google_client_secret', CLIENT_SECRET)

    def _connect(self):
        self.params.set_str('auto_backup.google_refresh_token', 'refresh-1')
        self.params.set_str('auto_backup.google_account', 'owner@example.com')

    def test_not_connected_without_token(self):
        self.assertFalse(self.drive.is_connected())
        with self.assertRaises(UserError):
            self.drive._access_token()

    def test_redirect_uri_uses_web_base_url(self):
        uri = self.drive.redirect_uri()
        self.assertTrue(uri.endswith('/auto_backup/google/callback'))

    def test_build_auth_url(self):
        with patch(f'{MODULE_PATH}.AUTH_URL', 'https://accounts.test/auth'):
            url = self.drive._build_auth_url(
                state='abc', redirect_uri='http://localhost:8069/cb')
        self.assertIn('client_id=test-client', url)
        self.assertIn('state=abc', url)
        self.assertIn('access_type=offline', url)
        self.assertIn('drive.file', url)
        self.assertIn('redirect_uri=http%3A%2F%2Flocalhost%3A8069%2Fcb', url)

    def test_exchange_code_stores_refresh_token(self):
        token_response = MagicMock()
        token_response.json.return_value = {
            'access_token': 'access-1', 'refresh_token': 'refresh-1'}
        userinfo = MagicMock()
        userinfo.json.return_value = {'email': 'owner@example.com'}
        with patch(f'{MODULE_PATH}.requests.post',
                   return_value=token_response) as post, \
                patch(f'{MODULE_PATH}.requests.get', return_value=userinfo):
            account = self.drive.exchange_code(
                'code-1', 'http://localhost:8069/cb')
        self.assertEqual(account, 'owner@example.com')
        self.assertTrue(self.drive.is_connected())
        self.assertEqual(self.drive.connected_account(), 'owner@example.com')
        self.assertEqual(post.call_args[1]['data']['grant_type'],
                         'authorization_code')

    def test_exchange_code_error_is_reported(self):
        token_response = MagicMock()
        token_response.json.return_value = {
            'error': 'invalid_grant', 'error_description': 'Bad Request'}
        with patch(f'{MODULE_PATH}.requests.post', return_value=token_response):
            with self.assertRaises(UserError):
                self.drive.exchange_code('code-1', 'http://localhost:8069/cb')
        self.assertFalse(self.drive.is_connected())

    def test_disconnect_clears_token(self):
        self._connect()
        self.assertTrue(self.drive.is_connected())
        self.drive.disconnect()
        self.assertFalse(self.drive.is_connected())

    def test_upload_file(self):
        self._connect()
        token_response = MagicMock()
        token_response.json.return_value = {'access_token': 'access-1'}
        folder_lookup = MagicMock()
        folder_lookup.json.return_value = {'files': [{'id': 'folder-1'}]}
        upload_session = MagicMock()
        upload_session.headers = {'Location': 'https://upload.test/session-1'}
        upload_result = MagicMock(status_code=200)
        upload_result.json.return_value = {
            'id': 'file-1', 'name': 'backup.zip',
            'webViewLink': 'https://drive.test/file-1'}

        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as handle:
            handle.write(b'PK\x03\x04test')
            path = handle.name
        try:
            with patch(f'{MODULE_PATH}.requests.post',
                       side_effect=[token_response, upload_session]) as post, \
                    patch(f'{MODULE_PATH}.requests.get',
                          return_value=folder_lookup), \
                    patch(f'{MODULE_PATH}.requests.put',
                          return_value=upload_result) as put:
                data = self.drive.upload_file(path, 'backup.zip', 'Odoo Backups')
        finally:
            os.unlink(path)

        self.assertEqual(data['id'], 'file-1')
        self.assertEqual(data['webViewLink'], 'https://drive.test/file-1')
        self.assertEqual(put.call_args[0][0], 'https://upload.test/session-1')
        metadata = post.call_args_list[1][1]['json']
        self.assertEqual(metadata['parents'], ['folder-1'])
        self.assertEqual(metadata['name'], 'backup.zip')

    def test_upload_creates_missing_folder(self):
        self._connect()
        token_response = MagicMock()
        token_response.json.return_value = {'access_token': 'access-1'}
        empty_lookup = MagicMock()
        empty_lookup.json.return_value = {'files': []}
        folder_create = MagicMock()
        folder_create.json.return_value = {'id': 'new-folder'}
        upload_session = MagicMock()
        upload_session.headers = {'Location': 'https://upload.test/session-2'}
        upload_result = MagicMock(status_code=200)
        upload_result.json.return_value = {'id': 'file-2'}

        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as handle:
            path = handle.name
        try:
            with patch(f'{MODULE_PATH}.requests.post',
                       side_effect=[token_response, folder_create,
                                    upload_session]) as post, \
                    patch(f'{MODULE_PATH}.requests.get',
                          return_value=empty_lookup), \
                    patch(f'{MODULE_PATH}.requests.put',
                          return_value=upload_result):
                self.drive.upload_file(path, 'backup.zip')
        finally:
            os.unlink(path)

        folder_payload = post.call_args_list[1][1]['json']
        self.assertEqual(folder_payload['mimeType'],
                         'application/vnd.google-apps.folder')
        self.assertEqual(folder_payload['name'], 'Odoo Backups')

    def test_upload_rejected_session(self):
        self._connect()
        token_response = MagicMock()
        token_response.json.return_value = {'access_token': 'access-1'}
        folder_lookup = MagicMock()
        folder_lookup.json.return_value = {'files': [{'id': 'folder-1'}]}
        failed_session = MagicMock(status_code=403, text='denied')
        failed_session.headers = {}

        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as handle:
            path = handle.name
        try:
            with patch(f'{MODULE_PATH}.requests.post',
                       side_effect=[token_response, failed_session]), \
                    patch(f'{MODULE_PATH}.requests.get',
                          return_value=folder_lookup):
                with self.assertRaises(UserError):
                    self.drive.upload_file(path, 'backup.zip')
        finally:
            os.unlink(path)


class TestSettingsModel(TransactionCase):

    def test_connect_needs_credentials(self):
        params = self.env['ir.config_parameter'].sudo()
        params.set_str('auto_backup.google_client_id', '')
        params.set_str('auto_backup.google_client_secret', '')
        settings = self.env['res.config.settings'].create({})
        with self.assertRaises(UserError):
            settings.action_auto_backup_connect()

    def test_connect_returns_authorization_url(self):
        params = self.env['ir.config_parameter'].sudo()
        params.set_str('auto_backup.google_client_id', CLIENT_ID)
        params.set_str('auto_backup.google_client_secret', CLIENT_SECRET)
        settings = self.env['res.config.settings'].create({})
        self.assertEqual(settings.auto_backup_client_id, CLIENT_ID)
        action = settings.action_auto_backup_connect()
        self.assertEqual(action['type'], 'ir.actions.act_url')
        self.assertEqual(action['url'], '/auto_backup/google/connect')
        self.assertTrue(settings.auto_backup_redirect_uri.endswith(
            '/auto_backup/google/callback'))


class TestAccessControl(TransactionCase):
    """None of the Drive actions may be called over RPC."""

    PUBLIC_NAMES = [
        'is_connected', 'connected_account', 'redirect_uri',
        'exchange_code', 'disconnect', 'upload_file',
    ]

    def test_drive_methods_are_private(self):
        model = type(self.env['auto.backup.google.drive'])
        for name in self.PUBLIC_NAMES:
            method = getattr(model, name, None)
            self.assertIsNotNone(method, name)
            self.assertTrue(getattr(method, '_api_private', False),
                            f'{name} is still callable over RPC')

    def test_underscore_helpers_are_not_rpc_callable(self):
        model = type(self.env['auto.backup.google.drive'])
        for name in ('_build_auth_url', '_access_token', '_ensure_folder'):
            self.assertTrue(hasattr(model, name), name)
            self.assertTrue(name.startswith('_'), name)


class TestAdminGuard(TransactionCase):
    """Only an administrator may link a Google account."""

    def setUp(self):
        super().setUp()
        self.drive = self.env['auto.backup.google.drive']

    def test_admin_may_connect(self):
        self.assertTrue(self.drive._user_may_connect())

    def test_portal_user_may_not_connect(self):
        portal = self.env['res.users'].create({
            'name': 'Portal User',
            'login': 'portal_guard_test',
            'email': 'portal_guard_test@example.com',
            'group_ids': [(6, 0, [self.env.ref('base.group_portal').id])],
        })
        self.assertFalse(
            self.drive.with_user(portal)._user_may_connect())

    def test_internal_user_without_admin_may_not_connect(self):
        user = self.env['res.users'].create({
            'name': 'Internal User',
            'login': 'internal_guard_test',
            'email': 'internal_guard_test@example.com',
            'group_ids': [(6, 0, [self.env.ref('base.group_user').id])],
        })
        self.assertFalse(self.drive.with_user(user)._user_may_connect())


class TestGoogleCallbackSecurity(TransactionCase):
    """The OAuth callback validates state first and escapes all HTML output."""

    def _callback(self, session, **params):
        controller = controller_main.GoogleDriveController()
        fake_request = MagicMock()
        fake_request.session = session
        fake_request.make_response.side_effect = (
            lambda body, headers=None, status=200: Response(
                body, headers=headers, status=status))
        fake_request.redirect.side_effect = lambda url, **kw: Response(
            '', status=303, headers=[('Location', url)])
        with patch.object(controller_main, 'request', fake_request), \
                patch.object(controller, '_is_admin', return_value=True), \
                patch.object(controller, '_drive') as drive:
            drive.return_value.exchange_code.side_effect = UserError(
                '<script>alert(2)</script>')
            return controller.google_callback(**params)

    def test_error_is_escaped_and_state_consumed(self):
        session = {'auto_backup_oauth_state': 'state-1'}
        result = self._callback(
            session, state='state-1', error='<script>alert(1)</script>')
        body = result.get_data(as_text=True)
        self.assertNotIn('<script>', body)
        self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;', body)
        self.assertNotIn('auto_backup_oauth_state', session)

    def test_invalid_state_hides_error_and_keeps_state(self):
        session = {'auto_backup_oauth_state': 'state-1'}
        result = self._callback(
            session, state='wrong-state', error='<script>alert(1)</script>')
        body = result.get_data(as_text=True)
        self.assertNotIn('<script>', body)
        self.assertNotIn('Google returned', body)
        self.assertIn('Connection expired', body)
        self.assertEqual(session.get('auto_backup_oauth_state'), 'state-1')

    def test_missing_state_is_rejected_without_consuming(self):
        session = {'auto_backup_oauth_state': 'state-1'}
        result = self._callback(session, code='code-1')
        self.assertIn('Connection expired', result.get_data(as_text=True))
        self.assertEqual(session.get('auto_backup_oauth_state'), 'state-1')

    def test_non_ascii_state_is_rejected_safely(self):
        session = {'auto_backup_oauth_state': 'state-1'}
        result = self._callback(
            session, state='st\u00e4t\u00e9', code='code-1')
        self.assertIn('Connection expired', result.get_data(as_text=True))
        self.assertEqual(session.get('auto_backup_oauth_state'), 'state-1')

    def test_exchange_error_message_is_escaped(self):
        session = {'auto_backup_oauth_state': 'state-1'}
        result = self._callback(session, state='state-1', code='code-1')
        body = result.get_data(as_text=True)
        self.assertNotIn('<script>', body)
        self.assertIn('&lt;script&gt;alert(2)&lt;/script&gt;', body)
        self.assertNotIn('auto_backup_oauth_state', session)
