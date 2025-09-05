from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Patient, Appointment, MedicalRecord

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'date_of_birth', 'created_at']
    search_fields = ['user__first_name', 'user__last_name', 'phone']
    list_filter = ['created_at']

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'appointment_date', 'status']
    list_filter = ['status', 'appointment_date']
    search_fields = ['patient__user__first_name', 'patient__user__last_name']

@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'visit_date']
    list_filter = ['visit_date']
    search_fields = ['patient__user__first_name', 'patient__user__last_name']
