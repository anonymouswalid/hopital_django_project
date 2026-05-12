from django.contrib.auth.models import User

def set_admin_password():
    try:
        user = User.objects.get(username='admin')
        user.set_password('admin123')
        user.save()
        print("Password set successfully for admin user")
    except User.DoesNotExist:
        print("Admin user not found")

if __name__ == "__main__":
    import os
    import django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hospital_project.settings')
    django.setup()
    set_admin_password()