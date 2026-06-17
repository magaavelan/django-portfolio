from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hello', '0005_movie'),
    ]

    operations = [
        migrations.RenameField(
            model_name='movie',
            old_name='summary',
            new_name='description',
        ),
        migrations.AlterField(
            model_name='movie',
            name='image_url',
            field=models.CharField(blank=True, max_length=500),
        ),
        migrations.AddField(
            model_name='movie',
            name='image',
            field=models.ImageField(blank=True, null=True, upload_to='movie_images/'),
        ),
    ]
