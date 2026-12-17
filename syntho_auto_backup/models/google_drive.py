import logging
import os

import requests

from odoo import api, models
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
TOKEN_URL = 'https://oauth2.googleapis.com/token'
DRIVE_FILES_URL = 'https://www.googleapis.com/drive/v3/files'
DRIVE_UPLOAD_URL = 'https://www.googleapis.com/upload/drive/v3/files'
# drive.file = only the files this app creates. Google treats it as a
# non-sensitive scope, so using it needs no app verification review.
# openid + email only fill in the "connected as" line.
DRIVE_SCOPE = ('openid email '
               'https://www.googleapis.com/auth/drive.file')

PARAM_CLIENT_ID = 'auto_backup.google_client_id'
PARAM_CLIENT_SECRET = 'auto_backup.google_client_secret'
PARAM_REFRESH_TOKEN = 'auto_backup.google_refresh_token'
PARAM_ACCOUNT = 'auto_backup.google_account'


class GoogleDriveService(models.AbstractModel):
    """Talks to Google Drive for the Auto Backup module."""
    _name = 'auto.backup.google.drive'
    _description = 'Google Drive client for Auto Backup'

    @api.model
    def _param(self, key):
        return (self.env['ir.config_parameter'].sudo().get_str(key, '') or '')

    @api.model
    def _user_may_connect(self):
        """Only a system administrator may start or finish the Google
        sign-in, so a portal user cannot link their own Drive."""
        return self.env.user.has_group('base.group_system')

    @api.model
    @api.private
    def is_connected(self):
        return bool(self._param(PARAM_CLIENT_ID)
                    and self._param(PARAM_CLIENT_SECRET)
                    and self._param(PARAM_REFRESH_TOKEN))

    @api.model
    @api.private
    def connected_account(self):
        return self._param(PARAM_ACCOUNT)

    @api.model
    @api.private
    def redirect_uri(self):
        base = (self.env['ir.config_parameter'].sudo().get_str('web.base.url')
                or '').rstrip('/')
        return f'{base}/auto_backup/google/callback'

    @api.model
    def _build_auth_url(self, state, redirect_uri=None):
        """Return the Google consent URL. The caller keeps `state` in the
        user's session and checks it on the way back."""
        params = {
            'client_id': self._param(PARAM_CLIENT_ID),
            'redirect_uri': redirect_uri or self.redirect_uri(),
            'response_type': 'code',
            'scope': DRIVE_SCOPE,
            'access_type': 'offline',
            'prompt': 'consent',
            'include_granted_scopes': 'true',
            'state': state,
        }
        return AUTH_URL + '?' + '&'.join(
            f'{k}={requests.utils.quote(str(v), safe="")}'
            for k, v in params.items())

    @api.model
    @api.private
    def exchange_code(self, code, redirect_uri):
        """Trade the authorization code for a refresh token and save it."""
        payload = {
            'code': code,
            'client_id': self._param(PARAM_CLIENT_ID),
            'client_secret': self._param(PARAM_CLIENT_SECRET),
            'redirect_uri': redirect_uri,
            'grant_type': 'authorization_code',
        }
        try:
            response = requests.post(TOKEN_URL, data=payload, timeout=30)
            data = response.json()
        except Exception as exc:
            _logger.error('Google token exchange failed: %s', exc)
            raise UserError('Could not reach Google. Check the connection and '
                            'try again.')
        if 'error' in data:
            _logger.error('Google token exchange error: %s', data)
            raise UserError(
                'Google refused the connection: %s. Check that the redirect '
                'URI in Google Cloud Console is exactly %s'
                % (data.get('error_description') or data['error'],
                   redirect_uri))
        if not data.get('refresh_token'):
            raise UserError('Google did not return a refresh token. Remove the '
                            'app from your Google account permissions and '
                            'connect again.')
        account = self._fetch_account_email(data['access_token'])
        params = self.env['ir.config_parameter'].sudo()
        params.set_str(PARAM_REFRESH_TOKEN, data['refresh_token'])
        params.set_str(PARAM_ACCOUNT, account or '')
        _logger.info('Google Drive connected for %s', account or 'unknown')
        return account

    @api.model
    def _fetch_account_email(self, access_token):
        try:
            response = requests.get(
                'https://www.googleapis.com/oauth2/v3/userinfo',
                headers={'Authorization': f'Bearer {access_token}'},
                timeout=20)
            return (response.json() or {}).get('email', '')
        except Exception:
            return ''

    @api.model
    @api.private
    def disconnect(self):
        params = self.env['ir.config_parameter'].sudo()
        params.set_str(PARAM_REFRESH_TOKEN, '')
        params.set_str(PARAM_ACCOUNT, '')
        _logger.info('Google Drive disconnected from Auto Backup')

    @api.model
    def _access_token(self):
        """Return a fresh access token for the saved refresh token."""
        if not self.is_connected():
            raise UserError(
                'Google Drive is not connected. Open Settings > Auto Backup, '
                'paste your Client ID and Client Secret, save, then click '
                'Connect Google Drive.')
        payload = {
            'client_id': self._param(PARAM_CLIENT_ID),
            'client_secret': self._param(PARAM_CLIENT_SECRET),
            'refresh_token': self._param(PARAM_REFRESH_TOKEN),
            'grant_type': 'refresh_token',
        }
        try:
            response = requests.post(TOKEN_URL, data=payload, timeout=30)
            data = response.json()
        except Exception as exc:
            _logger.error('Google token refresh failed: %s', exc)
            raise UserError('Could not reach Google to refresh the connection.')
        if 'error' in data:
            _logger.error('Google token refresh error: %s', data)
            raise UserError(
                'Google Drive connection expired or was revoked (%s). Click '
                'Connect Google Drive again.'
                % (data.get('error_description') or data['error']))
        return data['access_token']

    @api.model
    def _ensure_folder(self, access_token, folder_name):
        """Find or create the Drive folder this app uses, return its id."""
        headers = {'Authorization': f'Bearer {access_token}'}
        query = ("name = '%s' and mimeType = 'application/vnd.google-apps.folder' "
                 "and trashed = false" % folder_name.replace("'", "\\'"))
        try:
            response = requests.get(
                DRIVE_FILES_URL,
                headers=headers,
                params={'q': query, 'fields': 'files(id,name)',
                        'spaces': 'drive'},
                timeout=30)
            files = (response.json() or {}).get('files', [])
        except Exception as exc:
            _logger.error('Drive folder lookup failed: %s', exc)
            files = []
        if files:
            return files[0]['id']
        response = requests.post(
            DRIVE_FILES_URL,
            headers={**headers, 'Content-Type': 'application/json'},
            json={'name': folder_name,
                  'mimeType': 'application/vnd.google-apps.folder'},
            timeout=30)
        data = response.json() or {}
        if 'id' not in data:
            _logger.error('Drive folder create failed: %s', data)
            raise UserError('Could not create the folder in Google Drive.')
        return data['id']

    @api.model
    @api.private
    def upload_file(self, filepath, filename, folder_name='Odoo Backups'):
        """Upload a local file to Drive with a resumable upload. Returns a
        dict with the file id and its web link."""
        access_token = self._access_token()
        folder_id = self._ensure_folder(access_token, folder_name)
        size = os.path.getsize(filepath)
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json; charset=UTF-8',
            'X-Upload-Content-Type': 'application/octet-stream',
            'X-Upload-Content-Length': str(size),
        }
        metadata = {'name': filename, 'parents': [folder_id]}
        session_response = requests.post(
            DRIVE_UPLOAD_URL,
            headers=headers,
            params={'uploadType': 'resumable',
                    'fields': 'id,name,webViewLink,size'},
            json=metadata,
            timeout=60)
        location = session_response.headers.get('Location')
        if not location:
            _logger.error('Drive upload session failed: %s %s',
                          session_response.status_code,
                          session_response.text[:300])
            raise UserError('Google Drive refused the upload (%s).'
                            % session_response.status_code)
        with open(filepath, 'rb') as stream:
            upload = requests.put(
                location,
                data=stream,
                headers={'Content-Type': 'application/octet-stream'},
                timeout=3600)
        data = upload.json() or {}
        if upload.status_code not in (200, 201) or 'id' not in data:
            _logger.error('Drive upload failed: %s %s', upload.status_code,
                          upload.text[:300])
            raise UserError('The upload to Google Drive failed (%s).'
                            % upload.status_code)
        _logger.info('Uploaded %s to Google Drive (%s)', filename, data['id'])
        return data
