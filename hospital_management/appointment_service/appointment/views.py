import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Appointment
from .serializers import AppointmentSerializer

class MakeAppointment(APIView):
    def post(self, request):
        data = request.data
        patient_id = data.get("patient_id")
        doctor_id = data.get("doctor_id")
        
        # Validate required fields
        if not patient_id or not doctor_id or not data.get("date"):
            return Response({"error": "Missing required fields: patient_id, doctor_id, date"}, status=400)
        
        # Get patient info from patient-service
        try:
            patient_response = requests.get(f"http://localhost:8000/record/{patient_id}")
            if patient_response.status_code != 200:
                return Response({"error": "Invalid patient"}, status=400)
            patient_data = patient_response.json()
        except requests.exceptions.RequestException:
            return Response({"error": "Patient service unavailable"}, status=503)
        
    
        # Get doctor info from doctor-service
        try:
            doctor_response = requests.get(f"http://localhost:8002/doctor/{doctor_id}")
            if doctor_response.status_code != 200:
                return Response({"error": "Invalid doctor"}, status=400)
            doctor_data = doctor_response.json()
        except requests.exceptions.RequestException:
            return Response({"error": "Doctor service unavailable"}, status=503)
        
        # Save appointment
        appointment = Appointment.objects.create(
            patient_id=patient_id,
            doctor_id=doctor_id,
            date=data.get("date")
        )
        serializer = AppointmentSerializer(appointment)
        
        # Return enriched response with patient and doctor info
        response_data = serializer.data
        response_data['patient_info'] = patient_data
        response_data['doctor_info'] = doctor_data
        
        return Response(response_data, status=201)

class HealthCheck(APIView):
    def get(self, request):
        return Response({
            "status": "healthy",
            "service": "appointment-service",
            "port": 8001,
            "version": "1.0.0"
        })

class AppointmentList(APIView):
    def get(self, request):
        appointments = Appointment.objects.all()
        serializer = AppointmentSerializer(appointments, many=True)
        return Response(serializer.data)
