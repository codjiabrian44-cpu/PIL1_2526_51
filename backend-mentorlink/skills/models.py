from django.db import models

class Skill(models.Model):
    nom = models.CharField(max_length=150, unique=True)

    class Meta:
        db_table = 'skills'

    def __str__(self):
        return self.nom