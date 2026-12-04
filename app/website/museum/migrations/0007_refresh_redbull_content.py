from django.db import migrations

from museum import seed_redbull


def refresh(apps, schema_editor):
    """Recharge les salles Red Bull : nouvelles icônes, et l'exploit de 2035 devient le Red Bull Ring."""
    seed_redbull.unload(apps)
    seed_redbull.load(apps)


class Migration(migrations.Migration):

    dependencies = [
        ("museum", "0006_redbull_content"),
    ]

    operations = [
        migrations.RunPython(refresh, migrations.RunPython.noop),
    ]
