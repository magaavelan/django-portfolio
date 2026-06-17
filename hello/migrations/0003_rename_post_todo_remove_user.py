# Generated for Todo model cleanup.

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('hello', '0002_supportrequest'),
    ]

    operations = [
        migrations.RenameModel(
            old_name='Post',
            new_name='Todo',
        ),
        migrations.RemoveField(
            model_name='todo',
            name='user',
        ),
    ]
