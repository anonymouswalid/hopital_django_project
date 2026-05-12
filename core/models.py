from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class Profile(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Administratif'),
        ('doctor', 'Médecin'),
        ('patient', 'Patient'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=16, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.get_role_display()})"


class Patient(models.Model):
    profile = models.OneToOneField(Profile, on_delete=models.CASCADE)
    birth_date = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=16, blank=True)
    allergies = models.TextField(blank=True)
    medical_history = models.TextField(blank=True)
    emergency_contact = models.CharField(max_length=128, blank=True)
    insurance = models.CharField(max_length=128, blank=True)

    def __str__(self):
        return self.profile.user.get_full_name()


class Doctor(models.Model):
    profile = models.OneToOneField(Profile, on_delete=models.CASCADE)
    specialty = models.CharField(max_length=128, blank=True)
    availability = models.TextField(blank=True)
    license_number = models.CharField(max_length=64, blank=True)

    def __str__(self):
        return self.profile.user.get_full_name()


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('confirmed', 'Confirmé'),
        ('completed', 'Terminé'),
        ('cancelled', 'Annulé'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    scheduled_at = models.DateTimeField()
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='pending')
    is_emergency = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    room = models.ForeignKey('Resource', on_delete=models.SET_NULL, null=True, blank=True, related_name='appointments')

    class Meta:
        ordering = ['scheduled_at']

    def __str__(self):
        return f"Rendez-vous {self.patient} / {self.doctor} le {self.scheduled_at:%Y-%m-%d %H:%M}"


class MedicalRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField()
    prescription = models.TextField(blank=True)
    exam_results = models.TextField(blank=True)
    diagnosis = models.CharField(max_length=255, blank=True)
    treatment = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Dossier {self.patient} - {self.created_at:%Y-%m-%d}"


class MedicalDocument(models.Model):
    DOCUMENT_TYPES = [
        ('xray', 'Radiographie'),
        ('analysis', 'Analyse'),
        ('prescription', 'Ordonnance'),
        ('report', 'Rapport'),
        ('other', 'Autre'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    uploaded_by = models.ForeignKey(Profile, on_delete=models.CASCADE)
    document_type = models.CharField(max_length=16, choices=DOCUMENT_TYPES)
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='medical_documents/%Y/%m/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.title} - {self.patient}"


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('appointment_reminder', 'Rappel de rendez-vous'),
        ('appointment_confirmed', 'Rendez-vous confirmé'),
        ('appointment_cancelled', 'Rendez-vous annulé'),
        ('medical_record', 'Nouveau dossier médical'),
        ('emergency', 'Urgence'),
    ]

    recipient = models.ForeignKey(Profile, on_delete=models.CASCADE)
    notification_type = models.CharField(max_length=32, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    related_appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, null=True, blank=True)
    related_record = models.ForeignKey(MedicalRecord, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.recipient}"


class Resource(models.Model):
    RESOURCE_TYPES = [
        ('room', 'Salle de consultation'),
        ('equipment', 'Équipement'),
        ('bed', 'Lit'),
        ('other', 'Autre'),
    ]

    name = models.CharField(max_length=128)
    resource_type = models.CharField(max_length=16, choices=RESOURCE_TYPES)
    description = models.TextField(blank=True)
    available = models.BooleanField(default=True)
    location = models.CharField(max_length=128, blank=True)

    def __str__(self):
        return f"{self.name} ({self.get_resource_type_display()})"


class Invoice(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('paid', 'Payé'),
        ('overdue', 'En retard'),
        ('cancelled', 'Annulé'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    issued_at = models.DateField(auto_now_add=True)
    due_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='pending')
    description = models.TextField(blank=True)
    appointment = models.ForeignKey(Appointment, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Facture {self.patient} - {self.amount}€ ({self.get_status_display()})"


class ActivityReport(models.Model):
    REPORT_TYPES = [
        ('daily', 'Rapport quotidien'),
        ('weekly', 'Rapport hebdomadaire'),
        ('monthly', 'Rapport mensuel'),
    ]

    report_type = models.CharField(max_length=16, choices=REPORT_TYPES)
    generated_at = models.DateTimeField(auto_now_add=True)
    period_start = models.DateField()
    period_end = models.DateField()
    total_patients = models.IntegerField(default=0)
    total_appointments = models.IntegerField(default=0)
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    emergency_count = models.IntegerField(default=0)
    data = models.JSONField(default=dict)

    def __str__(self):
        return f"{self.get_report_type_display()} - {self.period_start} à {self.period_end}"
