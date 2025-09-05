from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Patient, Appointment

class PatientRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, label='Họ')
    last_name = forms.CharField(max_length=30, label='Tên')
    email = forms.EmailField(label='Email')
    phone = forms.CharField(max_length=15, label='Số điện thoại')
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), label='Ngày sinh')
    address = forms.CharField(widget=forms.Textarea, label='Địa chỉ')
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
        labels = {
            'username': 'Tên đăng nhập',
            'password1': 'Mật khẩu',
            'password2': 'Xác nhận mật khẩu',
        }


class PatientLoginForm(AuthenticationForm):
    username = forms.CharField(
        max_length=254,
        label='Tên đăng nhập',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    password = forms.CharField(
        label='Mật khẩu',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )

class PatientProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30, label='Họ')
    last_name = forms.CharField(max_length=30, label='Tên')
    email = forms.EmailField(label='Email')
    
    class Meta:
        model = Patient
        fields = ['phone', 'date_of_birth', 'address', 'medical_history']
        labels = {
            'phone': 'Số điện thoại',
            'date_of_birth': 'Ngày sinh',
            'address': 'Địa chỉ',
            'medical_history': 'Tiền sử bệnh án',
        }
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
            'medical_history': forms.Textarea(attrs={'rows': 4}),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.user:
            self.fields['first_name'].initial = self.user.first_name
            self.fields['last_name'].initial = self.user.last_name
            self.fields['email'].initial = self.user.email
    
    def save(self, commit=True):
        patient = super().save(commit=False)
        if not patient.pk:
            patient.user = self.user
        if commit:
            patient.save()
            # Update user info
            self.user.first_name = self.cleaned_data['first_name']
            self.user.last_name = self.cleaned_data['last_name']
            self.user.email = self.cleaned_data['email']
            self.user.save()
        return patient

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['doctor', 'appointment_date', 'reason']
        labels = {
            'doctor': 'Bác sĩ',
            'appointment_date': 'Ngày và giờ hẹn',
            'reason': 'Lý do khám',
        }
        widgets = {
            'appointment_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'reason': forms.Textarea(attrs={'rows': 3}),
        }
