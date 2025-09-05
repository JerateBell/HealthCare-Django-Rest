from django.db import models
from django.contrib.auth.models import User

class Doctor(models.Model):
    SPECIALITY_CHOICES = [
        ('general', 'Đa khoa'),
        ('cardiology', 'Tim mạch'),
        ('neurology', 'Thần kinh'),
        ('orthopedics', 'Xương khớp'),
        ('pediatrics', 'Nhi khoa'),
        ('dermatology', 'Da liễu'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    speciality = models.CharField(max_length=50, choices=SPECIALITY_CHOICES)
    license_number = models.CharField(max_length=20, unique=True)
    phone = models.CharField(max_length=15)
    experience_years = models.IntegerField()
    qualification = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"BS. {self.user.first_name} {self.user.last_name}"

class DoctorSchedule(models.Model):
    WEEKDAY_CHOICES = [
        (0, 'Thứ 2'),
        (1, 'Thứ 3'),
        (2, 'Thứ 4'),
        (3, 'Thứ 5'),
        (4, 'Thứ 6'),
        (5, 'Thứ 7'),
        (6, 'Chủ nhật'),
    ]
    
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    weekday = models.IntegerField(choices=WEEKDAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.doctor} - {self.get_weekday_display()} ({self.start_time}-{self.end_time})"

class Prescription(models.Model):
    patient = models.ForeignKey('patients.Patient', on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    medications = models.TextField()  # JSON hoặc text format
    instructions = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Đơn thuốc - {self.patient} - {self.created_at.date()}"