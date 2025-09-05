from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.utils import timezone
from .models import Patient, Appointment, MedicalRecord
from .forms import PatientRegistrationForm, PatientProfileForm, AppointmentForm, PatientLoginForm


def patient_login(request):
    if request.method == 'POST':
        form = PatientLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, 'Đăng nhập thành công!')
                return redirect('patients:dashboard')
            else:
                messages.error(request, 'Tên đăng nhập hoặc mật khẩu không đúng!')
        else:
            messages.error(request, 'Vui lòng kiểm tra lại thông tin đăng nhập!')
    else:
        form = PatientLoginForm()
    return render(request, 'patients/login.html', {'form': form})

def patient_logout(request):
    logout(request)
    messages.success(request, 'Đăng xuất thành công!')
    return redirect('patients:login')

def register(request):
    if request.method == 'POST':
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            patient = Patient.objects.create(
                user=user,
                phone=form.cleaned_data['phone'],
                date_of_birth=form.cleaned_data['date_of_birth'],
                address=form.cleaned_data['address']
            )
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)
            login(request, user)
            messages.success(request, 'Đăng ký thành công!')
            return redirect('patients:dashboard')
    else:
        form = PatientRegistrationForm()
    return render(request, 'patients/register.html', {'form': form})

@login_required
def dashboard(request):
    try:
        patient = request.user.patient
        recent_appointments = Appointment.objects.filter(
            patient=patient
        ).order_by('-appointment_date')[:5]
        recent_records = MedicalRecord.objects.filter(
            patient=patient
        ).order_by('-visit_date')[:3]
        
        context = {
            'patient': patient,
            'recent_appointments': recent_appointments,
            'recent_records': recent_records,
        }
        return render(request, 'patients/dashboard.html', context)
    except Patient.DoesNotExist:
        messages.error(request, 'Vui lòng cập nhật thông tin bệnh nhân')
        return redirect('patients:profile')

@login_required
def profile(request):
    try:
        patient = request.user.patient
    except Patient.DoesNotExist:
        patient = None
    
    if request.method == 'POST':
        form = PatientProfileForm(request.POST, instance=patient, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cập nhật thông tin thành công!')
            return redirect('patients:profile')
    else:
        form = PatientProfileForm(instance=patient, user=request.user)
    
    return render(request, 'patients/profile.html', {'form': form})

@login_required
def appointments(request):
    patient = get_object_or_404(Patient, user=request.user)
    appointments_list = Appointment.objects.filter(patient=patient).order_by('-appointment_date')
    return render(request, 'patients/appointments.html', {'appointments': appointments_list})

@login_required
def book_appointment(request):
    from doctors.models import Doctor
    
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = request.user.patient
            appointment.save()
            messages.success(request, 'Đặt lịch hẹn thành công!')
            return redirect('patients:appointments')
    else:
        form = AppointmentForm()
    
    doctors = Doctor.objects.all()
    return render(request, 'patients/book_appointment.html', {'form': form, 'doctors': doctors})

@login_required
def medical_records(request):
    patient = get_object_or_404(Patient, user=request.user)
    records = MedicalRecord.objects.filter(patient=patient).order_by('-visit_date')
    return render(request, 'patients/medical_records.html', {'records': records})
