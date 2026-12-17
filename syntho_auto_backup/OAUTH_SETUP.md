# Google Drive setup for Auto Backup (Odoo 20)

Takes about 5 minutes. Everything here happens in the Google Cloud Console and
in Odoo's Settings page. No billing account is needed.

## 1. Google Cloud project

1. Open https://console.cloud.google.com and pick a project (or create one,
   for example `odoo-backup`).
2. Open **APIs & Services → Library**, search for **Google Drive API**, open it
   and click **Enable**.

## 2. Consent screen

1. **APIs & Services → OAuth consent screen**.
2. User type **External** (Google Workspace accounts can pick **Internal**).
3. Fill in the app name (`Odoo Auto Backup`), your support email and your
   developer email. Save.
4. Scopes: nothing to add. The module asks for
   `https://www.googleapis.com/auth/drive.file` and `openid`/`email`. All are
   non-sensitive, so no verification review is needed. The email scope only
   fills the "connected as" line.
5. While the app is in **Testing**, add the Google account that will hold the
   backups under **Test users**.

## 3. OAuth client

1. **APIs & Services → Credentials → Create credentials → OAuth client ID**.
2. Application type: **Web application**.
3. Under **Authorised redirect URIs** add the exact address Odoo shows in
   **Settings → Auto Backup → Redirect URI**, for example
   `https://your-odoo.example.com/auto_backup/google/callback`
   (on a local test server: `http://localhost:8069/auto_backup/google/callback`).
4. Click **Create** and copy the **Client ID** and **Client secret**.

## 4. In Odoo

1. Open **Settings → Auto Backup**. Only an administrator gets this far; the
   connect page answers "Not allowed" to anyone else.
2. Switch on **Run daily** if you want the nightly job, and set the backup
   folder. Paste the Client ID and Client secret, click **Save**.
3. Click **Connect Google Drive**. Sign in with the Google account from step 2.
4. Google shows the permission screen for "see, edit, create and delete only
   the specific Google Drive files you use with this app". Continue.
5. You come back to Odoo with the badge **Connected** and the account address.
6. Open **Auto Backup → Backup Configurations**, tick **Upload to Google Drive**
   on a configuration and click **Back Up Now**. The backup file appears in the
   Drive folder named in the configuration (`Odoo Backups` by default), and the
   form shows the drive link.

## Notes

- The refresh token is stored in `ir.config_parameter` in this database, so
  anyone with database or administrator access can read it. **Disconnect**
  removes it.
- The app only sees files it created, never the rest of your Drive.
- If Google says `invalid_client`, the Client ID does not match the project, or
  the redirect URI is not listed on that client.
- If Google says `redirect_uri_mismatch`, the URI in Odoo and the one in Google
  Cloud differ, often by `http` vs `https` or by a port number.
