from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'doctors'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', auth_views.LoginView.as_view(template_name='doctors/login.html'), name='login'),
    path('register/', views.register_doctor, name='register'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('schedule/', views.schedule_management, name='schedule_management'),
    path('patients/', views.patient_records, name='patient_records'),
    path('patients/<int:patient_id>/', views.patient_detail, name='patient_detail'),
    path('patients/<int:patient_id>/add-record/', views.add_medical_record, name='add_medical_record'),
    path('patients/<int:patient_id>/add-prescription/', views.add_prescription, name='add_prescription'),
]