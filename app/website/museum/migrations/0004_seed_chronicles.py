from django.db import migrations

from museum import chronicles


def load_chronicles(apps, schema_editor):
    chronicles.load(apps)


def unload_chronicles(apps, schema_editor):
    chronicles.unload(apps)


class Migration(migrations.Migration):
    dependencies = [
        ("museum", "0003_year_chronicle"),
    ]

    operations = [
        migrations.RunPython(load_chronicles, unload_chronicles),
    ]
