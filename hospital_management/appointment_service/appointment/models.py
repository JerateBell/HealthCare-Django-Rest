from django.db import models

class Appointment(models.Model):
    patient_id = models.IntegerField()
    doctor_id = models.IntegerField()
    date = models.DateTimeField()

    def __str__(self):
        return f"Appointment {self.id}: Patient {self.patient_id} with Doctor {self.doctor_id}"
