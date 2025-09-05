from django.db import models

class Pharmacist(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    license_number = models.CharField(max_length=50, unique=True)
    address = models.TextField(blank=True, null=True)
    hired_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.name