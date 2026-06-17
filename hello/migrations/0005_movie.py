from django.db import migrations, models


def add_sample_movies(apps, schema_editor):
    Movie = apps.get_model('hello', 'Movie')
    Movie.objects.bulk_create([
        Movie(
            title='Leo',
            genre='Drama',
            release_date='2026-06-12',
            image_url='/static/hello/images/leo.jfif',
            summary='Leo (also marketed as Leo: Bloody Sweet) is a 2023 Indian Tamil-language action thriller film directed by Lokesh Kanagaraj.',
            review='Strong visual style and a clear emotional hook.',
        ),
        Movie(
            title='Coolie',
            genre='Action-Drama',
            release_date='2026-07-03',
            image_url='/static/hello/images/coolie.jfif',
            summary='Coolie is an Indian Tamil-language action thriller film written and directed by Lokesh Kanagaraj and produced by Kalanithi Maran under Sun Pictures.',
            review='Good candidate for viewers who like tense, contained action drama.',
        ),
    ])


class Migration(migrations.Migration):

    dependencies = [
        ('hello', '0004_loginattempt'),
    ]

    operations = [
        migrations.CreateModel(
            name='Movie',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=120)),
                ('genre', models.CharField(max_length=80)),
                ('release_date', models.DateField()),
                ('image_url', models.CharField(max_length=500)),
                ('summary', models.TextField()),
                ('review', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.RunPython(add_sample_movies, migrations.RunPython.noop),
    ]
