from django import forms
from django.contrib.auth.models import User
from .models import DoctorSchedule, Prescription, Doctor
from patients.models import MedicalRecord
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm


class DoctorScheduleForm(forms.ModelForm):
    class Meta:
        model = DoctorSchedule
        fields = ['weekday', 'start_time', 'end_time', 'is_active']
        labels = {
            'weekday': 'Thứ',
            'start_time': 'Giờ bắt đầu',
            'end_time': 'Giờ kết thúc',
            'is_active': 'Kích hoạt',
        }
        widgets = {
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }

class MedicalRecordForm(forms.ModelForm):
    class Meta:
        model = MedicalRecord
        fields = ['symptoms', 'diagnosis', 'treatment', 'notes']
        labels = {
            'symptoms': 'Triệu chứng',
            'diagnosis': 'Chẩn đoán',
            'treatment': 'Điều trị',
            'notes': 'Ghi chú',
        }
        widgets = {
            'symptoms': forms.Textarea(attrs={'rows': 3}),
            'diagnosis': forms.Textarea(attrs={'rows': 3}),
            'treatment': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ['medications', 'instructions']
        labels = {
            'medications': 'Thuốc',
            'instructions': 'Hướng dẫn sử dụng',
        }
        widgets = {
            'medications': forms.Textarea(attrs={'rows': 4}),
            'instructions': forms.Textarea(attrs={'rows': 3}),
        }
        
        


class DoctorLoginForm(AuthenticationForm):
    username = forms.CharField(
        max_length=254,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Tên đăng nhập'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mật khẩu'
        })
    )

class DoctorRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, label='Họ')
    last_name = forms.CharField(max_length=30, label='Tên')
    email = forms.EmailField(label='Email')
    phone = forms.CharField(max_length=15, label='Số điện thoại')
    speciality = forms.ChoiceField(choices=Doctor.SPECIALITY_CHOICES, label='Chuyên khoa')
    license_number = forms.CharField(max_length=20, label='Số giấy phép hành nghề')
    experience_years = forms.IntegerField(min_value=0, label='Số năm kinh nghiệm')
    qualification = forms.CharField(widget=forms.Textarea, label='Trình độ chuyên môn')

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
        labels = {
            'username': 'Tên đăng nhập',
            'password1': 'Mật khẩu',
            'password2': 'Xác nhận mật khẩu',
        }
