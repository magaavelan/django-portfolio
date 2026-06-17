from django.db import models

# Create your models here.
class Todo(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    completed=models.BooleanField(default=False)

    def __str__(self):
        return self.title


class SupportRequest(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    issue = models.CharField(max_length=100)
    message = models.TextField()

    def __str__(self):
        return self.name


class LoginAttempt(models.Model):
    email = models.EmailField()
    remember_me = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email


class Movie(models.Model):
    title = models.CharField(max_length=120)
    genre = models.CharField(max_length=80)
    release_date = models.DateField()
    image_url = models.CharField(max_length=500, blank=True)
    image = models.ImageField(upload_to='movie_images/', blank=True, null=True)
    description = models.TextField()
    review = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


