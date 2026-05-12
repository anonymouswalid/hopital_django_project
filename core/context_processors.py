from .views import get_user_profile


def current_user_role(request):
    show_role_badge = False
    if request.user.is_authenticated:
        profile = get_user_profile(request.user)
        role = profile.role if profile else ('admin' if request.user.is_superuser else None)
        if role == 'admin':
            display = 'Administrateur'
        elif role == 'doctor':
            display = 'Personnel médical'
        elif role == 'patient':
            display = 'Patient'
        else:
            display = 'Utilisateur'
        current_url = getattr(request.resolver_match, 'url_name', None)
        if current_url not in ['home', 'login', 'signup']:
            show_role_badge = True
        return {
            'current_user_role': role,
            'current_user_role_display': display,
            'show_role_badge': show_role_badge,
        }
    return {'current_user_role': None, 'current_user_role_display': None, 'show_role_badge': False}
