from django.db import models


class Link(models.Model):

    def __str__(self):
        return self.name

    session_key = models.CharField(max_length=40, db_index=True, default='')
    address = models.CharField(max_length=2000, null=False, blank=False)
    name = models.CharField(max_length=2000, null=False, blank=False)
