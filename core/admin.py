from django.contrib import admin
from .models import Profile, Patient, Doctor, Appointment, MedicalRecord, Resource, Invoice, MedicalDocument, Notification, ActivityReport

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'phone')
    list_filter = ('role',)

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('profile', 'birth_date', 'gender', 'emergency_contact')
    search_fields = ('profile__user__first_name', 'profile__user__last_name')
    list_filter = ('gender',)

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('profile', 'specialty', 'license_number')
    search_fields = ('profile__user__first_name', 'profile__user__last_name', 'specialty')

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'doctor', 'scheduled_at', 'status', 'is_emergency', 'room')
    list_filter = ('status', 'is_emergency', 'scheduled_at')
    search_fields = ('patient__profile__user__username', 'doctor__profile__user__username')
    date_hierarchy = 'scheduled_at'

@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display = ('patient', 'doctor', 'created_at', 'diagnosis')
    search_fields = ('patient__profile__user__username', 'doctor__profile__user__username', 'diagnosis')
    list_filter = ('created_at',)

@admin.register(MedicalDocument)
class MedicalDocumentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'document_type', 'title', 'uploaded_at', 'uploaded_by')
    list_filter = ('document_type', 'uploaded_at')
    search_fields = ('patient__profile__user__username', 'title')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'notification_type', 'title', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('recipient__user__username', 'title')

@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ('name', 'resource_type', 'available', 'location')
    list_filter = ('resource_type', 'available')

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('patient', 'amount', 'status', 'issued_at', 'due_date')
    list_filter = ('status', 'issued_at')
    search_fields = ('patient__profile__user__username',)

@admin.register(ActivityReport)
class ActivityReportAdmin(admin.ModelAdmin):
    list_display = ('report_type', 'period_start', 'period_end', 'total_patients', 'total_appointments')
    list_filter = ('report_type',)
    readonly_fields = ('data',)
