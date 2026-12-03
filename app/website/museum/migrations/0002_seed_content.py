from django.db import migrations

from museum import seed


def load_content(apps, schema_editor):
    seed.load(apps)


def unload_content(apps, schema_editor):
    seed.unload(apps)


class Migration(migrations.Migration):
    dependencies = [
        ("museum", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(load_content, unload_content),
    ]
