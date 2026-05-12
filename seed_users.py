import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hospital_project.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Profile, Patient, Doctor


def create_user(username, password, email, role, first_name='', last_name='', phone='', address=''):
    user, created = User.objects.get_or_create(username=username, defaults={
        'email': email,
        'first_name': first_name,
        'last_name': last_name,
        'is_staff': role in ['admin', 'doctor'],
        'is_superuser': role == 'admin',
    })
    if created:
        user.set_password(password)
        user.save()
        print(f'Créé utilisateur {username}')
    else:
        print(f'Utilisateur {username} déjà existant')
    profile, profile_created = Profile.objects.get_or_create(user=user, defaults={
        'role': role,
        'phone': phone,
        'address': address,
    })
    if profile_created:
        print(f'Créé profil {role} pour {username}')
    else:
        profile.role = role
        profile.phone = phone or profile.phone
        profile.address = address or profile.address
        profile.save()
        print(f'Profil mis à jour pour {username}')
    return user, profile


def create_patient(username, password, email, first_name, last_name, phone='', address='', birth_date=None, gender='', allergies='', medical_history='', emergency_contact='', insurance=''):
    user, profile = create_user(username, password, email, 'patient', first_name, last_name, phone, address)
    patient, created = Patient.objects.get_or_create(profile=profile, defaults={
        'birth_date': birth_date,
        'gender': gender,
        'allergies': allergies,
        'medical_history': medical_history,
        'emergency_contact': emergency_contact,
        'insurance': insurance,
    })
    if created:
        print(f'Créé fiche patient pour {username}')
    else:
        print(f'Fiche patient déjà existante pour {username}')
    return patient


def create_doctor(username, password, email, first_name, last_name, specialty='', availability='', license_number='', phone='', address=''):
    user, profile = create_user(username, password, email, 'doctor', first_name, last_name, phone, address)
    doctor, created = Doctor.objects.get_or_create(profile=profile, defaults={
        'specialty': specialty,
        'availability': availability,
        'license_number': license_number,
    })
    if created:
        print(f'Créé fiche médecin pour {username}')
    else:
        print(f'Fiche médecin déjà existante pour {username}')
    return doctor


def main():
    print('Création des comptes de démonstration...')
    create_user('admin', 'Admin123!', 'admin@hospital.com', 'admin', 'Admin', 'Hôpital', phone='0600000000', address='1 Rue de la Santé')
    create_doctor('dr_julien', 'Doctor123!', 'dr.julien@hospital.com', 'Julien', 'Martin', specialty='Généraliste', availability='Lun-Mar-Mer', license_number='DOC-1001', phone='0612345678', address='2 Avenue du Médecin')
    create_doctor('dr_sophie', 'Doctor456!', 'dr.sophie@hospital.com', 'Sophie', 'Leblanc', specialty='Cardiologie', availability='Jeu-Ven', license_number='DOC-1002', phone='0698765432', address='3 Boulevard Médical')
    create_patient('patient_anne', 'Patient123!', 'anne.patient@example.com', 'Anne', 'Durand', phone='0601234567', address='4 Rue du Patient', birth_date='1990-05-12', gender='Femme', allergies='Pollen', medical_history='Asthme léger', emergency_contact='Pierre Durand - 0601122334', insurance='Assurance Santé+')
    create_patient('patient_luc', 'Patient456!', 'luc.patient@example.com', 'Luc', 'Bernard', phone='0609876543', address='5 Place de la Santé', birth_date='1985-09-22', gender='Homme', allergies='Aucune', medical_history='Hypertension contrôlée', emergency_contact='Marie Bernard - 0602233445', insurance='Assurance Plus')
    print('Initialisation terminée.')


if __name__ == '__main__':
    main()
