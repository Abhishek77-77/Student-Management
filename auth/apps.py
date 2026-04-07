from django.apps import AppConfig

class AuthConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'auth'  # The actual module name
    label = 'authapp'  # A unique label different from django.contrib.auth
