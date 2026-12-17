"""Install/upgrade hooks for Auto Backup."""


def ensure_view_visibility_default(env):
    """Give ir_ui_view.visibility its normal default when the column exists.

    Odoo 20's website module adds a NOT NULL ``visibility`` column (default
    ``public``) to ``ir_ui_view``. A module loaded before website does not
    see that field yet, so inserting a new view would fail with a NULL value
    unless the column has a database default.
    """
    env.cr.execute(
        "SELECT 1 FROM information_schema.columns "
        "WHERE table_name = 'ir_ui_view' AND column_name = 'visibility'"
    )
    if env.cr.fetchone():
        env.cr.execute(
            "ALTER TABLE ir_ui_view ALTER COLUMN visibility SET DEFAULT 'public'"
        )


def pre_init_hook(env):
    ensure_view_visibility_default(env)
