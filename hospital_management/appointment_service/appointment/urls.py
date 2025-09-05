from django.urls import path
from .views import MakeAppointment, HealthCheck, AppointmentList

urlpatterns = [
    path('make/', MakeAppointment.as_view(), name='make-appointment'),
    path('health/', HealthCheck.as_view(), name='health-check'),
    path('appointments/', AppointmentList.as_view(), name='appointment-list'),
]
