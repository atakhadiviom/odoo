import html
import secrets

from odoo import http
from odoo.exceptions import UserError
from odoo.http import request

SETTINGS_URL = '/odoo/settings'
CALLBACK_PATH = '/auto_backup/google/callback'
ADMIN_GROUP = 'base.group_system'


class GoogleDriveController(http.Controller):

    def _drive(self):
        return request.env['auto.backup.google.drive'].sudo()

    def _is_admin(self):
        return self._drive()._user_may_connect()

    def _forbidden(self):
        return request.make_response(
            '<!DOCTYPE html><html><head><meta charset="utf-8"/>'
            '<title>Not allowed</title></head><body style="font-family:'
            'sans-serif;padding:48px;text-align:center">'
            '<h2>Not allowed</h2><p>Only an administrator can connect Google '
            'Drive for backups.</p></body></html>',
            headers=[('Content-Type', 'text/html; charset=utf-8')],
            status=403)

    @http.route('/auto_backup/google/connect', type='http', auth='user',
                csrf=False, sitemap=False)
    def google_connect(self, **kwargs):
        if not self._is_admin():
            return self._forbidden()
        drive = self._drive()
        params = request.env['ir.config_parameter'].sudo()
        if not (params.get_str('auto_backup.google_client_id')
                and params.get_str('auto_backup.google_client_secret')):
            return request.redirect(SETTINGS_URL)
        state = secrets.token_urlsafe(24)
        request.session['auto_backup_oauth_state'] = state
        return request.redirect(
            drive._build_auth_url(state=state,
                                  redirect_uri=drive.redirect_uri()),
            local=False)

    @http.route(CALLBACK_PATH, type='http', auth='user',
                csrf=False, sitemap=False)
    def google_callback(self, code=None, state=None, error=None, **kwargs):
        if not self._is_admin():
            return self._forbidden()
        expected = request.session.get('auto_backup_oauth_state')
        if not expected or not state or not secrets.compare_digest(
                str(expected).encode('utf-8'), str(state).encode('utf-8')):
            # Do not consume the session state on an invalid request, and do
            # not show any Google-supplied error before the state is checked.
            return self._page(
                'Connection expired',
                'This sign-in link is old. Open Settings > Auto Backup and '
                'click Connect Google Drive again.')
        request.session.pop('auto_backup_oauth_state', None)
        if error:
            return self._page('Connection cancelled',
                              'Google returned: %s' % error)
        if not code:
            return self._page('Connection failed',
                              'Google did not send an authorization code.')
        drive = self._drive()
        try:
            drive.exchange_code(code, drive.redirect_uri())
        except UserError as exc:
            return self._page('Connection failed', str(exc))
        return request.redirect(SETTINGS_URL)

    def _page(self, title, message):
        title = html.escape(str(title))
        message = html.escape(str(message))
        body = (
            '<!DOCTYPE html><html><head><meta charset="utf-8"/>'
            '<title>%s</title></head><body style="font-family:sans-serif;'
            'padding:48px;text-align:center"><h2>%s</h2><p>%s</p></body>'
            '</html>' % (title, title, message))
        return request.make_response(
            body, headers=[('Content-Type', 'text/html; charset=utf-8')])
