from django.contrib import admin
from .models import Doctor, DoctorSchedule, Prescription

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['user', 'speciality', 'license_number', 'experience_years']
    list_filter = ['speciality', 'experience_years']
    search_fields = ['user__first_name', 'user__last_name', 'license_number']

@admin.register(DoctorSchedule)
class DoctorScheduleAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'weekday', 'start_time', 'end_time', 'is_active']
    list_filter = ['weekday', 'is_active']

@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'created_at']
    list_filter = ['created_at']
    search_fields = ['patient__user__first_name', 'patient__user__last_name']
