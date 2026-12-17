"""Make the settings view installable on databases with website installed."""


def migrate(cr, version):
    if not version:
        return
    cr.execute(
        "SELECT 1 FROM information_schema.columns "
        "WHERE table_name = 'ir_ui_view' AND column_name = 'visibility'"
    )
    if cr.fetchone():
        cr.execute(
            "ALTER TABLE ir_ui_view ALTER COLUMN visibility SET DEFAULT 'public'"
        )
