from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Sum
from datetime import datetime, timedelta
from .models import Profile, Patient, Doctor, Appointment, MedicalRecord, Resource, Invoice, MedicalDocument, Notification, ActivityReport
from .forms import (
    AppointmentForm,
    MedicalRecordForm,
    PatientForm,
    PatientSignupForm,
    PatientAppointmentRequestForm,
)


def get_user_profile(user):
    try:
        return user.profile
    except Profile.DoesNotExist:
        if user.is_superuser:
            return Profile.objects.create(user=user, role='admin')
        return None


def user_role(user):
    profile = get_user_profile(user)
    return profile.role if profile else None


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'core/home.html')


def patient_signup(request):
    if request.method == 'POST':
        form = PatientSignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data['email']
            user.save()
            profile, created_profile = Profile.objects.get_or_create(
                user=user,
                defaults={
                    'role': 'patient',
                    'phone': form.cleaned_data.get('phone', ''),
                    'address': form.cleaned_data.get('address', ''),
                }
            )
            if not created_profile and profile.role != 'patient':
                profile.role = 'patient'
                profile.phone = form.cleaned_data.get('phone', '')
                profile.address = form.cleaned_data.get('address', '')
                profile.save()
            Patient.objects.get_or_create(
                profile=profile,
                defaults={
                    'birth_date': form.cleaned_data.get('birth_date'),
                    'gender': form.cleaned_data.get('gender', ''),
                    'allergies': form.cleaned_data.get('allergies', ''),
                    'medical_history': form.cleaned_data.get('medical_history', ''),
                    'emergency_contact': form.cleaned_data.get('emergency_contact', ''),
                    'insurance': form.cleaned_data.get('insurance', ''),
                }
            )
            messages.success(request, 'Compte patient créé. Vous pouvez vous connecter.')
            return redirect('login')
    else:
        form = PatientSignupForm()
    return render(request, 'core/signup.html', {'form': form})


@login_required
def dashboard(request):
    role = user_role(request.user)
    if role == 'admin':
        return redirect('admin_portal')
    elif role == 'doctor':
        return redirect('staff_portal')
    elif role == 'patient':
        return redirect('patient_portal')
    return redirect('home')


@login_required
def admin_portal(request):
    role = user_role(request.user)
    if role != 'admin':
        messages.error(request, 'Accès réservé à l\'administration.')
        return redirect('dashboard')
    today = timezone.now().date()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    context = {
        'patients': Patient.objects.count(),
        'doctors': Doctor.objects.count(),
        'appointments_today': Appointment.objects.filter(scheduled_at__date=today).count(),
        'appointments_week': Appointment.objects.filter(scheduled_at__date__range=[week_start, week_end]).count(),
        'resources_available': Resource.objects.filter(available=True).count(),
        'invoices_pending': Invoice.objects.filter(status='pending').count(),
        'emergency_count': Appointment.objects.filter(is_emergency=True, scheduled_at__date__range=[week_start, week_end]).count(),
        'revenue_month': Invoice.objects.filter(status='paid', issued_at__month=today.month).aggregate(total=Sum('amount'))['total'] or 0,
        'pending_appointments': Appointment.objects.filter(status='pending').order_by('scheduled_at')[:8],
    }
    return render(request, 'core/dashboard_admin.html', context)


@login_required
def staff_portal(request):
    role = user_role(request.user)
    if role not in ['doctor', 'admin']:
        messages.error(request, 'Accès réservé au personnel.')
        return redirect('dashboard')
    doctor = Doctor.objects.filter(profile__user=request.user).first()
    today = timezone.now().date()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    if doctor:
        context = {
            'appointments_doctor': Appointment.objects.filter(doctor=doctor, scheduled_at__date__range=[week_start, week_end]).count(),
            'records_doctor': MedicalRecord.objects.filter(doctor=doctor, created_at__date__range=[week_start, week_end]).count(),
            'pending_appointments': Appointment.objects.filter(doctor=doctor, status='pending').order_by('scheduled_at')[:8],
            'today_schedule': Appointment.objects.filter(doctor=doctor, scheduled_at__date=today).order_by('scheduled_at'),
            'recent_patients': Patient.objects.filter(appointment__doctor=doctor).distinct()[:8],
        }
    else:
        context = {
            'appointments_doctor': 0,
            'records_doctor': 0,
            'pending_appointments': Appointment.objects.none(),
            'today_schedule': Appointment.objects.none(),
            'recent_patients': Patient.objects.none(),
        }
        messages.warning(request, 'Aucun profil médecin associé trouvé. Veuillez contacter l\'administrateur.')
    return render(request, 'core/dashboard_doctor.html', context)


@login_required
def patient_portal(request):
    role = user_role(request.user)
    if role != 'patient':
        messages.error(request, 'Accès réservé aux patients.')
        return redirect('dashboard')
    patient = Patient.objects.filter(profile__user=request.user).first()
    if not patient:
        return render(request, 'core/patient_profile_missing.html')
    today = timezone.now().date()
    context = {
        'appointments_patient': Appointment.objects.filter(patient=patient, scheduled_at__date__gte=today).count(),
        'records_patient': MedicalRecord.objects.filter(patient=patient).count(),
        'invoices_patient': Invoice.objects.filter(patient=patient, status='pending').count(),
        'upcoming_appointments': Appointment.objects.filter(patient=patient, scheduled_at__gte=today).order_by('scheduled_at')[:5],
        'latest_records': MedicalRecord.objects.filter(patient=patient).order_by('-created_at')[:5],
        'patient': patient,
    }
    return render(request, 'core/dashboard_patient.html', context)

    if role == 'admin':
        # Statistiques administratives
        emergency_count = Appointment.objects.filter(is_emergency=True, scheduled_at__date__range=[week_start, week_end]).count()
        revenue_month = Invoice.objects.filter(status='paid', issued_at__month=today.month).aggregate(total=Sum('amount'))['total'] or 0
        pending_appointments = Appointment.objects.filter(status='pending').order_by('scheduled_at')[:8]
        context.update({
            'emergency_count': emergency_count,
            'revenue_month': revenue_month,
            'pending_appointments': pending_appointments,
        })
        template_name = 'core/dashboard_admin.html'

    elif role == 'doctor':
        # Statistiques médecin
        doctor = Doctor.objects.filter(profile__user=request.user).first()
        if doctor:
            appointments_doctor = Appointment.objects.filter(doctor=doctor, scheduled_at__date__range=[week_start, week_end]).count()
            records_doctor = MedicalRecord.objects.filter(doctor=doctor, created_at__date__range=[week_start, week_end]).count()
            pending_appointments = Appointment.objects.filter(doctor=doctor, status='pending').order_by('scheduled_at')[:8]
            recent_patients = Patient.objects.filter(appointment__doctor=doctor).distinct()[:8]
        else:
            appointments_doctor = 0
            records_doctor = 0
            pending_appointments = Appointment.objects.none()
            recent_patients = Patient.objects.none()
            messages.warning(request, 'Aucun profil médecin associé trouvé. Veuillez contacter l\'administrateur.')
        context.update({
            'appointments_doctor': appointments_doctor,
            'records_doctor': records_doctor,
            'pending_appointments': pending_appointments,
            'recent_patients': recent_patients,
        })
        template_name = 'core/dashboard_doctor.html'

    elif role == 'patient':
        # Statistiques patient
        patient = Patient.objects.filter(profile__user=request.user).first()
        if patient:
            appointments_patient = Appointment.objects.filter(patient=patient, scheduled_at__date__gte=today).count()
            records_patient = MedicalRecord.objects.filter(patient=patient).count()
            invoices_patient = Invoice.objects.filter(patient=patient, status='pending').count()
            upcoming_appointments = Appointment.objects.filter(patient=patient, scheduled_at__gte=today).order_by('scheduled_at')[:5]
            latest_records = MedicalRecord.objects.filter(patient=patient).order_by('-created_at')[:5]
        else:
            appointments_patient = 0
            records_patient = 0
            invoices_patient = 0
            upcoming_appointments = Appointment.objects.none()
            latest_records = MedicalRecord.objects.none()
            messages.warning(request, 'Aucune fiche patient associée trouvée. Veuillez contacter l\'administrateur.')
        context.update({
            'appointments_patient': appointments_patient,
            'records_patient': records_patient,
            'invoices_patient': invoices_patient,
            'upcoming_appointments': upcoming_appointments,
            'latest_records': latest_records,
        })
        template_name = 'core/dashboard_patient.html'
    else:
        template_name = 'core/dashboard.html'

    return render(request, template_name, context)


@login_required
def patient_list(request):
    role = user_role(request.user)
    if role not in ['admin', 'doctor']:
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')
    patients = Patient.objects.select_related('profile__user').all()
    return render(request, 'core/patient_list.html', {'patients': patients})


@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    role = user_role(request.user)
    if role == 'patient':
        current_patient = get_object_or_404(Patient, profile__user=request.user)
        if patient != current_patient:
            messages.error(request, 'Accès refusé.')
            return redirect('dashboard')
    elif role not in ['doctor', 'admin']:
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')

    records = MedicalRecord.objects.filter(patient=patient)
    appointments = Appointment.objects.filter(patient=patient)
    documents = MedicalDocument.objects.filter(patient=patient)
    invoices = Invoice.objects.filter(patient=patient)
    return render(request, 'core/patient_detail.html', {
        'patient': patient,
        'records': records,
        'appointments': appointments,
        'documents': documents,
        'invoices': invoices,
    })


@login_required
def appointment_list(request):
    role = user_role(request.user)
    if role == 'patient':
        appointments = Appointment.objects.filter(patient__profile__user=request.user)
    elif role == 'doctor':
        appointments = Appointment.objects.filter(doctor__profile__user=request.user)
    else:
        appointments = Appointment.objects.all()
    return render(request, 'core/appointment_list.html', {'appointments': appointments})


@login_required
def appointment_create(request):
    role = user_role(request.user)
    if role == 'patient':
        patient = Patient.objects.filter(profile__user=request.user).first()
        if not patient:
            messages.error(request, 'Aucune fiche patient associée trouvée.')
            return redirect('dashboard')
        if request.method == 'POST':
            form = PatientAppointmentRequestForm(request.POST)
            if form.is_valid():
                appointment = form.save(commit=False)
                appointment.patient = patient
                appointment.status = 'pending'
                appointment.save()
                Notification.objects.create(
                    recipient=appointment.doctor.profile,
                    notification_type='appointment_reminder',
                    title='Nouvelle demande de rendez-vous',
                    message=f'Le patient {patient.profile.user.get_full_name()} a demandé un rendez-vous le {appointment.scheduled_at}.',
                    related_appointment=appointment,
                )
                messages.success(request, 'Votre demande de rendez-vous a été envoyée au personnel.')
                return redirect('appointment_list')
        else:
            form = PatientAppointmentRequestForm()
        return render(request, 'core/appointment_form.html', {'form': form})
    elif role in ['admin', 'doctor']:
        if request.method == 'POST':
            form = AppointmentForm(request.POST)
            if form.is_valid():
                appointment = form.save()
                messages.success(request, 'Rendez-vous planifié.')
                return redirect('appointment_list')
        else:
            form = AppointmentForm()
        return render(request, 'core/appointment_form.html', {'form': form})
    else:
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')


@login_required
def appointment_confirm(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    role = user_role(request.user)
    if role not in ['doctor', 'admin']:
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')
    if role == 'doctor' and appointment.doctor.profile.user != request.user:
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')
    appointment.status = 'confirmed'
    appointment.save()
    Notification.objects.create(
        recipient=appointment.patient.profile,
        notification_type='appointment_confirmed',
        title='Rendez-vous confirmé',
        message=f'Votre rendez-vous du {appointment.scheduled_at} a été confirmé.',
        related_appointment=appointment,
    )
    messages.success(request, 'Le rendez-vous a été confirmé.')
    return redirect('appointment_detail', pk=appointment.pk)


@login_required
def appointment_cancel(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    role = user_role(request.user)
    if role not in ['doctor', 'admin']:
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')
    if role == 'doctor' and appointment.doctor.profile.user != request.user:
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')
    appointment.status = 'cancelled'
    appointment.save()
    Notification.objects.create(
        recipient=appointment.patient.profile,
        notification_type='appointment_cancelled',
        title='Rendez-vous annulé',
        message=f'Votre rendez-vous du {appointment.scheduled_at} a été annulé.',
        related_appointment=appointment,
    )
    messages.success(request, 'Le rendez-vous a été annulé.')
    return redirect('appointment_detail', pk=appointment.pk)


@login_required
def record_list(request):
    role = user_role(request.user)
    if role == 'patient':
        patient = get_object_or_404(Patient, profile__user=request.user)
        records = MedicalRecord.objects.filter(patient=patient)
    elif role == 'doctor':
        records = MedicalRecord.objects.filter(doctor__profile__user=request.user)
    else:
        records = MedicalRecord.objects.all()
    return render(request, 'core/record_list.html', {'records': records})


@login_required
def record_create(request):
    role = user_role(request.user)
    if role != 'doctor':
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')
    if request.method == 'POST':
        form = MedicalRecordForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dossier médical enregistré.')
            return redirect('record_list')
    else:
        form = MedicalRecordForm()
    return render(request, 'core/record_form.html', {'form': form})


@login_required
def profile_detail(request):
    profile = get_object_or_404(Profile, user=request.user)
    return render(request, 'core/profile_detail.html', {'profile': profile})


# CRUD Patients
@login_required
def patient_create(request):
    role = user_role(request.user)
    if role != 'admin':
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            patient = form.save(commit=False)
            # Créer le profil utilisateur
            user = User.objects.create_user(
                username=request.POST['username'],
                first_name=request.POST['first_name'],
                last_name=request.POST['last_name'],
                email=request.POST.get('email', '')
            )
            profile = Profile.objects.create(
                user=user,
                role='patient',
                phone=request.POST.get('phone', ''),
                address=request.POST.get('address', '')
            )
            patient.profile = profile
            patient.save()
            messages.success(request, 'Patient créé avec succès.')
            return redirect('patient_detail', pk=patient.pk)
    else:
        form = PatientForm()
    return render(request, 'core/patient_form.html', {'form': form, 'action': 'create'})


@login_required
def patient_update(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    role = user_role(request.user)
    if role not in ['admin', 'doctor']:
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, 'Patient mis à jour.')
            return redirect('patient_detail', pk=patient.pk)
    else:
        form = PatientForm(instance=patient)
    return render(request, 'core/patient_form.html', {'form': form, 'action': 'update', 'patient': patient})


@login_required
def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    role = user_role(request.user)
    if role != 'admin':
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')

    if request.method == 'POST':
        patient.profile.user.delete()  # Supprime aussi le profil et le patient
        messages.success(request, 'Patient supprimé.')
        return redirect('patient_list')
    return render(request, 'core/patient_confirm_delete.html', {'patient': patient})


# CRUD Rendez-vous
@login_required
def appointment_detail(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    role = user_role(request.user)
    if role == 'patient':
        if appointment.patient.profile.user != request.user:
            messages.error(request, 'Accès refusé.')
            return redirect('dashboard')
    elif role == 'doctor':
        if appointment.doctor.profile.user != request.user:
            messages.error(request, 'Accès refusé.')
            return redirect('dashboard')
    return render(request, 'core/appointment_detail.html', {'appointment': appointment})


@login_required
def appointment_update(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    role = user_role(request.user)
    if role == 'patient':
        if appointment.patient.profile.user != request.user:
            messages.error(request, 'Accès refusé.')
            return redirect('dashboard')
    elif role == 'doctor':
        if appointment.doctor.profile.user != request.user:
            messages.error(request, 'Accès refusé.')
            return redirect('dashboard')
    elif role != 'admin':
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Rendez-vous mis à jour.')
            return redirect('appointment_detail', pk=appointment.pk)
    else:
        form = AppointmentForm(instance=appointment)
    return render(request, 'core/appointment_form.html', {'form': form, 'appointment': appointment})


@login_required
def appointment_delete(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    role = user_role(request.user)
    if role == 'patient':
        if appointment.patient.profile.user != request.user:
            messages.error(request, 'Accès refusé.')
            return redirect('dashboard')
    elif role not in ['doctor', 'admin']:
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')

    if request.method == 'POST':
        appointment.delete()
        messages.success(request, 'Rendez-vous supprimé.')
        return redirect('appointment_list')
    return render(request, 'core/appointment_confirm_delete.html', {'appointment': appointment})


# CRUD Dossiers médicaux
@login_required
def record_detail(request, pk):
    record = get_object_or_404(MedicalRecord, pk=pk)
    role = user_role(request.user)
    if role == 'patient':
        if record.patient.profile.user != request.user:
            messages.error(request, 'Accès refusé.')
            return redirect('dashboard')
    elif role == 'doctor':
        if record.doctor and record.doctor.profile.user != request.user:
            messages.error(request, 'Accès refusé.')
            return redirect('dashboard')
    return render(request, 'core/record_detail.html', {'record': record})


@login_required
def record_update(request, pk):
    record = get_object_or_404(MedicalRecord, pk=pk)
    role = user_role(request.user)
    if role != 'doctor' or (record.doctor and record.doctor.profile.user != request.user):
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = MedicalRecordForm(request.POST, instance=record)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dossier médical mis à jour.')
            return redirect('record_detail', pk=record.pk)
    else:
        form = MedicalRecordForm(instance=record)
    return render(request, 'core/record_form.html', {'form': form, 'record': record})


@login_required
def record_delete(request, pk):
    record = get_object_or_404(MedicalRecord, pk=pk)
    role = user_role(request.user)
    if role != 'doctor' or (record.doctor and record.doctor.profile.user != request.user):
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')

    if request.method == 'POST':
        record.delete()
        messages.success(request, 'Dossier médical supprimé.')
        return redirect('record_list')
    return render(request, 'core/record_confirm_delete.html', {'record': record})


# Gestion des ressources
@login_required
def resource_list(request):
    role = user_role(request.user)
    if role != 'admin':
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')
    resources = Resource.objects.all()
    return render(request, 'core/resource_list.html', {'resources': resources})


# Gestion des factures
@login_required
def invoice_list(request):
    role = user_role(request.user)
    if role == 'patient':
        invoices = Invoice.objects.filter(patient__profile__user=request.user)
    else:
        invoices = Invoice.objects.all()
    return render(request, 'core/invoice_list.html', {'invoices': invoices})


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    role = user_role(request.user)
    if role == 'patient':
        if invoice.patient.profile.user != request.user:
            messages.error(request, 'Accès refusé.')
            return redirect('dashboard')
    return render(request, 'core/invoice_detail.html', {'invoice': invoice})


# Notifications
@login_required
def notification_list(request):
    notifications = Notification.objects.filter(recipient__user=request.user).order_by('-created_at')
    return render(request, 'core/notification_list.html', {'notifications': notifications})


@login_required
def notification_mark_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, recipient__user=request.user)
    notification.is_read = True
    notification.save()
    return redirect('notification_list')


# Documents médicaux
@login_required
def document_list(request):
    role = user_role(request.user)
    if role == 'patient':
        patient = Patient.objects.filter(profile__user=request.user).first()
        if patient:
            documents = MedicalDocument.objects.filter(patient=patient)
        else:
            documents = MedicalDocument.objects.none()
            messages.warning(request, 'Aucune fiche patient associée trouvée. Veuillez contacter l\'administrateur.')
    else:
        documents = MedicalDocument.objects.all()
    return render(request, 'core/document_list.html', {'documents': documents})


# Rapports d'activité
@login_required
def report_list(request):
    role = user_role(request.user)
    if role != 'admin':
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')
    reports = ActivityReport.objects.all().order_by('-generated_at')
    return render(request, 'core/report_list.html', {'reports': reports})
