from odoo import api, fields, models
from odoo.exceptions import UserError

CRON_XMLID = 'syntho_auto_backup.cron_auto_backup'


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    auto_backup_client_id = fields.Char(
        'Client ID',
        config_parameter='auto_backup.google_client_id',
        help='OAuth 2.0 Client ID from Google Cloud Console.')
    auto_backup_client_secret = fields.Char(
        'Client Secret',
        config_parameter='auto_backup.google_client_secret',
        help='OAuth 2.0 Client Secret from Google Cloud Console.')
    auto_backup_drive_connected = fields.Boolean(
        'Connected', compute='_compute_auto_backup_drive')
    auto_backup_drive_account = fields.Char(
        'Account', compute='_compute_auto_backup_drive')
    auto_backup_redirect_uri = fields.Char(
        'Redirect URI', compute='_compute_auto_backup_redirect_uri')
    auto_backup_base_dir = fields.Char(
        'Backup Folder',
        config_parameter='auto_backup.base_dir',
        default='/var/lib/odoo/backups',
        help='Folder on the server where backup files are written. Every '
             'backup configuration must sit inside it.')
    auto_backup_daily = fields.Boolean('Run Daily')

    @api.depends('auto_backup_client_id', 'auto_backup_client_secret')
    def _compute_auto_backup_drive(self):
        drive = self.env['auto.backup.google.drive']
        for rec in self:
            rec.auto_backup_drive_connected = drive.is_connected()
            rec.auto_backup_drive_account = drive.connected_account() or False

    def _compute_auto_backup_redirect_uri(self):
        uri = self.env['auto.backup.google.drive'].redirect_uri()
        for rec in self:
            rec.auto_backup_redirect_uri = uri

    @api.model
    def get_values(self):
        res = super().get_values()
        cron = self.env.ref(CRON_XMLID, raise_if_not_found=False)
        res['auto_backup_daily'] = bool(cron and cron.active)
        return res

    @api.model
    def set_values(self):
        super().set_values()
        cron = self.env.ref(CRON_XMLID, raise_if_not_found=False)
        if cron and cron.active != bool(self.auto_backup_daily):
            cron.sudo().write({'active': bool(self.auto_backup_daily)})
        return

    def action_auto_backup_connect(self):
        self.ensure_one()
        if not self.auto_backup_client_id or not self.auto_backup_client_secret:
            raise UserError(
                'Enter the Client ID and Client Secret, click Save, then '
                'click Connect Google Drive.')
        return {'type': 'ir.actions.act_url',
                'url': '/auto_backup/google/connect', 'target': 'self'}

    def action_auto_backup_disconnect(self):
        self.ensure_one()
        self.env['auto.backup.google.drive'].disconnect()
        return {'type': 'ir.actions.client', 'tag': 'reload'}
