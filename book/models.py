from django.db import models
import uuid
from author.models import Author

class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    year = models.IntegerField(null=True,blank=True)

    def __str__(self):
        return f"{self.title}"