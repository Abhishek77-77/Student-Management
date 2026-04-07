from django.core.management.base import BaseCommand
from django.contrib.auth.models import User

class Command(BaseCommand):
    help = 'Creates initial users for the system'

    def handle(self, *args, **options):
        # Create regular student user
        if not User.objects.filter(username='student').exists():
            user = User.objects.create_user(
                username='student',
                password='student123',
                email='student@example.com',
                first_name='Student',
                last_name='User'
            )
            self.stdout.write(self.style.SUCCESS(f'Successfully created user: {user.username}'))
        else:
            self.stdout.write(self.style.WARNING('Student user already exists'))

        # Create admin user
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_user(
                username='admin',
                password='admin123',
                email='admin@example.com',
                first_name='Admin',
                last_name='User',
                is_staff=True,
                is_superuser=True
            )
            self.stdout.write(self.style.SUCCESS(f'Successfully created admin: {admin.username}'))
        else:
            self.stdout.write(self.style.WARNING('Admin user already exists'))