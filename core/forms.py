from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Appointment, MedicalRecord, Patient, Profile, Doctor, Resource, Invoice, MedicalDocument


class LoginForm(forms.Form):
    username = forms.CharField(label='Nom d’utilisateur')
    password = forms.CharField(widget=forms.PasswordInput, label='Mot de passe')


class UserRegistrationForm(UserCreationForm):
    role = forms.ChoiceField(choices=Profile.ROLE_CHOICES, label='Profil')
    first_name = forms.CharField(label='Prénom')
    last_name = forms.CharField(label='Nom')
    email = forms.EmailField(label='Email')

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'role', 'password1', 'password2')


class PatientSignupForm(UserCreationForm):
    first_name = forms.CharField(label='Prénom')
    last_name = forms.CharField(label='Nom')
    email = forms.EmailField(label='Email')
    phone = forms.CharField(label='Téléphone', required=False)
    address = forms.CharField(label='Adresse', required=False)
    birth_date = forms.DateField(label='Date de naissance', required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    gender = forms.ChoiceField(label='Genre', choices=[('Homme', 'Homme'), ('Femme', 'Femme'), ('Autre', 'Autre')], required=False)
    allergies = forms.CharField(label='Allergies', widget=forms.Textarea, required=False)
    medical_history = forms.CharField(label='Antécédents médicaux', widget=forms.Textarea, required=False)
    emergency_contact = forms.CharField(label='Contact d\'urgence', required=False)
    insurance = forms.CharField(label='Assurance', required=False)

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')


class PatientAppointmentRequestForm(forms.ModelForm):
    scheduled_at = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}), label='Date et heure')

    class Meta:
        model = Appointment
        fields = ('doctor', 'scheduled_at', 'is_emergency', 'notes')


class PatientForm(forms.ModelForm):
    username = forms.CharField(label='Nom d’utilisateur', required=False)
    first_name = forms.CharField(label='Prénom', required=False)
    last_name = forms.CharField(label='Nom', required=False)
    email = forms.EmailField(label='Email', required=False)
    phone = forms.CharField(label='Téléphone', required=False)
    address = forms.CharField(label='Adresse', required=False)

    class Meta:
        model = Patient
        fields = ('birth_date', 'gender', 'allergies', 'medical_history', 'emergency_contact', 'insurance')


class DoctorForm(forms.ModelForm):
    username = forms.CharField(label='Nom d’utilisateur')
    first_name = forms.CharField(label='Prénom')
    last_name = forms.CharField(label='Nom')
    email = forms.EmailField(label='Email')
    phone = forms.CharField(label='Téléphone', required=False)
    address = forms.CharField(label='Adresse', required=False)

    class Meta:
        model = Doctor
        fields = ('specialty', 'availability', 'license_number')


class AppointmentForm(forms.ModelForm):
    scheduled_at = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}), label='Date et heure')

    class Meta:
        model = Appointment
        fields = ('patient', 'doctor', 'scheduled_at', 'is_emergency', 'notes', 'room')


class MedicalRecordForm(forms.ModelForm):
    class Meta:
        model = MedicalRecord
        fields = ('patient', 'doctor', 'notes', 'prescription', 'exam_results', 'diagnosis', 'treatment')


class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = ('name', 'resource_type', 'description', 'location')


class InvoiceForm(forms.ModelForm):
    due_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), label='Date d’échéance', required=False)

    class Meta:
        model = Invoice
        fields = ('patient', 'amount', 'due_date', 'description')


class MedicalDocumentForm(forms.ModelForm):
    class Meta:
        model = MedicalDocument
        fields = ('patient', 'document_type', 'title', 'file', 'description')
