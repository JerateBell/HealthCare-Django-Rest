from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Doctor, DoctorSchedule, Prescription
from patients.models import Appointment, MedicalRecord, Patient
from .forms import DoctorScheduleForm, MedicalRecordForm, PrescriptionForm, DoctorRegistrationForm, DoctorLoginForm
from django.contrib.auth import login, authenticate, logout
from django.db import transaction


def doctor_login(request):
    if request.method == 'POST':
        form = DoctorLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                # Kiểm tra xem user có phải là doctor không
                try:
                    doctor = Doctor.objects.get(user=user)
                    login(request, user)
                    messages.success(request, 'Đăng nhập thành công!')
                    return redirect('doctors:dashboard')
                except Doctor.DoesNotExist:
                    messages.error(request, 'Tài khoản này không phải là tài khoản bác sĩ!')
            else:
                messages.error(request, 'Tên đăng nhập hoặc mật khẩu không đúng!')
        else:
            messages.error(request, 'Vui lòng kiểm tra lại thông tin đăng nhập!')
    else:
        form = DoctorLoginForm()
    return render(request, 'doctors/login.html', {'form': form})

def doctor_logout(request):
    logout(request)
    messages.success(request, 'Đăng xuất thành công!')
    return redirect('doctors:login')

def register_doctor(request):
    if request.method == 'POST':
        form = DoctorRegistrationForm(request.POST)
        if form.is_valid():
                    user = form.save()
                    doctor = Doctor.objects.create(
                        user=user,
                        phone=form.cleaned_data['phone'],
                        speciality=form.cleaned_data['speciality'],
                        license_number=form.cleaned_data['license_number'],
                        experience_years=form.cleaned_data['experience_years'],
                        qualification=form.cleaned_data['qualification']
                    )
                    username = form.cleaned_data.get('username')
                    password = form.cleaned_data.get('password1')
                    user = authenticate(username=username, password=password)
                    login(request, user)
                    messages.success(request, 'Đăng ký thành công!')
                    return redirect('doctors:dashboard')
           
    else:
        form = DoctorRegistrationForm()
    return render(request, 'doctors/register.html', {'form': form})



@login_required
def dashboard(request):
    try:
        doctor = request.user.doctor
        today = timezone.now().date()
        today_appointments = Appointment.objects.filter(
            doctor=doctor,
            appointment_date__date=today,
            status='scheduled'
        ).order_by('appointment_date')
        
        upcoming_appointments = Appointment.objects.filter(
            doctor=doctor,
            appointment_date__date__gt=today,
            status='scheduled'
        ).order_by('appointment_date')[:5]
        
        context = {
            'doctor': doctor,
            'today_appointments': today_appointments,
            'upcoming_appointments': upcoming_appointments,
        }
        return render(request, 'doctors/dashboard.html', context)
    except Doctor.DoesNotExist:
        messages.error(request, 'Bạn không có quyền truy cập trang này')
        return redirect('patients:dashboard')

@login_required
def schedule_management(request):
    doctor = get_object_or_404(Doctor, user=request.user)
    schedules = DoctorSchedule.objects.filter(doctor=doctor).order_by('weekday', 'start_time')
    
    if request.method == 'POST':
        form = DoctorScheduleForm(request.POST)
        if form.is_valid():
            schedule = form.save(commit=False)
            schedule.doctor = doctor
            schedule.save()
            messages.success(request, 'Thêm lịch làm việc thành công!')
            return redirect('doctors:schedule_management')
    else:
        form = DoctorScheduleForm()
    
    return render(request, 'doctors/schedule_management.html', {
        'schedules': schedules,
        'form': form
    })

@login_required
def patient_records(request):
    doctor = get_object_or_404(Doctor, user=request.user)
    
    # Tìm kiếm bệnh nhân
    search_query = request.GET.get('search', '')
    if search_query:
        patients = Patient.objects.filter(
            user__first_name__icontains=search_query
        ) | Patient.objects.filter(
            user__last_name__icontains=search_query
        ) | Patient.objects.filter(
            phone__icontains=search_query
        )
    else:
        # Hiển thị bệnh nhân đã từng khám với bác sĩ này
        patients = Patient.objects.filter(
            appointment__doctor=doctor
        ).distinct()[:20]
    
    return render(request, 'doctors/patient_records.html', {
        'patients': patients,
        'search_query': search_query
    })

@login_required
def patient_detail(request, patient_id):
    doctor = get_object_or_404(Doctor, user=request.user)
    patient = get_object_or_404(Patient, id=patient_id)
    
    # Lấy hồ sơ bệnh án
    medical_records = MedicalRecord.objects.filter(
        patient=patient
    ).order_by('-visit_date')
    
    # Lấy lịch hẹn
    appointments = Appointment.objects.filter(
        patient=patient,
        doctor=doctor
    ).order_by('-appointment_date')
    
    # Lấy đơn thuốc
    prescriptions = Prescription.objects.filter(
        patient=patient,
        doctor=doctor
    ).order_by('-created_at')
    
    return render(request, 'doctors/patient_detail.html', {
        'patient': patient,
        'medical_records': medical_records,
        'appointments': appointments,
        'prescriptions': prescriptions,
    })

@login_required
def add_medical_record(request, patient_id):
    doctor = get_object_or_404(Doctor, user=request.user)
    patient = get_object_or_404(Patient, id=patient_id)
    
    if request.method == 'POST':
        form = MedicalRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.patient = patient
            record.doctor = doctor
            record.visit_date = timezone.now()
            record.save()
            messages.success(request, 'Thêm hồ sơ bệnh án thành công!')
            return redirect('doctors:patient_detail', patient_id=patient.id)
    else:
        form = MedicalRecordForm()
    
    return render(request, 'doctors/add_medical_record.html', {
        'form': form,
        'patient': patient
    })

@login_required
def add_prescription(request, patient_id):
    doctor = get_object_or_404(Doctor, user=request.user)
    patient = get_object_or_404(Patient, id=patient_id)
    
    if request.method == 'POST':
        form = PrescriptionForm(request.POST)
        if form.is_valid():
            prescription = form.save(commit=False)
            prescription.patient = patient
            prescription.doctor = doctor
            prescription.save()
            messages.success(request, 'Kê đơn thuốc thành công!')
            return redirect('doctors:patient_detail', patient_id=patient.id)
    else:
        form = PrescriptionForm()
    
    return render(request, 'doctors/add_prescription.html', {
        'form': form,
        'patient': patient
    })
