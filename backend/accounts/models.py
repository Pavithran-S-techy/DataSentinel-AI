from django.db import models

from django.contrib.auth.models import AbstractUser


class User(AbstractUser):

    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('data_engineer', 'Data Engineer'),
        ('data_analyst', 'Data Analyst'),
        ('data_scientist', 'Data Scientist'),
        ('reviewer', 'Reviewer'),
    ]

    role = models.CharField(
        max_length=30,
        choices=ROLE_CHOICES,
        default='data_analyst'
    )

    def __str__(self):
        return self.username